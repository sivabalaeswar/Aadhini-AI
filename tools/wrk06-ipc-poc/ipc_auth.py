"""Disposable WRK-06 authenticated IPC proof-of-concept.

This module is intentionally not wired into the live Aadhini Core or Gateway.
It demonstrates the Core-side signing, pairing, freshness, nonce and request
claim checks using a disposable SQLite database and ECDSA P-256 public keys.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Optional
from urllib.parse import urlsplit

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


PROTOCOL_PREFIX = b"AADHINI-IPC-V1\n"
TIMESTAMP_WINDOW_SECONDS = 60
MIN_NONCE_RETENTION_SECONDS = 300
DEFAULT_PAIRING_TTL_SECONDS = 180
MAX_PAIRING_TTL_SECONDS = 300
_CLIENT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,63}$")
_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_NONCE_RE = re.compile(r"^[A-Za-z0-9_-]{22,86}$")
_HEX_RE = re.compile(r"^[0-9a-f]{64}$")
_PERCENT_RE = re.compile(r"%(?![0-9A-F]{2})")
_ALLOWED_CORS_HEADERS = {
    "content-type",
    "x-aadhini-client-id",
    "x-aadhini-timestamp",
    "x-aadhini-nonce",
    "x-aadhini-request-id",
    "x-aadhini-body-sha256",
    "x-aadhini-signature",
}


class IPCAuthError(Exception):
    """Safe, stable error code; never includes secret or request content."""

    def __init__(self, code: str, http_status: int = 401):
        super().__init__(code)
        self.code = code
        self.http_status = http_status


@dataclass(frozen=True)
class AuthDecision:
    """Outcome of a signed request claim."""

    outcome: str  # "accepted" or "duplicate"
    client_id: str
    request_id: str


def _ascii_field(value: str, field: str, max_len: int) -> bytes:
    if not isinstance(value, str) or not value or len(value) > max_len:
        raise IPCAuthError("invalid_envelope", 400)
    if any(ord(ch) < 0x21 or ord(ch) > 0x7E for ch in value):
        raise IPCAuthError("invalid_envelope", 400)
    try:
        return value.encode("ascii")
    except UnicodeEncodeError:
        raise IPCAuthError("invalid_envelope", 400) from None


def canonical_target(target: str) -> str:
    """Validate origin-form request-target and retain its exact ASCII bytes.

    The exact request-target representation is signed. This avoids silently
    normalizing path/query forms differently in the client and HTTP server.
    The HTTP adapter must pass the raw origin-form target it actually routes.
    """
    _ascii_field(target, "target", 2048)
    if target.startswith("//") or "\\" in target or "#" in target:
        raise IPCAuthError("invalid_target", 400)
    parts = urlsplit(target)
    if parts.scheme or parts.netloc or not parts.path.startswith("/"):
        raise IPCAuthError("invalid_target", 400)
    if _PERCENT_RE.search(target):
        raise IPCAuthError("invalid_target", 400)
    # Reject encoded control bytes everywhere: downstream URL parsers must not
    # receive hidden CR/LF/NUL characters after percent-decoding.
    for match in re.finditer(r"%([0-9A-F]{2})", target):
        octet = int(match.group(1), 16)
        if octet < 0x20 or octet == 0x7F:
            raise IPCAuthError("invalid_target", 400)
    # Encoded path separators and dots can be decoded or normalized by an
    # upstream framework after signature verification, creating route aliases.
    encoded_path_octets = re.findall(r"%([0-9A-F]{2})", parts.path)
    if any(value in {"2E", "2F", "5C"} for value in encoded_path_octets):
        raise IPCAuthError("invalid_target", 400)
    if any(segment in (".", "..") for segment in parts.path.split("/")):
        raise IPCAuthError("invalid_target", 400)
    return target


def canonical_envelope_bytes(
    *, client_id: str, timestamp: int, nonce: str, request_id: str,
    method: str, target: str, body_sha256: str,
) -> bytes:
    if not isinstance(client_id, str) or not _CLIENT_ID_RE.fullmatch(client_id):
        raise IPCAuthError("invalid_envelope", 400)
    if isinstance(timestamp, bool) or not isinstance(timestamp, int) or timestamp < 0:
        raise IPCAuthError("invalid_envelope", 400)
    if not isinstance(request_id, str) or not _REQUEST_ID_RE.fullmatch(request_id):
        raise IPCAuthError("invalid_envelope", 400)
    if not isinstance(nonce, str) or not _NONCE_RE.fullmatch(nonce):
        raise IPCAuthError("invalid_nonce", 400)
    if not isinstance(method, str) or method not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
        raise IPCAuthError("invalid_method", 400)
    target = canonical_target(target)
    if not isinstance(body_sha256, str) or not _HEX_RE.fullmatch(body_sha256):
        raise IPCAuthError("invalid_body_hash", 400)

    fields = (
        client_id, str(timestamp), nonce, request_id, method, target, body_sha256,
    )
    encoded = [PROTOCOL_PREFIX]
    for value in fields:
        encoded.append(_ascii_field(value, "envelope_field", 2048))
        encoded.append(b"\n")
    return b"".join(encoded)


def body_digest(body: bytes) -> str:
    if not isinstance(body, bytes):
        raise TypeError("body must be raw bytes")
    return hashlib.sha256(body).hexdigest()


def new_nonce() -> str:
    """Generate a URL-safe nonce with 24 random bytes of entropy."""
    return secrets.token_urlsafe(24).rstrip("=")


def _load_p256_public_key(public_key_pem: str):
    if not isinstance(public_key_pem, str) or len(public_key_pem) > 4096:
        raise IPCAuthError("invalid_public_key", 400)
    try:
        key = serialization.load_pem_public_key(public_key_pem.encode("ascii"))
    except (ValueError, TypeError, UnicodeEncodeError):
        raise IPCAuthError("invalid_public_key", 400) from None
    if not isinstance(key, ec.EllipticCurvePublicKey) or not isinstance(key.curve, ec.SECP256R1):
        raise IPCAuthError("unsupported_public_key", 400)
    return key


def _decode_signature(signature_b64: str) -> bytes:
    if not isinstance(signature_b64, str) or len(signature_b64) > 1024:
        raise IPCAuthError("invalid_signature", 401)
    try:
        signature = base64.b64decode(signature_b64, validate=True)
    except (ValueError, binascii.Error):
        raise IPCAuthError("invalid_signature", 401) from None
    if not 64 <= len(signature) <= 80:
        raise IPCAuthError("invalid_signature", 401)
    return signature


class IPCAuthStore:
    """Core-side verifier and replay/idempotency ledger for disposable tests.

    Use a fresh, disposable DB in this POC. This class does not provide
    SQLCipher, Android Keystore access, TLS, or a production pairing UI.
    """

    def __init__(self, database_path: str | Path, *, nonce_retention_seconds: int = 300):
        if nonce_retention_seconds < MIN_NONCE_RETENTION_SECONDS:
            raise ValueError("nonce retention must be at least 300 seconds")
        self.database_path = str(database_path)
        self.nonce_retention_seconds = nonce_retention_seconds
        self._initialize()

    def _connect(self):
        db = sqlite3.connect(self.database_path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA busy_timeout=10000")
        return db

    @contextmanager
    def _db(self):
        db = self._connect()
        try:
            yield db
        finally:
            db.close()

    def _initialize(self):
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS clients (
                    client_id TEXT PRIMARY KEY,
                    public_key_pem TEXT NOT NULL,
                    created_at INTEGER NOT NULL,
                    revoked_at INTEGER
                );
                CREATE TABLE IF NOT EXISTS pairing_tokens (
                    token_hash TEXT PRIMARY KEY,
                    created_at INTEGER NOT NULL,
                    expires_at INTEGER NOT NULL,
                    consumed_at INTEGER
                );
                CREATE TABLE IF NOT EXISTS used_nonces (
                    client_id TEXT NOT NULL,
                    nonce TEXT NOT NULL,
                    seen_at INTEGER NOT NULL,
                    expires_at INTEGER NOT NULL,
                    PRIMARY KEY (client_id, nonce),
                    FOREIGN KEY (client_id) REFERENCES clients(client_id)
                );
                CREATE TABLE IF NOT EXISTS request_claims (
                    client_id TEXT NOT NULL,
                    request_id TEXT NOT NULL,
                    method TEXT NOT NULL,
                    target TEXT NOT NULL,
                    body_sha256 TEXT NOT NULL,
                    first_seen_at INTEGER NOT NULL,
                    PRIMARY KEY (client_id, request_id),
                    FOREIGN KEY (client_id) REFERENCES clients(client_id)
                );
                """
            )

    def issue_pairing_code(self, *, owner_confirmed: bool, now: Optional[int] = None,
                           ttl_seconds: int = DEFAULT_PAIRING_TTL_SECONDS) -> str:
        """Create a one-time pairing code; call only from an owner-only control."""
        if owner_confirmed is not True:
            raise IPCAuthError("owner_confirmation_required", 403)
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, int):
            raise ValueError("ttl_seconds must be an integer")
        if not 1 <= ttl_seconds <= MAX_PAIRING_TTL_SECONDS:
            raise ValueError("pairing TTL must be between 1 and 300 seconds")
        now = int(time.time()) if now is None else int(now)
        code = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(code.encode("ascii")).hexdigest()
        with self._db() as db:
            db.execute(
                "INSERT INTO pairing_tokens(token_hash, created_at, expires_at) VALUES(?,?,?)",
                (token_hash, now, now + ttl_seconds),
            )
        return code

    def register_client(self, *, pairing_code: str, client_id: str,
                        public_key_pem: str, now: Optional[int] = None) -> None:
        if not isinstance(client_id, str) or not _CLIENT_ID_RE.fullmatch(client_id):
            raise IPCAuthError("invalid_client_id", 400)
        _load_p256_public_key(public_key_pem)
        if not isinstance(pairing_code, str) or not 20 <= len(pairing_code) <= 128:
            raise IPCAuthError("invalid_pairing_code", 401)
        now = int(time.time()) if now is None else int(now)
        token_hash = hashlib.sha256(pairing_code.encode("utf-8")).hexdigest()
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            token = db.execute(
                "SELECT expires_at, consumed_at FROM pairing_tokens WHERE token_hash=?",
                (token_hash,),
            ).fetchone()
            if token is None or token["consumed_at"] is not None or token["expires_at"] <= now:
                db.rollback()
                raise IPCAuthError("invalid_or_expired_pairing_code", 401)
            try:
                db.execute(
                    "INSERT INTO clients(client_id, public_key_pem, created_at) VALUES(?,?,?)",
                    (client_id, public_key_pem, now),
                )
            except sqlite3.IntegrityError:
                db.rollback()
                raise IPCAuthError("client_already_registered", 409) from None
            db.execute(
                "UPDATE pairing_tokens SET consumed_at=? WHERE token_hash=? AND consumed_at IS NULL",
                (now, token_hash),
            )
            db.commit()

    def revoke_client(self, client_id: str, *, now: Optional[int] = None) -> None:
        now = int(time.time()) if now is None else int(now)
        with self._db() as db:
            cur = db.execute(
                "UPDATE clients SET revoked_at=? WHERE client_id=? AND revoked_at IS NULL",
                (now, client_id),
            )
            if cur.rowcount != 1:
                raise IPCAuthError("unknown_or_revoked_client", 401)

    def verify_and_claim(self, envelope: Mapping[str, object], *, body: bytes,
                         method: str, target: str, now: Optional[int] = None) -> AuthDecision:
        """Verify exact request and atomically claim its nonce/request ID.

        A return value of "duplicate" means the caller MUST NOT execute the
        capability again. A same-ID request with different method/target/body
        is rejected as a conflict. This is a single-use authorization claim,
        not proof of exactly-once side effects across an external DB/process.
        """
        required = {
            "client_id", "timestamp", "nonce", "request_id", "method",
            "target", "body_sha256", "signature",
        }
        if not isinstance(envelope, Mapping) or set(envelope.keys()) != required:
            raise IPCAuthError("invalid_envelope", 400)

        client_id = envelope["client_id"]
        timestamp = envelope["timestamp"]
        nonce = envelope["nonce"]
        request_id = envelope["request_id"]
        signed_method = envelope["method"]
        signed_target = envelope["target"]
        digest = envelope["body_sha256"]
        signature_b64 = envelope["signature"]
        now = int(time.time()) if now is None else int(now)

        if isinstance(timestamp, bool) or not isinstance(timestamp, int):
            raise IPCAuthError("invalid_timestamp", 401)
        if abs(now - timestamp) > TIMESTAMP_WINDOW_SECONDS:
            raise IPCAuthError("stale_timestamp", 401)
        if signed_method != method or signed_target != target:
            raise IPCAuthError("request_binding_mismatch", 401)
        target = canonical_target(target)
        actual_digest = body_digest(body)
        if not isinstance(digest, str) or not hmac.compare_digest(digest, actual_digest):
            raise IPCAuthError("body_hash_mismatch", 401)

        message = canonical_envelope_bytes(
            client_id=client_id, timestamp=timestamp, nonce=nonce,
            request_id=request_id, method=method, target=target,
            body_sha256=digest,
        )
        signature = _decode_signature(signature_b64)

        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            client = db.execute(
                "SELECT public_key_pem, revoked_at FROM clients WHERE client_id=?",
                (client_id,),
            ).fetchone()
            if client is None or client["revoked_at"] is not None:
                db.rollback()
                raise IPCAuthError("unknown_or_revoked_client", 401)
            public_key = _load_p256_public_key(client["public_key_pem"])
            try:
                public_key.verify(signature, message, ec.ECDSA(hashes.SHA256()))
            except InvalidSignature:
                db.rollback()
                raise IPCAuthError("invalid_signature", 401) from None

            db.execute("DELETE FROM used_nonces WHERE expires_at <= ?", (now,))
            try:
                db.execute(
                    "INSERT INTO used_nonces(client_id, nonce, seen_at, expires_at) VALUES(?,?,?,?)",
                    (client_id, nonce, now, now + self.nonce_retention_seconds),
                )
            except sqlite3.IntegrityError:
                db.rollback()
                raise IPCAuthError("replayed_nonce", 409) from None

            existing = db.execute(
                "SELECT method, target, body_sha256 FROM request_claims WHERE client_id=? AND request_id=?",
                (client_id, request_id),
            ).fetchone()
            if existing is not None:
                same_request = (
                    existing["method"] == method
                    and existing["target"] == target
                    and hmac.compare_digest(existing["body_sha256"], digest)
                )
                db.commit()
                if not same_request:
                    raise IPCAuthError("request_id_conflict", 409)
                return AuthDecision("duplicate", client_id, request_id)

            db.execute(
                "INSERT INTO request_claims(client_id, request_id, method, target, body_sha256, first_seen_at) "
                "VALUES(?,?,?,?,?,?)",
                (client_id, request_id, method, target, digest, now),
            )
            db.commit()
            return AuthDecision("accepted", client_id, request_id)
        finally:
            db.close()


