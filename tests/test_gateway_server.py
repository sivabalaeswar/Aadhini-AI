import json
import unittest
from unittest.mock import patch
from gateway_server import Gateway
from gateway_contract import safe_error


class MockTransport:
    def __init__(self):
        self.calls = []
        self.responses = []

    def __call__(self, method, url, body=None, timeout=None):
        self.calls.append((method, url, body, timeout))
        if not self.responses:
            raise AssertionError("Unexpected upstream call")
        return self.responses.pop(0)


class FakeClock:
    def __init__(self):
        self.value = 0.0
    def __call__(self):
        return self.value


class GatewayIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.mock = MockTransport()
        self.gateway = Gateway(self.mock, "http://127.0.0.1:18766", "http://127.0.0.1:18765")

    def response(self, status, payload, headers=None):
        self.mock.responses.append((status, json.dumps(payload).encode(), headers or {"Content-Type":"application/json"}))

    def test_v1_chat_calls_core_and_serializes(self):
        self.response(200, {"mode":"companion","provider":"Gemini","model":"gemini-2.5-flash","reply":"வணக்கம்","memory_used":True})
        status, raw, _ = self.gateway.dispatch("POST", "/v1/chat", b'{"request_id":"r1","conversation_id":"c1","message":"hello"}')
        data = json.loads(raw)
        self.assertEqual(status, 200)
        self.assertEqual(data["reply"], "வணக்கம்")
        self.assertEqual(data["provider"], "Gemini")
        self.assertEqual(data["request_id"], "r1")
        self.assertEqual(self.mock.calls[0][1], "http://127.0.0.1:18766/chat")
        self.assertEqual(json.loads(self.mock.calls[0][2]), {"message":"hello"})

    def test_mode_switch_then_chat(self):
        self.response(200, {"status":"ok"})
        self.response(200, {"mode":"work","reply":"done"})
        status, _, _ = self.gateway.dispatch("POST", "/v1/chat", b'{"message":"do work","mode":"work"}')
        self.assertEqual(status, 200)
        self.assertEqual([c[1].rsplit("/",1)[-1] for c in self.mock.calls], ["switch","chat"])

    def test_legacy_chat_is_byte_passthrough(self):
        raw_expected = b'{"reply":"hello","provider":"Gemini","memory_saved":true}'
        self.mock.responses.append((200, raw_expected, {"Content-Type":"application/json"}))
        status, raw, _ = self.gateway.dispatch("POST", "/chat", b'{"message":"hello"}')
        self.assertEqual(status, 200)
        self.assertEqual(raw, raw_expected)

    def test_bridge_routes_remain_separate(self):
        expected = b'{"execution":"planning_only"}'
        self.mock.responses.append((200, expected, {"Content-Type":"application/json"}))
        status, raw, _ = self.gateway.dispatch("POST", "/discuss", b'{"task":"review"}')
        self.assertEqual(status, 200)
        self.assertEqual(raw, expected)
        self.assertIn(":18765/discuss", self.mock.calls[0][1])

    def test_scheduled_route_remains_separate(self):
        expected = b'{"scheduled":[]}'
        self.mock.responses.append((200, expected, {"Content-Type":"application/json"}))
        status, raw, _ = self.gateway.dispatch("GET", "/scheduled")
        self.assertEqual(status, 200)
        self.assertEqual(raw, expected)

    def test_health_adds_gateway_identity_without_dropping_core_status(self):
        self.response(200, {"status":"ok","service":"Aadhini Core"})
        status, raw, _ = self.gateway.dispatch("GET", "/health")
        data = json.loads(raw)
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["gateway"]["service"], "Aadhini Gateway")

    def test_malformed_json_returns_canonical_error_and_diagnostic_id(self):
        status, raw, _ = self.gateway.dispatch("POST", "/v1/chat", b"{bad")
        data = json.loads(raw)
        self.assertEqual(status, 400)
        self.assertFalse(data["ok"])
        self.assertTrue(data["request_id"])
        self.assertEqual(data["error"]["code"], "invalid_request")
        self.assertFalse(data["error"]["retryable"])
        self.assertNotIn(b"bad", raw)

    def test_supplied_request_id_is_preserved_on_validation_error(self):
        status, raw, _ = self.gateway.dispatch(
            "POST", "/v1/chat",
            b'{"request_id":"owner-request-42","message":"x","mode":"unknown"}'
        )
        data = json.loads(raw)
        self.assertEqual(status, 400)
        self.assertEqual(data["request_id"], "owner-request-42")
        self.assertEqual(data["error"]["code"], "invalid_request")

    def test_missing_message_rejected_without_upstream(self):
        status, raw, _ = self.gateway.dispatch("POST", "/v1/chat", b'{}')
        self.assertEqual(status, 400)
        self.assertTrue(json.loads(raw)["request_id"])
        self.assertEqual(self.mock.calls, [])

    def test_unsupported_mode_rejected_without_upstream(self):
        status, _, _ = self.gateway.dispatch("POST", "/v1/chat", b'{"message":"x","mode":"unknown"}')
        self.assertEqual(status, 400)
        self.assertEqual(self.mock.calls, [])

    def test_provider_metadata_omitted_when_unknown(self):
        self.response(200, {"reply":"hello"})
        status, raw, _ = self.gateway.dispatch("POST", "/v1/chat", b'{"message":"hello"}')
        data = json.loads(raw)
        self.assertEqual(status, 200)
        self.assertNotIn("provider", data)
        self.assertNotIn("model", data)

    def test_connection_refusal_maps_to_503(self):
        def refused(*args, **kwargs):
            raise ConnectionRefusedError("private connection detail")
        gateway = Gateway(refused, "http://127.0.0.1:18766", "http://127.0.0.1:18765")
        status, raw, _ = gateway.dispatch("POST", "/v1/chat", b'{"message":"hello","request_id":"r-refused"}')
        data = json.loads(raw)
        self.assertEqual(status, 503)
        self.assertEqual(data["error"]["code"], "core_unavailable")
        self.assertTrue(data["error"]["retryable"])
        self.assertEqual(data["request_id"], "r-refused")
        self.assertNotIn(b"private connection detail", raw)

    def test_actual_timeout_maps_to_504(self):
        def timed_out(*args, **kwargs):
            raise TimeoutError("private timeout detail")
        gateway = Gateway(timed_out, "http://127.0.0.1:18766", "http://127.0.0.1:18765")
        status, raw, _ = gateway.dispatch("POST", "/v1/chat", b'{"message":"hello","request_id":"r-timeout"}')
        data = json.loads(raw)
        self.assertEqual(status, 504)
        self.assertEqual(data["error"]["code"], "upstream_timeout")
        self.assertFalse(data["error"]["retryable"])
        self.assertEqual(data["request_id"], "r-timeout")
        self.assertNotIn(b"private timeout detail", raw)

    def test_shared_deadline_passes_only_remaining_budget_to_second_hop(self):
        clock = FakeClock()
        timeouts = []
        def advancing_transport(method, url, body=None, timeout=None):
            timeouts.append(timeout)
            clock.value += 50.0
            payload = {"status":"ok"} if url.endswith("/mode/switch") else {"reply":"done"}
            return 200, json.dumps(payload).encode(), {"Content-Type":"application/json"}
        gateway = Gateway(advancing_transport, "http://127.0.0.1:18766",
                          "http://127.0.0.1:18765", deadline_seconds=60, clock=clock)
        with patch("gateway_server._TIMEOUT", 55.0):
            status, _, _ = gateway.dispatch(
                "POST", "/v1/chat",
                b'{"request_id":"r-deadline","conversation_id":"c1","message":"do","mode":"work"}'
            )
        self.assertEqual(status, 504)
        self.assertEqual(len(timeouts), 2)
        self.assertEqual(timeouts[0], 55.0)
        self.assertLessEqual(timeouts[1], 10.0)

    def test_planning_and_approval_are_not_success(self):
        from gateway_contract import bridge_action_status
        self.assertEqual(bridge_action_status({"execution":"planning_only"}), "response_only")
        self.assertEqual(bridge_action_status({"execution":"approval_ready"}), "awaiting_approval")

    def test_unknown_route_is_canonical_404(self):
        status, raw, _ = self.gateway.dispatch("GET", "/unknown")
        data = json.loads(raw)
        self.assertEqual(status, 404)
        self.assertEqual(data["error"]["code"], "resource_not_found")
        self.assertFalse(data["error"]["retryable"])


class CanonicalErrorTests(unittest.TestCase):
    def test_error_envelope_uses_canonical_mapping(self):
        expected = {
            400: "invalid_request", 401: "authentication_failed",
            403: "permission_denied", 404: "resource_not_found",
            409: "idempotency_conflict", 429: "rate_limited",
            500: "internal_error", 503: "core_unavailable",
            504: "upstream_timeout",
        }
        for status, code in expected.items():
            with self.subTest(status=status):
                data = safe_error("untrusted-detail", status, "r-test")
                self.assertFalse(data["ok"])
                self.assertEqual(data["request_id"], "r-test")
                self.assertEqual(data["error"]["code"], code)
                self.assertIn("retryable", data["error"])
                self.assertNotIn("untrusted-detail", str(data))


if __name__ == "__main__":
    unittest.main(verbosity=2)
