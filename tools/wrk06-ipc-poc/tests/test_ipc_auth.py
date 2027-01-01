import base64
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from ipc_auth import (
    IPCAuthError,
    IPCAuthStore,
    body_digest,
    canonical_envelope_bytes,
    new_nonce,
    validate_gateway_boundary,
)


class IPCAuthTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "disposable-ipc-test.sqlite3"
        self.store = IPCAuthStore(self.db_path)
        self.private_key = ec.generate_private_key(ec.SECP256R1())
        self.public_pem = self.private_key.public_key().public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("ascii")
        self.now = 1_800_000_000
        self.code = self.store.issue_pairing_code(owner_confirmed=True, now=self.now)
        self.store.register_client(
            pairing_code=self.code,
            client_id="android-owner-1",
            public_key_pem=self.public_pem,
            now=self.now,
        )

    def tearDown(self):
        self.temp.cleanup()

    def signed(self, *, nonce=None, request_id="req-001", body=b'{"hello":"nira"}',
               method="POST", target="/v1/chat", timestamp=None, signature_override=None):
        timestamp = self.now if timestamp is None else timestamp
        nonce = new_nonce() if nonce is None else nonce
        digest = body_digest(body)
        message = canonical_envelope_bytes(
            client_id="android-owner-1",
            timestamp=timestamp,
            nonce=nonce,
            request_id=request_id,
            method=method,
            target=target,
            body_sha256=digest,
        )
        signature = self.private_key.sign(message, ec.ECDSA(hashes.SHA256()))
        return {
            "client_id": "android-owner-1",
            "timestamp": timestamp,
            "nonce": nonce,
            "request_id": request_id,
            "method": method,
            "target": target,
            "body_sha256": digest,
            "signature": signature_override or base64.b64encode(signature).decode("ascii"),
        }, body, method, target

    def test_one_time_owner_pairing_and_registration(self):
        self.assertTrue(self.code)
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.register_client(
                pairing_code=self.code,
                client_id="android-owner-2",
                public_key_pem=self.public_pem,
                now=self.now + 1,
            )
        self.assertEqual(ctx.exception.code, "invalid_or_expired_pairing_code")

    def test_pairing_requires_owner_confirmation(self):
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.issue_pairing_code(owner_confirmed=False, now=self.now)
        self.assertEqual(ctx.exception.code, "owner_confirmation_required")

    def test_pairing_code_expires(self):
        code = self.store.issue_pairing_code(owner_confirmed=True, now=self.now, ttl_seconds=30)
        another_key = ec.generate_private_key(ec.SECP256R1())
        pem = another_key.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode("ascii")
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.register_client(
                pairing_code=code, client_id="expired-client", public_key_pem=pem,
                now=self.now + 30,
            )
        self.assertEqual(ctx.exception.code, "invalid_or_expired_pairing_code")

    def test_valid_signed_request_is_accepted(self):
        envelope, body, method, target = self.signed()
        result = self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now)
        self.assertEqual(result.outcome, "accepted")
        self.assertEqual(result.client_id, "android-owner-1")

    def test_unknown_client_is_denied(self):
        envelope, body, method, target = self.signed()
        envelope["client_id"] = "unknown-client"
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now)
        self.assertEqual(ctx.exception.code, "unknown_or_revoked_client")

    def test_revoked_client_is_denied(self):
        self.store.revoke_client("android-owner-1", now=self.now)
        envelope, body, method, target = self.signed()
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now)
        self.assertEqual(ctx.exception.code, "unknown_or_revoked_client")

    def test_invalid_signature_is_denied(self):
        envelope, body, method, target = self.signed(signature_override=base64.b64encode(b"x" * 70).decode())
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now)
        self.assertEqual(ctx.exception.code, "invalid_signature")

    def test_body_tampering_is_denied(self):
        envelope, body, method, target = self.signed()
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.verify_and_claim(envelope, body=body + b"!", method=method, target=target, now=self.now)
        self.assertEqual(ctx.exception.code, "body_hash_mismatch")

    def test_method_or_path_mismatch_is_denied(self):
        envelope, body, method, target = self.signed()
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.verify_and_claim(envelope, body=body, method="GET", target=target, now=self.now)
        self.assertEqual(ctx.exception.code, "request_binding_mismatch")

    def test_stale_timestamp_is_denied(self):
        envelope, body, method, target = self.signed(timestamp=self.now - 61)
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now)
        self.assertEqual(ctx.exception.code, "stale_timestamp")

    def test_timestamp_window_boundary_is_accepted(self):
        envelope, body, method, target = self.signed(timestamp=self.now + 60)
        result = self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now)
        self.assertEqual(result.outcome, "accepted")

    def test_reused_nonce_is_denied(self):
        envelope, body, method, target = self.signed()
        first = self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now)
        self.assertEqual(first.outcome, "accepted")
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now)
        self.assertEqual(ctx.exception.code, "replayed_nonce")

    def test_fresh_nonce_same_request_id_is_idempotent_duplicate(self):
        first_env, body, method, target = self.signed(request_id="same-id")
        second_env, _, _, _ = self.signed(request_id="same-id")
        first = self.store.verify_and_claim(first_env, body=body, method=method, target=target, now=self.now)
        second = self.store.verify_and_claim(second_env, body=body, method=method, target=target, now=self.now)
        self.assertEqual(first.outcome, "accepted")
        self.assertEqual(second.outcome, "duplicate")

    def test_same_request_id_with_changed_body_is_conflict(self):
        first_env, body, method, target = self.signed(request_id="same-id")
        second_env, changed_body, _, _ = self.signed(request_id="same-id", body=b'{"hello":"changed"}')
        self.store.verify_and_claim(first_env, body=body, method=method, target=target, now=self.now)
        with self.assertRaises(IPCAuthError) as ctx:
            self.store.verify_and_claim(second_env, body=changed_body, method=method, target=target, now=self.now)
        self.assertEqual(ctx.exception.code, "request_id_conflict")

    def test_concurrent_same_request_id_allows_one_new_claim(self):
        envelopes = [self.signed(request_id="race-id") for _ in range(2)]
        barrier = threading.Barrier(2)

        def run(item):
            envelope, body, method, target = item
            barrier.wait(timeout=5)
            return self.store.verify_and_claim(envelope, body=body, method=method, target=target, now=self.now).outcome

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(run, envelopes))
        self.assertCountEqual(outcomes, ["accepted", "duplicate"])

    def test_canonical_target_rejects_ambiguous_forms(self):
        from ipc_auth import canonical_target
        with self.assertRaises(IPCAuthError) as ctx:
            canonical_target("/v1/../chat")
        self.assertEqual(ctx.exception.code, "invalid_target")

    def test_canonical_target_rejects_encoded_dot_segments(self):
        from ipc_auth import canonical_target
        for target in ("/v1/%2E%2E/chat", "/v1/%2e%2e/chat"):
            with self.subTest(target=target), self.assertRaises(IPCAuthError):
                canonical_target(target)

    def test_canonical_target_rejects_encoded_path_separators(self):
        from ipc_auth import canonical_target
        for target in ("/v1%2Fadmin", "/v1%5Cadmin"):
            with self.subTest(target=target), self.assertRaises(IPCAuthError):
                canonical_target(target)

    def test_canonical_target_rejects_encoded_controls(self):
        from ipc_auth import canonical_target
        for target in ("/v1/chat%0A", "/v1/chat?value=%00"):
            with self.subTest(target=target), self.assertRaises(IPCAuthError):
                canonical_target(target)

    def test_canonical_target_preserves_safe_uppercase_escape(self):
        from ipc_auth import canonical_target
        self.assertEqual(canonical_target("/v1/items/%20?tag=a%2Fb"), "/v1/items/%20?tag=a%2Fb")


class GatewayBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.expected_host = "127.0.0.1:8768"
        self.allowed = {"https://appassets.androidplatform.net"}

    def test_allowed_json_mutation(self):
        validate_gateway_boundary(
            method="POST", host=self.expected_host, origin=next(iter(self.allowed)),
            content_type="application/json; charset=utf-8", expected_host=self.expected_host,
            allowed_origins=self.allowed,
        )

    def test_invalid_host_rejected(self):
        with self.assertRaises(IPCAuthError) as ctx:
            validate_gateway_boundary(
                method="POST", host="evil.example", origin=next(iter(self.allowed)),
                content_type="application/json", expected_host=self.expected_host,
                allowed_origins=self.allowed,
            )
        self.assertEqual(ctx.exception.code, "invalid_host")

    def test_missing_or_disallowed_origin_rejected(self):
        for origin in (None, "https://attacker.example"):
            with self.subTest(origin=origin), self.assertRaises(IPCAuthError) as ctx:
                validate_gateway_boundary(
                    method="POST", host=self.expected_host, origin=origin,
                    content_type="application/json", expected_host=self.expected_host,
                    allowed_origins=self.allowed,
                )
            self.assertEqual(ctx.exception.code, "origin_not_allowed")

    def test_wildcard_origin_policy_rejected(self):
        with self.assertRaises(IPCAuthError):
            validate_gateway_boundary(
                method="POST", host=self.expected_host, origin="https://attacker.example",
                content_type="application/json", expected_host=self.expected_host,
                allowed_origins={"*"},
            )

    def test_non_json_mutation_rejected(self):
        with self.assertRaises(IPCAuthError) as ctx:
            validate_gateway_boundary(
                method="POST", host=self.expected_host, origin=next(iter(self.allowed)),
                content_type="text/plain", expected_host=self.expected_host,
                allowed_origins=self.allowed,
            )
        self.assertEqual(ctx.exception.code, "json_content_type_required")

    def test_options_requires_allowed_origin_and_method(self):
        validate_gateway_boundary(
            method="OPTIONS", host=self.expected_host, origin=next(iter(self.allowed)),
            content_type=None, expected_host=self.expected_host,
            allowed_origins=self.allowed, requested_method="POST",
        )
        with self.assertRaises(IPCAuthError):
            validate_gateway_boundary(
                method="OPTIONS", host=self.expected_host, origin=next(iter(self.allowed)),
                content_type=None, expected_host=self.expected_host,
                allowed_origins=self.allowed, requested_method="DELETE",
            )

    def test_options_rejects_unapproved_requested_header(self):
        with self.assertRaises(IPCAuthError) as ctx:
            validate_gateway_boundary(
                method="OPTIONS", host=self.expected_host, origin=next(iter(self.allowed)),
                content_type=None, expected_host=self.expected_host,
                allowed_origins=self.allowed, requested_method="POST",
                requested_headers="content-type, x-unknown-header",
            )
        self.assertEqual(ctx.exception.code, "preflight_headers_not_allowed")

    def test_options_accepts_canonical_ipc_header_allowlist(self):
        validate_gateway_boundary(
            method="OPTIONS", host=self.expected_host, origin=next(iter(self.allowed)),
            content_type=None, expected_host=self.expected_host,
            allowed_origins=self.allowed, requested_method="POST",
            requested_headers=(
                "Content-Type, X-Aadhini-Client-ID, X-Aadhini-Timestamp, "
                "X-Aadhini-Nonce, X-Aadhini-Request-ID, "
                "X-Aadhini-Body-SHA256, X-Aadhini-Signature"
            ),
        )

    def test_options_rejects_malformed_requested_header_list(self):
        with self.assertRaises(IPCAuthError) as ctx:
            validate_gateway_boundary(
                method="OPTIONS", host=self.expected_host, origin=next(iter(self.allowed)),
                content_type=None, expected_host=self.expected_host,
                allowed_origins=self.allowed, requested_method="POST",
                requested_headers="content-type,,x-aadhini-signature",
            )
        self.assertEqual(ctx.exception.code, "preflight_headers_invalid")

    def test_unsupported_method_rejected(self):
        with self.assertRaises(IPCAuthError) as ctx:
            validate_gateway_boundary(
                method="TRACE", host=self.expected_host, origin=next(iter(self.allowed)),
                content_type=None, expected_host=self.expected_host,
                allowed_origins=self.allowed,
            )
        self.assertEqual(ctx.exception.code, "method_not_allowed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
