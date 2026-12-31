import unittest
from gateway_contract import (
    ContractError,
    bridge_action_status,
    legacy_passthrough,
    safe_error,
    serialize_core_response,
    translate_legacy_mode_payload,
    validate_request,
)


class RequestValidationTests(unittest.TestCase):
    def test_valid_request_generates_request_id_and_preserves_metadata(self):
        r = validate_request(
            {
                "conversation_id": "conv-1",
                "message": " Vanakkam ",
                "mode": "normal",
                "client": "newavatar",
                "locale": "ta-IN",
                "environment": "bike",
            }
        )
        self.assertEqual(r["message"], "Vanakkam")
        self.assertTrue(r["request_id"])
        self.assertEqual(r["conversation_id"], "conv-1")
        self.assertEqual(r["client"], "newavatar")
        self.assertEqual(r["environment"], "bike")

    def test_supplied_ids_are_preserved(self):
        r = validate_request({"request_id": "r-1", "conversation_id": "c-1", "message": "Hi"})
        self.assertEqual((r["request_id"], r["conversation_id"]), ("r-1", "c-1"))

    def test_missing_conversation_id_and_invalid_shape_rejected(self):
        for p in (None, [], {}, {"message": " "}, {"message": "Hi"}, {"conversation_id": " ", "message": "Hi"}):
            with self.subTest(payload=p), self.assertRaises(ContractError) as ctx:
                validate_request(p)
            self.assertEqual(ctx.exception.http_status, 400)
            self.assertEqual(ctx.exception.code, "invalid_request")

    def test_unsupported_and_legacy_modes_rejected(self):
        for bad_mode in ("made_up", "companion", "bike", "tv_kids", "tv_entertainment", "tv_work", "avita_work"):
            with self.subTest(mode=bad_mode), self.assertRaises(ContractError) as c:
                validate_request({"conversation_id": "c-1", "message": "Hi", "mode": bad_mode})
            self.assertEqual(c.exception.http_status, 400)
            self.assertEqual(c.exception.code, "invalid_request")

    def test_oversized_body_and_message_rejected(self):
        with self.assertRaises(ContractError) as c:
            validate_request({"conversation_id": "c-1", "message": "Hi"}, raw_body=b"x" * 65537)
        self.assertEqual(c.exception.http_status, 413)
        with self.assertRaises(ContractError):
            validate_request({"conversation_id": "c-1", "message": "x" * 12001})

    def test_legacy_boundary_maps_companion_only_and_rejects_intimacy(self):
        mapped = translate_legacy_mode_payload({"message": "Hi", "mode": "companion"})
        self.assertEqual(mapped["mode"], "normal")
        with self.assertRaises(ContractError) as c:
            translate_legacy_mode_payload({"message": "Hi", "mode": "intimacy"})
        self.assertEqual(c.exception.http_status, 403)
        with self.assertRaises(ContractError) as ctx:
            translate_legacy_mode_payload({"message": "Hi", "mode": "bike"})
        self.assertEqual(ctx.exception.http_status, 400)


class ResponseContractTests(unittest.TestCase):
    def test_core_response_maps_audited_fields(self):
        req = validate_request({"conversation_id": "c-1", "message": "Hi", "mode": "normal"})
        out = serialize_core_response(
            req,
            {
                "reply": "Hello",
                "mode": "normal",
                "mode_source": "one_turn_hint",
                "vault_scope": "standard",
                "override_persisted": False,
                "provider": "Gemini",
                "model": "gemini-2.5-flash",
                "memory_used": True,
                "memory_saved": False,
                "memory_id": 7,
            },
        )
        self.assertEqual(out["status"], "response_only")
        self.assertEqual(out["provider"], "Gemini")
        self.assertEqual(out["mode_source"], "one_turn_hint")
        self.assertFalse(out["override_persisted"])
        self.assertEqual(out["memory"], {"used": True, "saved": False, "source_id": "7"})

    def test_success_status_requires_executor_confirmation(self):
        req = validate_request({"conversation_id": "c-1", "message": "Hi"})
        self.assertEqual(serialize_core_response(req, {"reply": "Done", "action_status": "succeeded"})["status"], "response_only")
        self.assertEqual(serialize_core_response(req, {"reply": "Done", "action_status": "succeeded", "executor_confirmed": True})["status"], "succeeded")

    def test_unknown_provider_and_model_omitted(self):
        out = serialize_core_response(validate_request({"conversation_id": "c-1", "message": "Hi"}), {"reply": "Hello"})
        self.assertNotIn("provider", out)
        self.assertNotIn("model", out)

    def test_invalid_upstream_rejected(self):
        req = validate_request({"conversation_id": "c-1", "message": "Hi"})
        for p in (None, {}, {"reply": 123}):
            with self.subTest(response=p), self.assertRaises(ContractError):
                serialize_core_response(req, p)

    def test_legacy_payload_unchanged(self):
        p = {"reply": "Hi", "mode": "normal", "route": "general", "memory_id": 3}
        self.assertEqual(legacy_passthrough(p), p)

class GovernanceStateTests(unittest.TestCase):
    def test_planning_and_approval_not_success(self):
        cases=[({"execution":"planning_only"},"response_only"),({"status":"approval_ready"},"awaiting_approval"),({"status":"pending"},"awaiting_approval"),({"status":"awaiting_approval"},"awaiting_approval")]
        for p,e in cases:
            with self.subTest(payload=p): self.assertEqual(bridge_action_status(p),e)
    def test_success_requires_executor_confirmation(self):
        self.assertEqual(bridge_action_status({"status":"completed"}),"response_only")
        self.assertEqual(bridge_action_status({"status":"completed","executor_confirmed":True}),"succeeded")
    def test_failure_and_rejection_not_success(self):
        self.assertEqual(bridge_action_status({"status":"rejected"}),"failed")
        self.assertEqual(bridge_action_status({"status":"failed"}),"failed")
    def test_safe_error_redacts_details(self):
        out=safe_error("raw_api_key=secret",504,"req-1")
        self.assertEqual(out["error"]["code"],"upstream_timeout")
        self.assertNotIn("secret",str(out))

if __name__=="__main__": unittest.main(verbosity=2)
