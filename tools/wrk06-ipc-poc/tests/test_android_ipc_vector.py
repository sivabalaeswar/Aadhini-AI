import base64
import hashlib
import unittest

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from ipc_auth import canonical_envelope_bytes
from verify_android_ipc_vector import verify_vector


class AndroidCanonicalIpcVectorTests(unittest.TestCase):
    def setUp(self):
        self.private_key = ec.generate_private_key(ec.SECP256R1())
        public_der = self.private_key.public_key().public_bytes(
            serialization.Encoding.DER,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        self.body = b'{"probe":"aadhini-wrk06-canonical-ipc-v1"}'
        self.digest = hashlib.sha256(self.body).hexdigest()
        self.fields = {
            "client_id": "android-owner-poc",
            "timestamp": 1800000000,
            "nonce": "A" * 32,
            "request_id": "wrk06-poc-1800000000",
            "method": "POST",
            "target": "/v1/wrk06/poc?probe=1",
            "body_sha256": self.digest,
        }
        message = canonical_envelope_bytes(**self.fields)
        signature = self.private_key.sign(message, ec.ECDSA(hashes.SHA256()))
        self.vector = {
            "format": "AADHINI-IPC-V1-ANDROID-POC",
            **self.fields,
            "body_b64": base64.b64encode(self.body).decode("ascii"),
            "signature_b64": base64.b64encode(signature).decode("ascii"),
            "public_key_x509_der_b64": base64.b64encode(public_der).decode("ascii"),
            "private_key_exported": False,
            "production_data_touched": False,
        }

    def test_valid_android_style_vector_verifies(self):
        report = verify_vector(self.vector)
        self.assertEqual(report["OVERALL"], "PASS")
        self.assertEqual(report["PUBLIC_KEY_CURVE"], "P-256")

    def test_tampered_body_hash_is_rejected(self):
        changed = dict(self.vector)
        changed["body_b64"] = base64.b64encode(self.body + b"!").decode("ascii")
        with self.assertRaisesRegex(ValueError, "body hash mismatch"):
            verify_vector(changed)

    def test_wrong_signature_is_rejected(self):
        changed = dict(self.vector)
        changed["signature_b64"] = base64.b64encode(b"x" * 70).decode("ascii")
        with self.assertRaises(Exception):
            verify_vector(changed)

    def test_private_key_export_marker_must_be_false(self):
        changed = dict(self.vector)
        changed["private_key_exported"] = True
        with self.assertRaisesRegex(ValueError, "unsafe vector marker"):
            verify_vector(changed)

    def test_physical_android_vector_passes_core_verify_and_claim(self):
        import tempfile
        from pathlib import Path
        from ipc_auth import IPCAuthStore

        public_key = serialization.load_der_public_key(
            base64.b64decode(self.vector["public_key_x509_der_b64"], validate=True)
        )
        public_pem = public_key.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("ascii")
        with tempfile.TemporaryDirectory() as temp_dir:
            store = IPCAuthStore(Path(temp_dir) / "disposable-android-vector.sqlite3")
            code = store.issue_pairing_code(
                owner_confirmed=True, now=self.vector["timestamp"]
            )
            store.register_client(
                pairing_code=code,
                client_id=self.vector["client_id"],
                public_key_pem=public_pem,
                now=self.vector["timestamp"],
            )
            envelope = {
                "client_id": self.vector["client_id"],
                "timestamp": self.vector["timestamp"],
                "nonce": self.vector["nonce"],
                "request_id": self.vector["request_id"],
                "method": self.vector["method"],
                "target": self.vector["target"],
                "body_sha256": self.vector["body_sha256"],
                "signature": self.vector["signature_b64"],
            }
            result = store.verify_and_claim(
                envelope,
                body=base64.b64decode(self.vector["body_b64"], validate=True),
                method=self.vector["method"],
                target=self.vector["target"],
                now=self.vector["timestamp"],
            )
            self.assertEqual(result.outcome, "accepted")
            self.assertEqual(result.client_id, self.vector["client_id"])
            self.assertEqual(result.request_id, self.vector["request_id"])


if __name__ == "__main__":
    unittest.main()
