import json
import unittest
from gateway_server import Gateway


class MockTransport:
    def __init__(self):
        self.calls = []
        self.responses = []

    def __call__(self, method, url, body=None):
        self.calls.append((method, url, body))
        if not self.responses:
            raise AssertionError("Unexpected upstream call")
        return self.responses.pop(0)


class GatewayIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.mock = MockTransport()
        self.gateway = Gateway(self.mock, "http://127.0.0.1:18766", "http://127.0.0.1:18765")

    def response(self, status, payload, headers=None):
        self.mock.responses.append((status, json.dumps(payload).encode(), headers or {"Content-Type":"application/json"}))

    def test_v1_chat_calls_core_v1_chat_with_full_context(self):
        self.response(200, {"mode":"normal","mode_source":"global_default","vault_scope":"standard","provider":"Gemini","model":"gemini-2.5-flash","reply":"வணக்கம்","memory_used":True})
        status, raw, _ = self.gateway.dispatch("POST", "/v1/chat", b'{"request_id":"r1","conversation_id":"c1","message":"hello"}')
        data = json.loads(raw)
        self.assertEqual(status, 200)
        self.assertEqual(data["reply"], "வணக்கம்")
        self.assertEqual(data["provider"], "Gemini")
        self.assertEqual(self.mock.calls[0][1], "http://127.0.0.1:18766/v1/chat")
        sent = json.loads(self.mock.calls[0][2])
        self.assertEqual(sent["conversation_id"], "c1")
        self.assertEqual(sent["request_id"], "r1")
        self.assertEqual(sent["message"], "hello")

    def test_v1_chat_with_mode_is_one_turn_hint_never_calls_mode_switch(self):
        self.response(200, {"mode":"work","mode_source":"one_turn_hint","override_persisted":False,"reply":"done"})
        status, raw, _ = self.gateway.dispatch("POST", "/v1/chat", b'{"conversation_id":"c1","message":"do work","mode":"work"}')
        self.assertEqual(status, 200)
        self.assertEqual(len(self.mock.calls), 1)
        self.assertEqual(self.mock.calls[0][1], "http://127.0.0.1:18766/v1/chat")
        self.assertEqual(json.loads(self.mock.calls[0][2])["mode"], "work")
        self.assertFalse(json.loads(raw)["override_persisted"])

    def test_legacy_chat_is_byte_passthrough_and_translates_companion(self):
        raw_expected = b'{"reply":"hello","provider":"Gemini","memory_saved":true}'
        self.mock.responses.append((200, raw_expected, {"Content-Type":"application/json"}))
        status, raw, _ = self.gateway.dispatch("POST", "/chat", b'{"message":"hello","mode":"companion"}')
        self.assertEqual(status, 200)
        self.assertEqual(raw, raw_expected)
        self.assertEqual(json.loads(self.mock.calls[0][2])["mode"], "normal")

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

    def test_malformed_json_is_safe_400(self):
        status, raw, _ = self.gateway.dispatch("POST", "/v1/chat", b"{bad")
        self.assertEqual(status, 400)
        self.assertNotIn(b"bad", raw)

    def test_missing_conversation_or_message_rejected_without_upstream(self):
        for body in (b'{}', b'{"message":"hi"}', b'{"conversation_id":"c1"}'):
            status, _, _ = self.gateway.dispatch("POST", "/v1/chat", body)
            self.assertEqual(status, 400)
        self.assertEqual(self.mock.calls, [])

    def test_unsupported_mode_rejected_without_upstream(self):
        status, _, _ = self.gateway.dispatch("POST", "/v1/chat", b'{"conversation_id":"c1","message":"x","mode":"unknown"}')
        self.assertEqual(status, 400)
        self.assertEqual(self.mock.calls, [])

    def test_provider_metadata_omitted_when_unknown(self):
        self.response(200, {"reply":"hello"})
        status, raw, _ = self.gateway.dispatch("POST", "/v1/chat", b'{"conversation_id":"c1","message":"hello"}')
        data = json.loads(raw)
        self.assertEqual(status, 200)
        self.assertNotIn("provider", data)
        self.assertNotIn("model", data)

    def test_upstream_failure_is_redacted(self):
        def broken(*args):
            raise OSError("SECRET_API_KEY=abc")
        gateway = Gateway(broken, "http://127.0.0.1:18766", "http://127.0.0.1:18765")
        status, raw, _ = gateway.dispatch("POST", "/v1/chat", b'{"conversation_id":"c1","message":"hello"}')
        self.assertEqual(status, 504)
        self.assertNotIn(b"SECRET_API_KEY", raw)

    def test_planning_and_approval_are_not_success(self):
        from gateway_contract import bridge_action_status
        self.assertEqual(bridge_action_status({"execution":"planning_only"}), "response_only")
        self.assertEqual(bridge_action_status({"execution":"approval_ready"}), "awaiting_approval")

    def test_unknown_route_is_404(self):
        status, _, _ = self.gateway.dispatch("GET", "/unknown")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
