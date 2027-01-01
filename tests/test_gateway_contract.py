import unittest
from gateway_contract import ContractError, bridge_action_status, extract_request_id, legacy_passthrough, safe_error, serialize_core_response, validate_request

class RequestValidationTests(unittest.TestCase):
    def test_valid_request_generates_ids_and_preserves_metadata(self):
        r=validate_request({"message":" Vanakkam ","mode":"companion","client":"newavatar","locale":"ta-IN"})
        self.assertEqual(r["message"],"Vanakkam"); self.assertTrue(r["request_id"]); self.assertTrue(r["conversation_id"])
        self.assertEqual(r["client"],"newavatar")
    def test_request_id_extraction_is_safe_and_exact(self):
        self.assertEqual(extract_request_id(b'{"request_id":"r-1","message":"x"}'), "r-1")
        self.assertIsNone(extract_request_id(b'{bad'))
        self.assertIsNone(extract_request_id(b'{"request_id":123}'))
        self.assertIsNone(extract_request_id(b'{"request_id":" r-1 "}'))

    def test_supplied_ids_are_preserved(self):
        r=validate_request({"request_id":"r-1","conversation_id":"c-1","message":"Hi"})
        self.assertEqual((r["request_id"],r["conversation_id"]),("r-1","c-1"))
    def test_non_object_and_missing_message_rejected(self):
        for p in (None,[],{},{"message":" "}):
            with self.subTest(payload=p), self.assertRaises(ContractError): validate_request(p)
    def test_unsupported_mode_rejected(self):
        with self.assertRaises(ContractError) as c: validate_request({"message":"Hi","mode":"made_up"})
        self.assertEqual(c.exception.http_status,400)
    def test_oversized_body_and_message_rejected(self):
        with self.assertRaises(ContractError) as c: validate_request({"message":"Hi"},raw_body=b"x"*65537)
        self.assertEqual(c.exception.http_status,400)
        with self.assertRaises(ContractError): validate_request({"message":"x"*12001})

class ResponseContractTests(unittest.TestCase):
    def test_core_response_maps_audited_fields(self):
        req=validate_request({"message":"Hi","mode":"companion"})
        out=serialize_core_response(req,{"reply":"Hello","mode":"companion","provider":"Gemini","model":"gemini-2.5-flash","memory_used":True,"memory_saved":False,"memory_id":7})
        self.assertEqual(out["status"],"response_only"); self.assertEqual(out["provider"],"Gemini")
        self.assertEqual(out["memory"],{"used":True,"saved":False,"source_id":"7"})
    def test_success_status_requires_executor_confirmation(self):
        req=validate_request({"message":"Hi"})
        self.assertEqual(serialize_core_response(req,{"reply":"Done","action_status":"succeeded"})["status"],"response_only")
        self.assertEqual(serialize_core_response(req,{"reply":"Done","action_status":"succeeded","executor_confirmed":True})["status"],"succeeded")
    def test_unknown_provider_and_model_omitted(self):
        out=serialize_core_response(validate_request({"message":"Hi"}),{"reply":"Hello"})
        self.assertNotIn("provider",out); self.assertNotIn("model",out)
    def test_invalid_upstream_rejected(self):
        req=validate_request({"message":"Hi"})
        for p in (None,{},{"reply":123}):
            with self.subTest(response=p), self.assertRaises(ContractError): serialize_core_response(req,p)
    def test_legacy_payload_unchanged(self):
        p={"reply":"Hi","mode":"normal","route":"general","memory_id":3}
        self.assertEqual(legacy_passthrough(p),p)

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