def validate_gateway_boundary(*, method: str, host: str, origin: Optional[str],
                               content_type: Optional[str], expected_host: str,
                               allowed_origins: set[str],
                               requested_method: Optional[str] = None,
                               requested_headers: Optional[str] = None) -> None:
    """Strict pre-auth HTTP boundary for the POC (not wired into live Gateway)."""
    if not isinstance(host, str) or host != expected_host or "," in host or "@" in host:
        raise IPCAuthError("invalid_host", 400)
    if expected_host != "127.0.0.1:8768":
        raise IPCAuthError("invalid_host_policy", 500)

    if method == "OPTIONS":
        if origin is None or origin not in allowed_origins or "*" in allowed_origins:
            raise IPCAuthError("origin_not_allowed", 403)
        if requested_method not in {"GET", "POST"}:
            raise IPCAuthError("preflight_method_not_allowed", 405)
        if requested_headers is not None:
            if not isinstance(requested_headers, str):
                raise IPCAuthError("preflight_headers_invalid", 400)
            raw_headers = requested_headers.split(",")
            if not raw_headers or any(not item.strip() for item in raw_headers):
                raise IPCAuthError("preflight_headers_invalid", 400)
            normalized_headers = set()
            for item in raw_headers:
                header = item.strip().lower()
                if not re.fullmatch(r"[a-z0-9-]+", header):
                    raise IPCAuthError("preflight_headers_invalid", 400)
                normalized_headers.add(header)
            if not normalized_headers.issubset(_ALLOWED_CORS_HEADERS):
                raise IPCAuthError("preflight_headers_not_allowed", 403)
        return

    if method not in {"GET", "POST"}:
        raise IPCAuthError("method_not_allowed", 405)
    if origin is None or origin not in allowed_origins or "*" in allowed_origins:
        raise IPCAuthError("origin_not_allowed", 403)
    if method == "POST":
        media_type = (content_type or "").split(";", 1)[0].strip().lower()
        if media_type != "application/json":
            raise IPCAuthError("json_content_type_required", 415)
