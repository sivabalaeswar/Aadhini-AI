"""Verify a public-only Android Keystore canonical IPC POC vector."""
from __future__ import annotations

import base64
import hashlib
import json
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from ipc_auth import canonical_envelope_bytes


def verify_vector(data: dict) -> dict:
    required = {
        "format", "client_id", "timestamp", "nonce", "request_id",
        "method", "target", "body_b64", "body_sha256", "signature_b64",
        "public_key_x509_der_b64", "private_key_exported", "production_data_touched",
    }
    if not isinstance(data, dict) or set(data) != required:
        raise ValueError("invalid vector fields")
    if data["format"] != "AADHINI-IPC-V1-ANDROID-POC":
        raise ValueError("unsupported vector format")
    if data["private_key_exported"] is not False or data["production_data_touched"] is not False:
        raise ValueError("unsafe vector marker")

    body = base64.b64decode(data["body_b64"], validate=True)
    actual_digest = hashlib.sha256(body).hexdigest()
    if actual_digest != data["body_sha256"]:
        raise ValueError("body hash mismatch")
    public_der = base64.b64decode(data["public_key_x509_der_b64"], validate=True)
    public_key = serialization.load_der_public_key(public_der)
    if not isinstance(public_key, ec.EllipticCurvePublicKey) or not isinstance(public_key.curve, ec.SECP256R1):
        raise ValueError("public key must be ECDSA P-256")
    signature = base64.b64decode(data["signature_b64"], validate=True)
    message = canonical_envelope_bytes(
        client_id=data["client_id"],
        timestamp=data["timestamp"],
        nonce=data["nonce"],
        request_id=data["request_id"],
        method=data["method"],
        target=data["target"],
        body_sha256=data["body_sha256"],
    )
    public_key.verify(signature, message, ec.ECDSA(hashes.SHA256()))

    tampered = body + b"!"
    tampered_digest = hashlib.sha256(tampered).hexdigest()
    tampered_message = canonical_envelope_bytes(
        client_id=data["client_id"],
        timestamp=data["timestamp"],
        nonce=data["nonce"],
        request_id=data["request_id"],
        method=data["method"],
        target=data["target"],
        body_sha256=tampered_digest,
    )
    try:
        public_key.verify(signature, tampered_message, ec.ECDSA(hashes.SHA256()))
    except InvalidSignature:
        tamper_rejected = True
    else:
        tamper_rejected = False
    if not tamper_rejected:
        raise ValueError("tampered body unexpectedly verified")
    return {
        "ANDROID_CANONICAL_REQUEST_SIGNATURE_VERIFY": "PASS",
        "TAMPERED_BODY_REJECTED": "PASS",
        "PUBLIC_KEY_CURVE": "P-256",
        "SIGNATURE_ENCODING": "DER",
        "PRIVATE_KEY_EXPORTED": "NO",
        "PRODUCTION_DATA_TOUCHED": "NO",
        "OVERALL": "PASS",
    }


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python verify_android_ipc_vector.py wrk06_canonical_ipc_vector.json", file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        report = verify_vector(data)
    except Exception as exc:
        print(f"ANDROID_CANONICAL_REQUEST_SIGNATURE_VERIFY=FAIL")
        print(f"ERROR_CLASS={type(exc).__name__}")
        return 1
    for key, value in report.items():
        print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
