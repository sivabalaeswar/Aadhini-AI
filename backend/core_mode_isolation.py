"""WRK-05B Core mode authority, conversation isolation, and Intimacy vault engine.

Core remains the sole mode and memory authority for Aadhini OS / NiRa.
This module uses explicit DB paths (defaulting to in-memory SQLite for tests)
so live Termux services and production databases are never touched.
"""
from __future__ import annotations

import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import json
import secrets
import sqlite3
import threading
import time
from copy import deepcopy
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import unquote
from uuid import uuid4

CANONICAL_MODES: Tuple[str, ...] = (
    "normal",
    "work",
    "task",
    "emotional",
    "guardian",
    "intimacy",
)
STANDARD_MODES: Tuple[str, ...] = (
    "normal",
    "work",
    "task",
    "emotional",
    "guardian",
)
INTIMACY_MODE = "intimacy"
LEGACY_MODE_ALIASES = {"companion"}
LEGACY_CONTEXT_TOKENS: Tuple[str, ...] = (
    "bike",
    "tv_kids",
    "tv_entertainment",
    "tv_work",
    "avita_work",
)
NON_INTERACTIVE_ACTIVATION_SOURCES = {
    "scheduler",
    "background",
    "notification",
    "boot",
    "automation",
    "classifier",
    "llm_intent",
}
INTERACTIVE_ACTIVATION_SOURCE = "user_interactive"
LEGACY_DEFAULT_CONVERSATION_ID = "__legacy_default__"
VAULT_STANDARD = "standard"
VAULT_INTIMACY = "intimacy"
DEFAULT_MODE = "normal"
IDEMPOTENCY_RETENTION_SECONDS = 30 * 24 * 60 * 60

_CONVERSATION_MODE_PATH_PREFIX = "/v1/conversations/"
_CONVERSATION_MODE_PATH_SUFFIX = "/mode"


class CoreModeError(ValueError):
    """Canonical error raised by the Core mode engine."""

    def __init__(
        self,
        code: str,
        message: str,
        http_status: int,
        retryable: bool = False,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status
        self.retryable = retryable

    def to_payload(self, request_id: Optional[str] = None) -> Dict[str, Any]:
        return {
            "ok": False,
            "request_id": request_id,
            "error": {
                "code": self.code,
                "message": self.message,
                "retryable": self.retryable,
            },
        }


def _canonical_json_hash(payload: Any) -> str:
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _non_empty_string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CoreModeError(
            "invalid_request",
            f"{field} must be a non-empty string.",
            400,
        )
    return value.strip()


def _optional_string(value: Any, field: str) -> Optional[str]:
    if value is None:
        return None
    if not isinstance(value, str):
        raise CoreModeError("invalid_request", f"{field} must be a string.", 400)
    stripped = value.strip()
    return stripped or None


def _validate_canonical_mode(mode: Any, *, allow_none: bool = False) -> Optional[str]:
    if mode is None:
        if allow_none:
            return None
        raise CoreModeError("invalid_request", "mode must be a non-empty string.", 400)
    if not isinstance(mode, str) or not mode.strip():
        raise CoreModeError("invalid_request", "mode must be a non-empty string.", 400)
    normalized = mode.strip()
    if normalized in LEGACY_MODE_ALIASES:
        raise CoreModeError(
            "invalid_request",
            "Legacy mode alias is not permitted inside Core; use canonical mode 'normal'.",
            400,
        )
    if normalized in LEGACY_CONTEXT_TOKENS:
        raise CoreModeError(
            "invalid_request",
            f"Context token '{normalized}' is not a valid mode; supply it in environment metadata.",
            400,
        )
    if normalized not in CANONICAL_MODES:
        raise CoreModeError(
            "invalid_request",
            f"Unsupported mode '{normalized}'.",
            400,
        )
    return normalized


class _VaultCipher:
    """AES-256-GCM wrapper. Key custody is external; this class never creates a durable key."""

    def __init__(self, key: bytes) -> None:
        if not isinstance(key, (bytes, bytearray)) or len(key) != 32:
            raise ValueError("intimacy_key must be exactly 32 bytes (AES-256).")
        self._aead = AESGCM(bytes(key))

    def seal(self, plaintext: str) -> Tuple[bytes, bytes, bytes]:
        nonce = secrets.token_bytes(12)
        sealed = self._aead.encrypt(nonce, plaintext.encode("utf-8"), b"aadhini-intimacy-v2")
        # AESGCM appends its 16-byte authentication tag to the ciphertext.
        return nonce, sealed, b""

    def unseal(self, nonce: bytes, ciphertext: bytes, tag: bytes) -> str:
        if tag:
            raise CoreModeError("permission_denied", "Unsupported legacy vault authentication format.", 403)
        try:
            raw = self._aead.decrypt(nonce, ciphertext, b"aadhini-intimacy-v2")
        except Exception as exc:
            raise CoreModeError(
                "permission_denied",
                "Intimacy vault authentication failed.",
                403,
            ) from exc
        return raw.decode("utf-8")


def _default_provider(context: Dict[str, Any]) -> Dict[str, Any]:
    mode = context["effective_mode"]
    conv_id = context["conversation_id"]
    message = context["message"]
    return {
        "reply": f"[{mode}] ({conv_id}) {message}",
        "mode": mode,
        "provider": "AadhiniCore",
        "model": "core-deterministic-v1",
        "action_status": "response_only",
        "memory_used": bool(context.get("memories")),
        "memory_saved": True,
    }


def _open_sqlite(db_path: str | Path) -> sqlite3.Connection:
    target = str(db_path)
    if target != ":memory:":
        Path(target).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target, check_same_thread=False, isolation_level=None)
    conn.row_factory = sqlite3.Row
    return conn


class CoreModeStore:
    """Authoritative per-conversation mode store and isolated Intimacy vault."""

    def __init__(
        self,
        main_db_path: str | Path = ":memory:",
        intimacy_db_path: str | Path = ":memory:",
        *,
        provider_fn: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None,
        intimacy_key: Optional[bytes] = None,
    ) -> None:
        self._lock = threading.RLock()
        persistent_store = str(main_db_path) != ":memory:" or str(intimacy_db_path) != ":memory:"
        if intimacy_key is None and persistent_store:
            raise CoreModeError(
                "key_unavailable",
                "A durable externally provisioned Intimacy key is required for persistent storage.",
                503,
            )
        self._test_only_ephemeral_key = intimacy_key is None
        self._cipher = _VaultCipher(intimacy_key if intimacy_key is not None else secrets.token_bytes(32))
        self._main_db = _open_sqlite(main_db_path)
        self._intimacy_db = _open_sqlite(intimacy_db_path)
        self._provider_fn = provider_fn or _default_provider
        self._session_epoch = 1
        # Intimacy interactive unlocks stay ephemeral in memory for the live session only
        # and are cleared on app close/reopen (`reset_session`).
        self._unlocked_intimacy: Dict[str, int] = {}
        self._init_schemas()

    def close(self) -> None:
        with self._lock:
            self._main_db.close()
            self._intimacy_db.close()

    def _init_schemas(self) -> None:
        with self._lock:
            self._main_db.executescript(
                """
                CREATE TABLE IF NOT EXISTS system_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS conversations (
                    conversation_id TEXT PRIMARY KEY,
                    mode_override TEXT NULL,
                    vault_scope TEXT NOT NULL DEFAULT 'standard' CHECK(vault_scope = 'standard'),
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS conversation_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    vault_scope TEXT NOT NULL DEFAULT 'standard' CHECK(vault_scope = 'standard'),
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    mode_used TEXT NOT NULL,
                    request_id TEXT,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS memory_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    scope_type TEXT NOT NULL DEFAULT 'conversation',
                    vault_scope TEXT NOT NULL DEFAULT 'standard' CHECK(vault_scope = 'standard'),
                    category TEXT NOT NULL DEFAULT 'note',
                    content TEXT NOT NULL,
                    pinned INTEGER NOT NULL DEFAULT 0,
                    expires_at REAL NULL,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS character_identity_proposals (
                    proposal_id TEXT PRIMARY KEY,
                    trait_summary TEXT NOT NULL,
                    category TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    decided_at REAL NULL
                );
                CREATE TABLE IF NOT EXISTS character_identity_traits (
                    trait_id TEXT PRIMARY KEY,
                    proposal_id TEXT NOT NULL,
                    trait_summary TEXT NOT NULL,
                    category TEXT NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1,
                    approved_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS idempotency_records (
                    request_id TEXT PRIMARY KEY,
                    operation TEXT NOT NULL,
                    payload_hash TEXT NOT NULL,
                    http_status INTEGER NOT NULL,
                    response_json TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                """
            )
            self._intimacy_db.executescript(
                """
                CREATE TABLE IF NOT EXISTS intimacy_conversations (
                    conversation_id TEXT PRIMARY KEY,
                    vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS intimacy_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                    role TEXT NOT NULL,
                    nonce BLOB NOT NULL,
                    sealed_content BLOB NOT NULL,
                    mac BLOB NOT NULL,
                    mode_used TEXT NOT NULL,
                    request_id TEXT,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS intimacy_memory_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    scope_type TEXT NOT NULL DEFAULT 'intimacy_vault',
                    vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                    category TEXT NOT NULL DEFAULT 'intimacy_note',
                    source TEXT NULL,
                    nonce BLOB NOT NULL,
                    sealed_content BLOB NOT NULL,
                    mac BLOB NOT NULL,
                    pinned INTEGER NOT NULL DEFAULT 0,
                    expires_at REAL NULL,
                    created_at REAL NOT NULL
                );
                """
            )
            now = time.time()
            row = self._main_db.execute(
                "SELECT value FROM system_settings WHERE key = 'global_default_mode'"
            ).fetchone()
            if row is None:
                self._main_db.execute(
                    "INSERT INTO system_settings(key, value, updated_at) VALUES (?, ?, ?)",
                    ("global_default_mode", DEFAULT_MODE, now),
                )
            epoch_row = self._main_db.execute(
                "SELECT value FROM system_settings WHERE key = 'session_epoch'"
            ).fetchone()
            if epoch_row is None:
                self._main_db.execute(
                    "INSERT INTO system_settings(key, value, updated_at) VALUES (?, ?, ?)",
                    ("session_epoch", str(self._session_epoch), now),
                )
            else:
                self._session_epoch = int(epoch_row["value"])

    def _get_setting(self, key: str, default: str) -> str:
        row = self._main_db.execute(
            "SELECT value FROM system_settings WHERE key = ?",
            (key,),
        ).fetchone()
        return row["value"] if row is not None else default

    def _lookup_idempotency(
        self,
        request_id: str,
        operation: str,
        payload_hash: str,
    ) -> Optional[Tuple[int, Dict[str, Any]]]:
        # Only completed responses are persisted in this table. Expire them after
        # the contract's 30-day replay window before resolving a new request ID.
        self._main_db.execute(
            "DELETE FROM idempotency_records WHERE created_at < ?",
            (time.time() - IDEMPOTENCY_RETENTION_SECONDS,),
        )
        row = self._main_db.execute(
            "SELECT operation, payload_hash, http_status, response_json FROM idempotency_records WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        if row is None:
            return None
        if row["operation"] != operation or row["payload_hash"] != payload_hash:
            raise CoreModeError(
                "idempotency_conflict",
                "request_id was already used with a different payload or operation.",
                409,
            )
        return int(row["http_status"]), json.loads(row["response_json"])

    def _record_idempotency(
        self,
        request_id: str,
        operation: str,
        payload_hash: str,
        http_status: int,
        response: Dict[str, Any],
        now: float,
    ) -> None:
        self._main_db.execute(
            """
            INSERT INTO idempotency_records(request_id, operation, payload_hash, http_status, response_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                request_id,
                operation,
                payload_hash,
                http_status,
                json.dumps(response, sort_keys=True, ensure_ascii=False),
                now,
            ),
        )

    def _is_standard_conversation(self, conversation_id: str) -> Optional[sqlite3.Row]:
        return self._main_db.execute(
            "SELECT conversation_id, mode_override, vault_scope FROM conversations WHERE conversation_id = ?",
            (conversation_id,),
        ).fetchone()

    def _is_intimacy_conversation(self, conversation_id: str) -> Optional[sqlite3.Row]:
        return self._intimacy_db.execute(
            "SELECT conversation_id, vault_scope FROM intimacy_conversations WHERE conversation_id = ?",
            (conversation_id,),
        ).fetchone()

    def _require_interactive_intimacy(
        self,
        activation_source: Optional[str],
        *,
        action_label: str,
    ) -> None:
        if activation_source in NON_INTERACTIVE_ACTIVATION_SOURCES:
            raise CoreModeError(
                "permission_denied",
                f"Intimacy cannot be activated from '{activation_source}'.",
                403,
            )
        if activation_source != INTERACTIVE_ACTIVATION_SOURCE:
            raise CoreModeError(
                "permission_denied",
                f"Explicit user_interactive activation is required to {action_label}.",
                403,
            )

    def _is_intimacy_unlocked(self, conversation_id: str) -> bool:
        return self._unlocked_intimacy.get(conversation_id) == self._session_epoch

    def get_default_mode(self) -> Dict[str, Any]:
        with self._lock:
            mode = self._get_setting("global_default_mode", DEFAULT_MODE)
            if mode not in STANDARD_MODES:
                mode = DEFAULT_MODE
            return {
                "ok": True,
                "global_default_mode": mode,
                "supported_modes": list(CANONICAL_MODES),
                "standard_modes": list(STANDARD_MODES),
                "session_epoch": self._session_epoch,
            }

    def set_default_mode(
        self,
        mode: str,
        *,
        request_id: str,
    ) -> Dict[str, Any]:
        req_id = _non_empty_string(request_id, "request_id")
        validated = _validate_canonical_mode(mode, allow_none=False)
        if validated == INTIMACY_MODE:
            raise CoreModeError(
                "invalid_request",
                "intimacy cannot be configured as the global default mode.",
                400,
            )
        payload_hash = _canonical_json_hash({"op": "set_default_mode", "mode": validated})
        with self._lock:
            cached = self._lookup_idempotency(req_id, "set_default_mode", payload_hash)
            if cached is not None:
                return deepcopy(cached[1])
            now = time.time()
            self._main_db.execute("BEGIN")
            try:
                self._main_db.execute(
                    """
                    INSERT INTO system_settings(key, value, updated_at)
                    VALUES ('global_default_mode', ?, ?)
                    ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
                    """,
                    (validated, now),
                )
                result = {
                    "ok": True,
                    "request_id": req_id,
                    "global_default_mode": validated,
                    "session_epoch": self._session_epoch,
                }
                self._record_idempotency(req_id, "set_default_mode", payload_hash, 200, result, now)
                self._main_db.execute("COMMIT")
                return deepcopy(result)
            except Exception:
                self._main_db.execute("ROLLBACK")
                raise

    def get_conversation_mode(self, conversation_id: str) -> Dict[str, Any]:
        cid = _non_empty_string(conversation_id, "conversation_id")
        with self._lock:
            global_default = self.get_default_mode()["global_default_mode"]
            intimacy_row = self._is_intimacy_conversation(cid)
            if intimacy_row is not None:
                unlocked = self._is_intimacy_unlocked(cid)
                return {
                    "ok": True,
                    "conversation_id": cid,
                    "effective_mode": INTIMACY_MODE if unlocked else DEFAULT_MODE,
                    "mode_override": INTIMACY_MODE if unlocked else None,
                    "global_default_mode": global_default,
                    "mode_source": "intimacy_vault" if unlocked else "reset_locked",
                    "vault_scope": VAULT_INTIMACY,
                    "intimacy_active": unlocked,
                    "requires_explicit_unlock": not unlocked,
                    "session_epoch": self._session_epoch,
                }
            std_row = self._is_standard_conversation(cid)
            mode_override = std_row["mode_override"] if std_row is not None else None
            effective = mode_override if mode_override in STANDARD_MODES else global_default
            return {
                "ok": True,
                "conversation_id": cid,
                "effective_mode": effective,
                "mode_override": mode_override,
                "global_default_mode": global_default,
                "mode_source": "conversation_override" if mode_override else "global_default",
                "vault_scope": VAULT_STANDARD,
                "intimacy_active": False,
                "requires_explicit_unlock": False,
                "session_epoch": self._session_epoch,
            }

    def switch_conversation_mode(
        self,
        conversation_id: str,
        *,
        mode: Optional[str],
        request_id: str,
        activation_source: Optional[str] = None,
        message: Optional[str] = None,
        environment: Optional[str] = None,
        client: Optional[str] = None,
        locale: Optional[str] = None,
    ) -> Dict[str, Any]:
        cid = _non_empty_string(conversation_id, "conversation_id")
        if cid == LEGACY_DEFAULT_CONVERSATION_ID:
            raise CoreModeError(
                "permission_denied",
                "Legacy slot cannot be managed via canonical conversation mode switching.",
                403,
            )
        req_id = _non_empty_string(request_id, "request_id")
        validated_mode = _validate_canonical_mode(mode, allow_none=True)
        act_src = _optional_string(activation_source, "activation_source")
        first_msg = _optional_string(message, "message")
        env = _optional_string(environment, "environment")
        cli = _optional_string(client, "client")
        loc = _optional_string(locale, "locale")

        canonical_payload = {
            "op": "switch_conversation_mode",
            "conversation_id": cid,
            "mode": validated_mode,
            "activation_source": act_src,
            "message": first_msg,
            "environment": env,
            "client": cli,
            "locale": loc,
        }
        payload_hash = _canonical_json_hash(canonical_payload)

        with self._lock:
            cached = self._lookup_idempotency(req_id, "switch_conversation_mode", payload_hash)
            if cached is not None:
                return deepcopy(cached[1])

            std_row = self._is_standard_conversation(cid)
            int_row = self._is_intimacy_conversation(cid)
            global_default = self.get_default_mode()["global_default_mode"]

            if validated_mode == INTIMACY_MODE:
                if std_row is not None:
                    raise CoreModeError(
                        "permission_denied",
                        "Cannot convert a standard conversation into an Intimacy vault.",
                        403,
                    )
                self._require_interactive_intimacy(act_src, action_label="enter Intimacy mode")
                target_vault = VAULT_INTIMACY
                target_effective = INTIMACY_MODE
                mode_source = "intimacy_vault"
            else:
                if int_row is not None:
                    raise CoreModeError(
                        "permission_denied",
                        "Cannot convert an Intimacy conversation into a standard vault.",
                        403,
                    )
                target_vault = VAULT_STANDARD
                target_effective = validated_mode if validated_mode is not None else global_default
                mode_source = (
                    "conversation_override" if validated_mode is not None else "global_default"
                )

            provider_result: Optional[Dict[str, Any]] = None
            if first_msg is not None:
                context = self._build_provider_context(
                    conversation_id=cid,
                    vault_scope=target_vault,
                    effective_mode=target_effective,
                    message=first_msg,
                    environment=env,
                    client=cli,
                    locale=loc,
                )
                provider_result = self._invoke_provider(context, req_id)

            now = time.time()
            self._main_db.execute("BEGIN")
            if target_vault == VAULT_INTIMACY:
                self._intimacy_db.execute("BEGIN")
            try:
                if target_vault == VAULT_INTIMACY:
                    self._intimacy_db.execute(
                        """
                        INSERT INTO intimacy_conversations(conversation_id, vault_scope, created_at, updated_at)
                        VALUES (?, 'intimacy', ?, ?)
                        ON CONFLICT(conversation_id) DO UPDATE SET updated_at = excluded.updated_at
                        """,
                        (cid, now, now),
                    )
                    if first_msg is not None and provider_result is not None:
                        self._append_intimacy_turn(
                            cid,
                            first_msg,
                            provider_result["reply"],
                            INTIMACY_MODE,
                            req_id,
                            now,
                        )
                else:
                    self._main_db.execute(
                        """
                        INSERT INTO conversations(conversation_id, mode_override, vault_scope, created_at, updated_at)
                        VALUES (?, ?, 'standard', ?, ?)
                        ON CONFLICT(conversation_id) DO UPDATE SET
                            mode_override = excluded.mode_override,
                            updated_at = excluded.updated_at
                        """,
                        (cid, validated_mode, now, now),
                    )
                    if first_msg is not None and provider_result is not None:
                        self._append_standard_turn(
                            cid,
                            first_msg,
                            provider_result["reply"],
                            target_effective,
                            req_id,
                            now,
                        )

                result: Dict[str, Any] = {
                    "ok": True,
                    "request_id": req_id,
                    "conversation_id": cid,
                    "effective_mode": target_effective,
                    "mode_override": validated_mode,
                    "global_default_mode": global_default,
                    "mode_source": mode_source,
                    "vault_scope": target_vault,
                    "override_persisted": True,
                    "intimacy_active": target_vault == VAULT_INTIMACY,
                    "session_epoch": self._session_epoch,
                }
                if first_msg is not None and provider_result is not None:
                    result["reply"] = provider_result["reply"]
                    result["mode"] = target_effective
                    result["provider"] = provider_result.get("provider", "AadhiniCore")
                    result["model"] = provider_result.get("model", "core-deterministic-v1")
                    result["action_status"] = provider_result.get("action_status", "response_only")
                    result["memory_used"] = bool(provider_result.get("memory_used", False))
                    result["memory_saved"] = bool(provider_result.get("memory_saved", True))

                self._record_idempotency(
                    req_id,
                    "switch_conversation_mode",
                    payload_hash,
                    200,
                    result,
                    now,
                )
                if target_vault == VAULT_INTIMACY:
                    self._intimacy_db.execute("COMMIT")
                self._main_db.execute("COMMIT")
                if target_vault == VAULT_INTIMACY:
                    self._unlocked_intimacy[cid] = self._session_epoch
                return deepcopy(result)
            except Exception:
                if target_vault == VAULT_INTIMACY:
                    self._intimacy_db.execute("ROLLBACK")
                self._main_db.execute("ROLLBACK")
                raise

    def chat(
        self,
        *,
        conversation_id: str,
        message: str,
        request_id: Optional[str] = None,
        mode_hint: Optional[str] = None,
        activation_source: Optional[str] = None,
        environment: Optional[str] = None,
        client: Optional[str] = None,
        locale: Optional[str] = None,
        is_legacy_endpoint: bool = False,
    ) -> Dict[str, Any]:
        cid = _non_empty_string(conversation_id, "conversation_id")
        msg = _non_empty_string(message, "message")
        req_id = _optional_string(request_id, "request_id") or str(uuid4())
        hint = _validate_canonical_mode(mode_hint, allow_none=True)
        act_src = _optional_string(activation_source, "activation_source")
        env = _optional_string(environment, "environment")
        cli = _optional_string(client, "client")
        loc = _optional_string(locale, "locale")

        if is_legacy_endpoint and hint == INTIMACY_MODE:
            raise CoreModeError(
                "permission_denied",
                "Legacy /chat endpoint cannot access Intimacy mode.",
                403,
            )

        payload_hash = _canonical_json_hash(
            {
                "op": "chat",
                "conversation_id": cid,
                "message": msg,
                "mode_hint": hint,
                "activation_source": act_src,
                "environment": env,
                "client": cli,
                "locale": loc,
                "is_legacy_endpoint": is_legacy_endpoint,
            }
        )

        with self._lock:
            cached = self._lookup_idempotency(req_id, "chat", payload_hash)
            if cached is not None:
                return deepcopy(cached[1])

            std_row = self._is_standard_conversation(cid)
            int_row = self._is_intimacy_conversation(cid)
            global_default = self.get_default_mode()["global_default_mode"]

            if act_src in NON_INTERACTIVE_ACTIVATION_SOURCES and (
                hint == INTIMACY_MODE or int_row is not None
            ):
                raise CoreModeError(
                    "permission_denied",
                    f"Intimacy cannot be triggered from non-interactive source '{act_src}'.",
                    403,
                )

            if int_row is not None:
                if hint is not None and hint != INTIMACY_MODE:
                    raise CoreModeError(
                        "permission_denied",
                        "Cannot execute standard mode inside an Intimacy conversation.",
                        403,
                    )
                if not self._is_intimacy_unlocked(cid):
                    if act_src == INTERACTIVE_ACTIVATION_SOURCE and hint == INTIMACY_MODE:
                        newly_unlocked_intimacy = True
                    else:
                        raise CoreModeError(
                            "permission_denied",
                            "Intimacy conversation does not auto-resume; explicit user_interactive unlock is required.",
                            403,
                        )
                else:
                    newly_unlocked_intimacy = False
                vault_scope = VAULT_INTIMACY
                effective_mode = INTIMACY_MODE
                mode_source = "intimacy_vault"
                existing_override: Optional[str] = None
            elif hint == INTIMACY_MODE:
                if std_row is not None:
                    raise CoreModeError(
                        "permission_denied",
                        "Cannot use Intimacy hint inside a standard conversation.",
                        403,
                    )
                self._require_interactive_intimacy(act_src, action_label="use Intimacy mode")
                vault_scope = VAULT_INTIMACY
                effective_mode = INTIMACY_MODE
                mode_source = "one_turn_hint"
                existing_override = None
                newly_unlocked_intimacy = True
            else:
                vault_scope = VAULT_STANDARD
                existing_override = std_row["mode_override"] if std_row is not None else None
                if hint is not None:
                    effective_mode = hint
                    mode_source = "one_turn_hint"
                elif existing_override in STANDARD_MODES:
                    effective_mode = existing_override
                    mode_source = "conversation_override"
                else:
                    effective_mode = global_default
                    mode_source = "global_default"
                newly_unlocked_intimacy = False

            context = self._build_provider_context(
                conversation_id=cid,
                vault_scope=vault_scope,
                effective_mode=effective_mode,
                message=msg,
                environment=env,
                client=cli,
                locale=loc,
            )
            provider_result = self._invoke_provider(context, req_id)

            now = time.time()
            self._main_db.execute("BEGIN")
            if vault_scope == VAULT_INTIMACY:
                self._intimacy_db.execute("BEGIN")
            try:
                if vault_scope == VAULT_INTIMACY:
                    self._intimacy_db.execute(
                        """
                        INSERT INTO intimacy_conversations(conversation_id, vault_scope, created_at, updated_at)
                        VALUES (?, 'intimacy', ?, ?)
                        ON CONFLICT(conversation_id) DO UPDATE SET updated_at = excluded.updated_at
                        """,
                        (cid, now, now),
                    )
                    self._append_intimacy_turn(
                        cid,
                        msg,
                        provider_result["reply"],
                        effective_mode,
                        req_id,
                        now,
                    )
                else:
                    if std_row is None:
                        self._main_db.execute(
                            """
                            INSERT INTO conversations(conversation_id, mode_override, vault_scope, created_at, updated_at)
                            VALUES (?, NULL, 'standard', ?, ?)
                            """,
                            (cid, now, now),
                        )
                    else:
                        self._main_db.execute(
                            "UPDATE conversations SET updated_at = ? WHERE conversation_id = ?",
                            (now, cid),
                        )
                    # Notice: one-turn hint never modifies `mode_override`!
                    self._append_standard_turn(
                        cid,
                        msg,
                        provider_result["reply"],
                        effective_mode,
                        req_id,
                        now,
                    )

                response = {
                    "ok": True,
                    "request_id": req_id,
                    "conversation_id": cid,
                    "reply": provider_result["reply"],
                    "mode": effective_mode,
                    "mode_override": existing_override,
                    "mode_source": mode_source,
                    "vault_scope": vault_scope,
                    "override_persisted": False,
                    "provider": provider_result.get("provider", "AadhiniCore"),
                    "model": provider_result.get("model", "core-deterministic-v1"),
                    "action_status": provider_result.get("action_status", "response_only"),
                    "memory_used": bool(provider_result.get("memory_used", False)),
                    "memory_saved": bool(provider_result.get("memory_saved", True)),
                }
                self._record_idempotency(req_id, "chat", payload_hash, 200, response, now)
                if vault_scope == VAULT_INTIMACY:
                    self._intimacy_db.execute("COMMIT")
                self._main_db.execute("COMMIT")
                if newly_unlocked_intimacy:
                    self._unlocked_intimacy[cid] = self._session_epoch
                return deepcopy(response)
            except Exception:
                if vault_scope == VAULT_INTIMACY:
                    self._intimacy_db.execute("ROLLBACK")
                self._main_db.execute("ROLLBACK")
                raise

    def reset_session(
        self,
        *,
        request_id: str,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        req_id = _non_empty_string(request_id, "request_id")
        reset_reason = _optional_string(reason, "reason") or "app_restart"
        payload_hash = _canonical_json_hash({"op": "session_reset", "reason": reset_reason})
        with self._lock:
            cached = self._lookup_idempotency(req_id, "session_reset", payload_hash)
            if cached is not None:
                return deepcopy(cached[1])
            now = time.time()
            next_epoch = self._session_epoch + 1
            self._main_db.execute("BEGIN")
            try:
                self._main_db.execute(
                    """
                    INSERT INTO system_settings(key, value, updated_at)
                    VALUES ('session_epoch', ?, ?)
                    ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
                    """,
                    (str(next_epoch), now),
                )
                self._main_db.execute(
                    """
                    UPDATE conversations
                    SET mode_override = NULL, updated_at = ?
                    WHERE conversation_id = ?
                    """,
                    (now, LEGACY_DEFAULT_CONVERSATION_ID),
                )
                result = {
                    "ok": True,
                    "request_id": req_id,
                    "active_mode": DEFAULT_MODE,
                    "global_default_mode": self._get_setting("global_default_mode", DEFAULT_MODE),
                    "intimacy_active": False,
                    "intimacy_resumed": False,
                    "session_epoch": next_epoch,
                    "reason": reset_reason,
                }
                self._record_idempotency(req_id, "session_reset", payload_hash, 200, result, now)
                self._main_db.execute("COMMIT")
                self._session_epoch = next_epoch
                self._unlocked_intimacy.clear()
                return deepcopy(result)
            except Exception:
                self._main_db.execute("ROLLBACK")
                raise

    def save_memory(
        self,
        *,
        conversation_id: str,
        content: str,
        category: str = "note",
        scope_type: Optional[str] = None,
        pinned: bool = False,
        expires_at: Optional[float] = None,
    ) -> Dict[str, Any]:
        cid = _non_empty_string(conversation_id, "conversation_id")
        text = _non_empty_string(content, "content")
        cat = _non_empty_string(category, "category")
        now = time.time()
        with self._lock:
            int_row = self._is_intimacy_conversation(cid)
            if int_row is not None:
                if not self._is_intimacy_unlocked(cid):
                    raise CoreModeError(
                        "permission_denied",
                        "Intimacy vault is locked until explicit user_interactive unlock.",
                        403,
                    )
                nonce, sealed, mac = self._cipher.seal(text)
                cur = self._intimacy_db.execute(
                    """
                    INSERT INTO intimacy_memory_items(
                        conversation_id, scope_type, vault_scope, category,
                        nonce, sealed_content, mac, pinned, expires_at, created_at
                    )
                    VALUES (?, ?, 'intimacy', ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        cid,
                        scope_type or "intimacy_vault",
                        cat,
                        nonce,
                        sealed,
                        mac,
                        1 if pinned else 0,
                        expires_at,
                        now,
                    ),
                )
                return {
                    "id": cur.lastrowid,
                    "conversation_id": cid,
                    "vault_scope": VAULT_INTIMACY,
                    "category": cat,
                    "pinned": bool(pinned),
                }
            cur = self._main_db.execute(
                """
                INSERT INTO memory_items(
                    conversation_id, scope_type, vault_scope, category,
                    content, pinned, expires_at, created_at
                )
                VALUES (?, ?, 'standard', ?, ?, ?, ?, ?)
                """,
                (
                    cid,
                    scope_type or "conversation",
                    cat,
                    text,
                    1 if pinned else 0,
                    expires_at,
                    now,
                ),
            )
            return {
                "id": cur.lastrowid,
                "conversation_id": cid,
                "vault_scope": VAULT_STANDARD,
                "category": cat,
                "pinned": bool(pinned),
            }

    def list_memories(
        self,
        *,
        conversation_id: Optional[str] = None,
        requesting_mode: str = "normal",
    ) -> List[Dict[str, Any]]:
        validated_mode = _validate_canonical_mode(requesting_mode, allow_none=False)
        with self._lock:
            if validated_mode == INTIMACY_MODE:
                cid = _non_empty_string(conversation_id, "conversation_id")
                if not self._is_intimacy_unlocked(cid):
                    raise CoreModeError(
                        "permission_denied",
                        "Intimacy vault is locked until explicit user_interactive unlock.",
                        403,
                    )
                rows = self._intimacy_db.execute(
                    """
                    SELECT id, conversation_id, scope_type, vault_scope, category,
                           nonce, sealed_content, mac, pinned, expires_at, created_at
                    FROM intimacy_memory_items
                    WHERE conversation_id = ?
                    ORDER BY id ASC
                    """,
                    (cid,),
                ).fetchall()
                return [
                    {
                        "id": r["id"],
                        "conversation_id": r["conversation_id"],
                        "scope_type": r["scope_type"],
                        "vault_scope": r["vault_scope"],
                        "category": r["category"],
                        "content": self._cipher.unseal(r["nonce"], r["sealed_content"], r["mac"]),
                        "pinned": bool(r["pinned"]),
                        "expires_at": r["expires_at"],
                        "created_at": r["created_at"],
                    }
                    for r in rows
                ]
            # Standard modes NEVER touch intimacy_db.
            if conversation_id is not None:
                cid = _non_empty_string(conversation_id, "conversation_id")
                if self._is_intimacy_conversation(cid) is not None:
                    raise CoreModeError(
                        "permission_denied",
                        "Standard mode cannot read Intimacy memories.",
                        403,
                    )
                rows = self._main_db.execute(
                    """
                    SELECT id, conversation_id, scope_type, vault_scope, category,
                           content, pinned, expires_at, created_at
                    FROM memory_items
                    WHERE vault_scope = 'standard'
                      AND (conversation_id = ? OR scope_type = 'global_standard')
                    ORDER BY id ASC
                    """,
                    (cid,),
                ).fetchall()
            else:
                rows = self._main_db.execute(
                    """
                    SELECT id, conversation_id, scope_type, vault_scope, category,
                           content, pinned, expires_at, created_at
                    FROM memory_items
                    WHERE vault_scope = 'standard'
                    ORDER BY id ASC
                    """
                ).fetchall()
            return [dict(r) for r in rows]

    def list_conversations_for_mode(self, requesting_mode: str = "normal") -> List[str]:
        """Enumerate conversation IDs visible to `requesting_mode`.

        Standard modes NEVER enumerate Intimacy conversation IDs.
        """
        validated = _validate_canonical_mode(requesting_mode, allow_none=False)
        with self._lock:
            if validated == INTIMACY_MODE:
                rows = self._intimacy_db.execute(
                    "SELECT conversation_id FROM intimacy_conversations ORDER BY created_at ASC"
                ).fetchall()
                return [
                    r["conversation_id"]
                    for r in rows
                    if self._is_intimacy_unlocked(r["conversation_id"])
                ]
            rows = self._main_db.execute(
                """
                SELECT conversation_id
                FROM conversations
                WHERE vault_scope = 'standard'
                ORDER BY created_at ASC
                """
            ).fetchall()
            return [r["conversation_id"] for r in rows]

    def get_conversation_history(
        self,
        conversation_id: str,
        *,
        requesting_mode: str = "normal",
    ) -> List[Dict[str, Any]]:
        cid = _non_empty_string(conversation_id, "conversation_id")
        validated = _validate_canonical_mode(requesting_mode, allow_none=False)
        with self._lock:
            int_row = self._is_intimacy_conversation(cid)
            if validated != INTIMACY_MODE:
                if int_row is not None:
                    raise CoreModeError(
                        "permission_denied",
                        "Standard mode cannot read or enumerate Intimacy history.",
                        403,
                    )
                rows = self._main_db.execute(
                    """
                    SELECT id, conversation_id, vault_scope, role, content, mode_used, request_id, created_at
                    FROM conversation_messages
                    WHERE conversation_id = ? AND vault_scope = 'standard'
                    ORDER BY id ASC
                    """,
                    (cid,),
                ).fetchall()
                return [dict(r) for r in rows]

            if int_row is None:
                return []
            if not self._is_intimacy_unlocked(cid):
                raise CoreModeError(
                    "permission_denied",
                    "Intimacy history requires explicit user_interactive unlock.",
                    403,
                )
            rows = self._intimacy_db.execute(
                """
                SELECT id, conversation_id, vault_scope, role, nonce, sealed_content, mac,
                       mode_used, request_id, created_at
                FROM intimacy_messages
                WHERE conversation_id = ?
                ORDER BY id ASC
                """,
                (cid,),
            ).fetchall()
            return [
                {
                    "id": r["id"],
                    "conversation_id": r["conversation_id"],
                    "vault_scope": r["vault_scope"],
                    "role": r["role"],
                    "content": self._cipher.unseal(r["nonce"], r["sealed_content"], r["mac"]),
                    "mode_used": r["mode_used"],
                    "request_id": r["request_id"],
                    "created_at": r["created_at"],
                }
                for r in rows
            ]

    def propose_identity_trait(
        self,
        *,
        source_conversation_id: str,
        trait_summary: str,
        request_id: str,
        category: str = "character_trait",
        proposal_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        cid = _non_empty_string(source_conversation_id, "source_conversation_id")
        summary = _non_empty_string(trait_summary, "trait_summary")
        cat = _non_empty_string(category, "category")
        req_id = _non_empty_string(request_id, "request_id")
        pid = _optional_string(proposal_id, "proposal_id") or f"prop-{uuid4()}"

        with self._lock:
            payload_hash = _canonical_json_hash(
                {
                    "op": "propose_identity_trait",
                    "source_conversation_id": cid,
                    "trait_summary": summary,
                    "category": cat,
                }
            )
            cached = self._lookup_idempotency(req_id, "propose_identity_trait", payload_hash)
            if cached is not None:
                return deepcopy(cached[1])

            if self._is_intimacy_conversation(cid) is not None:
                rows = self._intimacy_db.execute(
                    "SELECT nonce, sealed_content, mac FROM intimacy_messages WHERE conversation_id = ?",
                    (cid,),
                ).fetchall()
                summary_lower = summary.lower().strip()
                if '"' in summary or "“" in summary or "”" in summary:
                    raise CoreModeError(
                        "invalid_request",
                        "Character identity proposal must be abstracted and non-verbatim (no direct quotes).",
                        400,
                    )
                for row in rows:
                    msg_text = self._cipher.unseal(
                        row["nonce"], row["sealed_content"], row["mac"]
                    ).lower().strip()
                    if summary_lower == msg_text or (
                        len(summary_lower) >= 12 and summary_lower in msg_text
                    ):
                        raise CoreModeError(
                            "invalid_request",
                            "Character identity proposal must be abstracted and non-verbatim.",
                            400,
                        )

            now = time.time()
            self._main_db.execute("BEGIN")
            try:
                # Notice: source_conversation_id is intentionally omitted from main_db
                # so standard mode cannot inspect Intimacy conversation IDs or dates.
                self._main_db.execute(
                    """
                    INSERT INTO character_identity_proposals(
                        proposal_id, trait_summary, category, status, created_at, decided_at
                    )
                    VALUES (?, ?, ?, 'pending_approval', ?, NULL)
                    """,
                    (pid, summary, cat, now),
                )
                result = {
                    "ok": True,
                    "proposal_id": pid,
                    "trait_summary": summary,
                    "category": cat,
                    "status": "pending_approval",
                }
                self._record_idempotency(
                    req_id, "propose_identity_trait", payload_hash, 200, result, now
                )
                self._main_db.execute("COMMIT")
                return deepcopy(result)
            except Exception:
                self._main_db.execute("ROLLBACK")
                raise

    def decide_identity_trait(
        self,
        *,
        proposal_id: str,
        decision: str,
        request_id: str,
        activation_source: Optional[str],
    ) -> Dict[str, Any]:
        pid = _non_empty_string(proposal_id, "proposal_id")
        dec = _non_empty_string(decision, "decision").lower()
        req_id = _non_empty_string(request_id, "request_id")
        act_src = _optional_string(activation_source, "activation_source")
        if act_src != INTERACTIVE_ACTIVATION_SOURCE:
            raise CoreModeError(
                "permission_denied",
                "Explicit user_interactive approval is required for character identity updates.",
                403,
            )
        if dec not in {"approve", "reject"}:
            raise CoreModeError(
                "invalid_request",
                "decision must be 'approve' or 'reject'.",
                400,
            )

        payload_hash = _canonical_json_hash(
            {"op": "decide_identity_trait", "proposal_id": pid, "decision": dec}
        )
        with self._lock:
            cached = self._lookup_idempotency(req_id, "decide_identity_trait", payload_hash)
            if cached is not None:
                return deepcopy(cached[1])

            prop = self._main_db.execute(
                """
                SELECT proposal_id, trait_summary, category, status
                FROM character_identity_proposals
                WHERE proposal_id = ?
                """,
                (pid,),
            ).fetchone()
            if prop is None:
                raise CoreModeError(
                    "resource_not_found",
                    f"Trait proposal '{pid}' was not found.",
                    404,
                )

            now = time.time()
            self._main_db.execute("BEGIN")
            try:
                new_status = "approved" if dec == "approve" else "rejected"
                self._main_db.execute(
                    """
                    UPDATE character_identity_proposals
                    SET status = ?, decided_at = ?
                    WHERE proposal_id = ?
                    """,
                    (new_status, now, pid),
                )
                trait_id: Optional[str] = None
                if dec == "approve":
                    trait_id = f"trait-{uuid4()}"
                    self._main_db.execute(
                        """
                        INSERT INTO character_identity_traits(
                            trait_id, proposal_id, trait_summary, category, active, approved_at
                        )
                        VALUES (?, ?, ?, ?, 1, ?)
                        """,
                        (trait_id, pid, prop["trait_summary"], prop["category"], now),
                    )
                result = {
                    "ok": True,
                    "proposal_id": pid,
                    "status": new_status,
                    "trait_id": trait_id,
                    "trait_summary": prop["trait_summary"],
                    "intimacy_history_preserved": True,
                }
                self._record_idempotency(
                    req_id, "decide_identity_trait", payload_hash, 200, result, now
                )
                self._main_db.execute("COMMIT")
                return deepcopy(result)
            except Exception:
                self._main_db.execute("ROLLBACK")
                raise

    def remove_identity_trait(
        self,
        *,
        trait_id: str,
        request_id: str,
        activation_source: Optional[str],
    ) -> Dict[str, Any]:
        tid = _non_empty_string(trait_id, "trait_id")
        req_id = _non_empty_string(request_id, "request_id")
        act_src = _optional_string(activation_source, "activation_source")
        if act_src != INTERACTIVE_ACTIVATION_SOURCE:
            raise CoreModeError(
                "permission_denied",
                "Explicit user_interactive approval is required to remove identity traits.",
                403,
            )
        payload_hash = _canonical_json_hash({"op": "remove_identity_trait", "trait_id": tid})
        with self._lock:
            cached = self._lookup_idempotency(req_id, "remove_identity_trait", payload_hash)
            if cached is not None:
                return deepcopy(cached[1])
            row = self._main_db.execute(
                "SELECT trait_id FROM character_identity_traits WHERE trait_id = ?",
                (tid,),
            ).fetchone()
            if row is None:
                raise CoreModeError("resource_not_found", f"Trait '{tid}' was not found.", 404)
            now = time.time()
            self._main_db.execute("BEGIN")
            try:
                self._main_db.execute(
                    "UPDATE character_identity_traits SET active = 0 WHERE trait_id = ?",
                    (tid,),
                )
                result = {
                    "ok": True,
                    "trait_id": tid,
                    "removed": True,
                    "intimacy_history_preserved": True,
                }
                self._record_idempotency(
                    req_id, "remove_identity_trait", payload_hash, 200, result, now
                )
                self._main_db.execute("COMMIT")
                return deepcopy(result)
            except Exception:
                self._main_db.execute("ROLLBACK")
                raise

    def list_approved_identity_traits(self) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._main_db.execute(
                """
                SELECT trait_id, proposal_id, trait_summary, category, approved_at
                FROM character_identity_traits
                WHERE active = 1
                ORDER BY approved_at ASC
                """
            ).fetchall()
            return [dict(r) for r in rows]

    def _build_provider_context(
        self,
        *,
        conversation_id: str,
        vault_scope: str,
        effective_mode: str,
        message: str,
        environment: Optional[str],
        client: Optional[str],
        locale: Optional[str],
    ) -> Dict[str, Any]:
        traits = self.list_approved_identity_traits()
        if vault_scope == VAULT_INTIMACY:
            hist_rows = self._intimacy_db.execute(
                """
                SELECT role, nonce, sealed_content, mac, mode_used
                FROM intimacy_messages
                WHERE conversation_id = ?
                ORDER BY id ASC
                """,
                (conversation_id,),
            ).fetchall()
            history = [
                {
                    "role": r["role"],
                    "content": self._cipher.unseal(r["nonce"], r["sealed_content"], r["mac"]),
                    "mode": r["mode_used"],
                }
                for r in hist_rows
            ]
            mem_rows = self._intimacy_db.execute(
                """
                SELECT category, nonce, sealed_content, mac
                FROM intimacy_memory_items
                WHERE conversation_id = ?
                ORDER BY id ASC
                """,
                (conversation_id,),
            ).fetchall()
            memories = [
                {
                    "category": r["category"],
                    "content": self._cipher.unseal(r["nonce"], r["sealed_content"], r["mac"]),
                    "vault_scope": VAULT_INTIMACY,
                }
                for r in mem_rows
            ]
        else:
            hist_rows = self._main_db.execute(
                """
                SELECT role, content, mode_used
                FROM conversation_messages
                WHERE conversation_id = ? AND vault_scope = 'standard'
                ORDER BY id ASC
                """,
                (conversation_id,),
            ).fetchall()
            history = [
                {"role": r["role"], "content": r["content"], "mode": r["mode_used"]}
                for r in hist_rows
            ]
            mem_rows = self._main_db.execute(
                """
                SELECT category, content, vault_scope
                FROM memory_items
                WHERE vault_scope = 'standard'
                  AND (conversation_id = ? OR scope_type = 'global_standard')
                ORDER BY id ASC
                """,
                (conversation_id,),
            ).fetchall()
            memories = [dict(r) for r in mem_rows]
        return {
            "conversation_id": conversation_id,
            "vault_scope": vault_scope,
            "effective_mode": effective_mode,
            "message": message,
            "environment": environment,
            "client": client,
            "locale": locale,
            "history": history,
            "memories": memories,
            "identity_traits": [t["trait_summary"] for t in traits],
        }

    def _invoke_provider(self, context: Dict[str, Any], request_id: str) -> Dict[str, Any]:
        try:
            out = self._provider_fn(context)
        except CoreModeError:
            raise
        except TimeoutError as exc:
            raise CoreModeError(
                "upstream_timeout",
                "AI provider timed out.",
                504,
                retryable=True,
            ) from exc
        except Exception as exc:
            raise CoreModeError(
                "core_unavailable",
                "AI provider execution failed.",
                503,
                retryable=True,
            ) from exc
        if not isinstance(out, dict) or not isinstance(out.get("reply"), str) or not out["reply"].strip():
            raise CoreModeError(
                "internal_error",
                "Provider returned an invalid response.",
                502,
                retryable=True,
            )
        return out

    def _append_standard_turn(
        self,
        conversation_id: str,
        user_message: str,
        assistant_reply: str,
        mode_used: str,
        request_id: str,
        now: float,
    ) -> None:
        self._main_db.execute(
            """
            INSERT INTO conversation_messages(
                conversation_id, vault_scope, role, content, mode_used, request_id, created_at
            )
            VALUES (?, 'standard', 'user', ?, ?, ?, ?)
            """,
            (conversation_id, user_message, mode_used, request_id, now),
        )
        self._main_db.execute(
            """
            INSERT INTO conversation_messages(
                conversation_id, vault_scope, role, content, mode_used, request_id, created_at
            )
            VALUES (?, 'standard', 'assistant', ?, ?, ?, ?)
            """,
            (conversation_id, assistant_reply, mode_used, request_id, now),
        )

    def _append_intimacy_turn(
        self,
        conversation_id: str,
        user_message: str,
        assistant_reply: str,
        mode_used: str,
        request_id: str,
        now: float,
    ) -> None:
        u_nonce, u_sealed, u_mac = self._cipher.seal(user_message)
        a_nonce, a_sealed, a_mac = self._cipher.seal(assistant_reply)
        self._intimacy_db.execute(
            """
            INSERT INTO intimacy_messages(
                conversation_id, vault_scope, role, nonce, sealed_content, mac,
                mode_used, request_id, created_at
            )
            VALUES (?, 'intimacy', 'user', ?, ?, ?, ?, ?, ?)
            """,
            (conversation_id, u_nonce, u_sealed, u_mac, mode_used, request_id, now),
        )
        self._intimacy_db.execute(
            """
            INSERT INTO intimacy_messages(
                conversation_id, vault_scope, role, nonce, sealed_content, mac,
                mode_used, request_id, created_at
            )
            VALUES (?, 'intimacy', 'assistant', ?, ?, ?, ?, ?, ?)
            """,
            (conversation_id, a_nonce, a_sealed, a_mac, mode_used, request_id, now),
        )

    def dispatch(
        self,
        method: str,
        path: str,
        raw_body: bytes = b"",
    ) -> Tuple[int, bytes, Dict[str, str]]:
        request_id: Optional[str] = None
        clean_path = path.split("?", 1)[0]
        try:
            if method == "GET" and clean_path == "/health":
                default_info = self.get_default_mode()
                body = {
                    "ok": True,
                    "service": "Aadhini Core",
                    "mode_authority": True,
                    "global_default_mode": default_info["global_default_mode"],
                    "session_epoch": default_info["session_epoch"],
                }
                return 200, _json_bytes(body), {"Content-Type": "application/json; charset=utf-8"}

            if method == "GET" and clean_path == "/v1/mode/default":
                return (
                    200,
                    _json_bytes(self.get_default_mode()),
                    {"Content-Type": "application/json; charset=utf-8"},
                )

            if method == "PUT" and clean_path == "/v1/mode/default":
                payload = _parse_json_object(raw_body)
                request_id = _optional_string(payload.get("request_id"), "request_id")
                result = self.set_default_mode(
                    payload.get("mode"),
                    request_id=request_id or "",
                )
                return 200, _json_bytes(result), {"Content-Type": "application/json; charset=utf-8"}

            if (
                clean_path.startswith(_CONVERSATION_MODE_PATH_PREFIX)
                and clean_path.endswith(_CONVERSATION_MODE_PATH_SUFFIX)
            ):
                raw_cid = clean_path[
                    len(_CONVERSATION_MODE_PATH_PREFIX) : -len(_CONVERSATION_MODE_PATH_SUFFIX)
                ]
                cid = unquote(raw_cid)
                if "/" in cid or not cid.strip():
                    raise CoreModeError(
                        "invalid_request",
                        "conversation_id path parameter is invalid.",
                        400,
                    )
                if method == "GET":
                    result = self.get_conversation_mode(cid)
                    return (
                        200,
                        _json_bytes(result),
                        {"Content-Type": "application/json; charset=utf-8"},
                    )
                if method == "PUT":
                    payload = _parse_json_object(raw_body)
                    request_id = _optional_string(payload.get("request_id"), "request_id")
                    if "mode" not in payload:
                        raise CoreModeError(
                            "invalid_request",
                            "mode field is required (use null to clear override).",
                            400,
                        )
                    if payload.get("conversation_id") is not None and payload.get("conversation_id") != cid:
                        raise CoreModeError(
                            "invalid_request",
                            "Body conversation_id does not match URL conversation_id.",
                            400,
                        )
                    result = self.switch_conversation_mode(
                        cid,
                        mode=payload.get("mode"),
                        request_id=request_id or "",
                        activation_source=payload.get("activation_source"),
                        message=payload.get("message"),
                        environment=payload.get("environment"),
                        client=payload.get("client"),
                        locale=payload.get("locale"),
                    )
                    return (
                        200,
                        _json_bytes(result),
                        {"Content-Type": "application/json; charset=utf-8"},
                    )

            if method == "POST" and clean_path == "/v1/chat":
                payload = _parse_json_object(raw_body)
                request_id = _optional_string(payload.get("request_id"), "request_id")
                result = self.chat(
                    conversation_id=payload.get("conversation_id"),
                    message=payload.get("message"),
                    request_id=request_id,
                    mode_hint=payload.get("mode"),
                    activation_source=payload.get("activation_source"),
                    environment=payload.get("environment"),
                    client=payload.get("client"),
                    locale=payload.get("locale"),
                    is_legacy_endpoint=False,
                )
                return 200, _json_bytes(result), {"Content-Type": "application/json; charset=utf-8"}

            if method == "POST" and clean_path == "/chat":
                payload = _parse_json_object(raw_body)
                request_id = _optional_string(payload.get("request_id"), "request_id")
                result = self.chat(
                    conversation_id=LEGACY_DEFAULT_CONVERSATION_ID,
                    message=payload.get("message"),
                    request_id=request_id,
                    mode_hint=payload.get("mode"),
                    activation_source=payload.get("activation_source"),
                    environment=payload.get("environment"),
                    client=payload.get("client"),
                    locale=payload.get("locale"),
                    is_legacy_endpoint=True,
                )
                return 200, _json_bytes(result), {"Content-Type": "application/json; charset=utf-8"}

            if method == "POST" and clean_path == "/v1/session/reset":
                payload = _parse_json_object(raw_body)
                request_id = _optional_string(payload.get("request_id"), "request_id")
                result = self.reset_session(
                    request_id=request_id or "",
                    reason=payload.get("reason"),
                )
                return 200, _json_bytes(result), {"Content-Type": "application/json; charset=utf-8"}

            raise CoreModeError("resource_not_found", "Requested route was not found.", 404)
        except CoreModeError as exc:
            return (
                exc.http_status,
                _json_bytes(exc.to_payload(request_id)),
                {"Content-Type": "application/json; charset=utf-8"},
            )
        except Exception:
            err = CoreModeError("internal_error", "Internal Core failure.", 500, retryable=True)
            return (
                500,
                _json_bytes(err.to_payload(request_id)),
                {"Content-Type": "application/json; charset=utf-8"},
            )


def migrate_legacy_intimacy_rows_staged(
    legacy_db_path: str | Path,
    intimacy_db_path: str | Path,
    *,
    intimacy_key: bytes,
    _failure_hook: Optional[Callable[[str, str, int], None]] = None,
) -> Dict[str, int]:
    """Recoverable two-database Intimacy migration for disposable/approved copies.

    Each encrypted destination row and its receipt commit together in the vault DB.
    Only after every source row has a matching, decryptable receipt are all source
    Intimacy rows deleted in one transaction in the legacy DB. A crash before that
    final transaction leaves source rows intact; rerun verifies receipts and resumes.
    """
    cipher = _VaultCipher(intimacy_key)
    if str(Path(legacy_db_path).expanduser().resolve()) == str(Path(intimacy_db_path).expanduser().resolve()):
        raise CoreModeError(
            "invalid_request",
            "Legacy Core and Intimacy vault must use separate database files.",
            400,
        )
    main_conn = _open_sqlite(legacy_db_path)
    vault_conn = _open_sqlite(intimacy_db_path)
    main_conn.execute("PRAGMA synchronous=FULL")
    vault_conn.execute("PRAGMA synchronous=FULL")
    try:
        vault_conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS intimacy_conversations (
                conversation_id TEXT PRIMARY KEY,
                vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS intimacy_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                role TEXT NOT NULL,
                nonce BLOB NOT NULL,
                sealed_content BLOB NOT NULL,
                mac BLOB NOT NULL,
                mode_used TEXT NOT NULL,
                request_id TEXT,
                created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS intimacy_memory_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                scope_type TEXT NOT NULL DEFAULT 'intimacy_vault',
                vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                category TEXT NOT NULL DEFAULT 'intimacy_note',
                source TEXT NULL,
                nonce BLOB NOT NULL,
                sealed_content BLOB NOT NULL,
                mac BLOB NOT NULL,
                pinned INTEGER NOT NULL DEFAULT 0,
                expires_at REAL NULL,
                created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS intimacy_migration_receipts (
                source_table TEXT NOT NULL,
                source_id TEXT NOT NULL,
                source_hash TEXT NOT NULL,
                destination_table TEXT NOT NULL,
                destination_id INTEGER NOT NULL,
                created_at REAL NOT NULL,
                PRIMARY KEY(source_table, source_id)
            );
            """
        )
        tables = {
            row["name"] for row in main_conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        vault_memory_cols = {
            r["name"] for r in vault_conn.execute("PRAGMA table_info(intimacy_memory_items)").fetchall()
        }
        if "source" not in vault_memory_cols:
            vault_conn.execute("ALTER TABLE intimacy_memory_items ADD COLUMN source TEXT NULL")
        candidates: List[Tuple[str, str, Dict[str, Any]]] = []
        if "conversation_messages" in tables:
            cols = {r["name"] for r in main_conn.execute("PRAGMA table_info(conversation_messages)").fetchall()}
            mode_col = "mode" if "mode" in cols else ("mode_used" if "mode_used" in cols else None)
            if mode_col and {"id", "role", "content"}.issubset(cols):
                rows = main_conn.execute(
                    f"SELECT * FROM conversation_messages WHERE LOWER({mode_col})='intimacy' ORDER BY id"
                ).fetchall()
                for row in rows:
                    d = dict(row)
                    candidates.append(("conversation_messages", str(d["id"]), d))
        if "memory_items" in tables:
            cols = {r["name"] for r in main_conn.execute("PRAGMA table_info(memory_items)").fetchall()}
            if {"id", "category", "content"}.issubset(cols):
                rows = main_conn.execute(
                    "SELECT * FROM memory_items WHERE LOWER(category)='intimacy' ORDER BY id"
                ).fetchall()
                for row in rows:
                    candidates.append(("memory_items", str(row["id"]), dict(row)))

        def destination_matches(destination_table: str, destination_id: int, source_table: str, source_row: Dict[str, Any]) -> bool:
            if destination_table not in {"intimacy_messages", "intimacy_memory_items"}:
                return False
            dest = vault_conn.execute(
                f"SELECT * FROM {destination_table} WHERE id=?",
                (destination_id,),
            ).fetchone()
            if dest is None:
                return False
            try:
                clear = cipher.unseal(bytes(dest["nonce"]), bytes(dest["sealed_content"]), b"")
            except Exception:
                return False
            if clear != str(source_row["content"]):
                return False
            if source_table == "conversation_messages":
                return (
                    destination_table == "intimacy_messages"
                    and dest["role"] == source_row["role"]
                    and dest["mode_used"] == "intimacy"
                    and dest["request_id"] == source_row.get("request_id")
                    and float(dest["created_at"]) == float(source_row.get("created_at") or dest["created_at"])
                )
            source_expiry = source_row.get("expires_at")
            dest_expiry = dest["expires_at"]
            expiry_matches = (
                source_expiry is None and dest_expiry is None
            ) or (
                source_expiry is not None and dest_expiry is not None
                and float(source_expiry) == float(dest_expiry)
            )
            return (
                destination_table == "intimacy_memory_items"
                and dest["category"] == str(source_row.get("category") or "intimacy_note")
                and dest["source"] == source_row.get("source")
                and int(dest["pinned"]) == int(source_row.get("pinned") or 0)
                and expiry_matches
                and float(dest["created_at"]) == float(source_row.get("created_at") or dest["created_at"])
            )

        staged = 0
        reused = 0
        for source_table, source_id, row in candidates:
            source_hash = _canonical_json_hash(row)
            receipt = vault_conn.execute(
                "SELECT source_hash, destination_table, destination_id FROM intimacy_migration_receipts WHERE source_table=? AND source_id=?",
                (source_table, source_id),
            ).fetchone()
            if receipt is not None:
                if receipt["source_hash"] != source_hash:
                    raise CoreModeError(
                        "migration_source_changed",
                        "A staged Intimacy source row changed after its receipt was written; source deletion is blocked.",
                        409,
                    )
                if not destination_matches(
                    receipt["destination_table"], int(receipt["destination_id"]), source_table, row
                ):
                    raise CoreModeError(
                        "migration_parity_failed",
                        "Staged Intimacy destination content or metadata did not match its source; source deletion is blocked.",
                        409,
                    )
                reused += 1
                continue

            raw_cid = row.get("conversation_id") if isinstance(row, dict) else None
            conversation_id = raw_cid or "__legacy_intimacy_migrated__"
            if conversation_id == LEGACY_DEFAULT_CONVERSATION_ID:
                conversation_id = "__legacy_intimacy_migrated__"
            created_at = float(row.get("created_at") or time.time())
            nonce, sealed, mac = cipher.seal(str(row["content"]))
            vault_conn.execute("BEGIN IMMEDIATE")
            try:
                vault_conn.execute(
                    "INSERT OR IGNORE INTO intimacy_conversations(conversation_id, vault_scope, created_at, updated_at) VALUES (?, 'intimacy', ?, ?)",
                    (conversation_id, created_at, created_at),
                )
                if source_table == "conversation_messages":
                    cur = vault_conn.execute(
                        """INSERT INTO intimacy_messages(
                            conversation_id, vault_scope, role, nonce, sealed_content, mac,
                            mode_used, request_id, created_at
                        ) VALUES (?, 'intimacy', ?, ?, ?, ?, 'intimacy', ?, ?)""",
                        (conversation_id, row["role"], nonce, sealed, mac, row.get("request_id"), created_at),
                    )
                    destination_table = "intimacy_messages"
                else:
                    cur = vault_conn.execute(
                        """INSERT INTO intimacy_memory_items(
                            conversation_id, scope_type, vault_scope, category,
                            nonce, sealed_content, mac, pinned, expires_at, created_at, source
                        ) VALUES (?, 'intimacy_vault', 'intimacy', ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (
                            conversation_id,
                            str(row.get("category") or "intimacy_note"),
                            nonce,
                            sealed,
                            mac,
                            int(row.get("pinned") or 0),
                            row.get("expires_at"),
                            created_at,
                            row.get("source"),
                        ),
                    )
                    destination_table = "intimacy_memory_items"
                destination_id = int(cur.lastrowid)
                vault_conn.execute(
                    """INSERT INTO intimacy_migration_receipts(
                        source_table, source_id, source_hash, destination_table, destination_id, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?)""",
                    (source_table, source_id, source_hash, destination_table, destination_id, time.time()),
                )
                vault_conn.execute("COMMIT")
            except Exception:
                vault_conn.execute("ROLLBACK")
                raise
            # Verify persisted ciphertext after commit, not just the in-memory value.
            if not destination_matches(destination_table, destination_id, source_table, row):
                raise CoreModeError(
                    "migration_parity_failed",
                    "Persisted Intimacy destination content or metadata failed verification; source rows were retained.",
                    409,
                )
            staged += 1
            if _failure_hook is not None:
                _failure_hook("after_stage", source_table, int(source_id))

        # Re-read every source row and validate its receipt and decrypted destination.
        # No source row is deleted unless the complete candidate set passes this phase.
        verified = 0
        for source_table, source_id, row in candidates:
            receipt = vault_conn.execute(
                "SELECT source_hash, destination_table, destination_id FROM intimacy_migration_receipts WHERE source_table=? AND source_id=?",
                (source_table, source_id),
            ).fetchone()
            if receipt is None or receipt["source_hash"] != _canonical_json_hash(row):
                raise CoreModeError("migration_receipt_missing", "Migration receipt verification failed; source rows were retained.", 409)
            if not destination_matches(
                receipt["destination_table"], int(receipt["destination_id"]), source_table, row
            ):
                raise CoreModeError("migration_parity_failed", "Final vault content/metadata verification failed; source rows were retained.", 409)
            verified += 1

        if _failure_hook is not None:
            _failure_hook("before_source_delete", "", verified)

        if candidates:
            main_conn.execute("BEGIN IMMEDIATE")
            try:
                # Re-read the live source rows under the write lock. The earlier
                # candidate snapshot alone is not sufficient: a concurrent writer
                # could otherwise change/add a row after staging and before delete.
                expected_by_table: Dict[str, set[str]] = {}
                for source_table, source_id, original_row in candidates:
                    current = main_conn.execute(
                        f"SELECT * FROM {source_table} WHERE id=?",
                        (int(source_id),),
                    ).fetchone()
                    if current is None or _canonical_json_hash(dict(current)) != _canonical_json_hash(original_row):
                        raise CoreModeError(
                            "migration_source_changed",
                            "Legacy Intimacy source changed during final verification; no source rows were deleted.",
                            409,
                        )
                    expected_by_table.setdefault(source_table, set()).add(source_id)

                for source_table, expected_ids in expected_by_table.items():
                    cols = {r["name"] for r in main_conn.execute(f"PRAGMA table_info({source_table})").fetchall()}
                    if source_table == "conversation_messages":
                        mode_col = "mode" if "mode" in cols else ("mode_used" if "mode_used" in cols else None)
                        if mode_col is None:
                            raise CoreModeError("migration_source_changed", "Legacy message mode column disappeared.", 409)
                        current_ids = {
                            str(r["id"]) for r in main_conn.execute(
                                f"SELECT id FROM {source_table} WHERE LOWER({mode_col})='intimacy'"
                            ).fetchall()
                        }
                    else:
                        current_ids = {
                            str(r["id"]) for r in main_conn.execute(
                                "SELECT id FROM memory_items WHERE LOWER(category)='intimacy'"
                            ).fetchall()
                        }
                    if current_ids != expected_ids:
                        raise CoreModeError(
                            "migration_source_changed",
                            "Legacy Intimacy source set changed during migration; no source rows were deleted.",
                            409,
                        )

                deleted = 0
                for source_table, source_id, _row in candidates:
                    cur = main_conn.execute(f"DELETE FROM {source_table} WHERE id=?", (int(source_id),))
                    deleted += cur.rowcount
                if deleted != len(candidates):
                    raise CoreModeError(
                        "migration_source_changed",
                        "Not all staged source rows were deleted; transaction rolled back.",
                        409,
                    )
                if _failure_hook is not None:
                    _failure_hook("before_source_delete_commit", "", deleted)
                main_conn.execute("COMMIT")
            except Exception:
                main_conn.execute("ROLLBACK")
                raise
            # This hook is intentionally outside the transaction handler: it
            # models a process loss after SQLite has durably committed deletion.
            if _failure_hook is not None:
                _failure_hook("after_source_delete_commit", "", deleted)
        return {"staged": staged, "reused_receipts": reused, "verified": verified, "source_rows_deleted": len(candidates)}
    finally:
        main_conn.close()
        vault_conn.close()


def migrate_legacy_core_tables(
    legacy_db_path: str | Path,
    intimacy_db_path: str | Path,
    *,
    intimacy_key: Optional[bytes] = None,
) -> Dict[str, Any]:
    """Migrate standard legacy rows only; fail closed on Intimacy rows.

    An externally provisioned stable key is mandatory. Because the legacy and
    Intimacy databases do not share an atomic transaction, this helper refuses
    any Intimacy-tagged source rows until a staged migration proves parity,
    replay safety, crash recovery and rollback on disposable copies.
    """
    if intimacy_key is None:
        raise CoreModeError(
            "key_unavailable",
            "Migration requires an externally provisioned stable 32-byte Intimacy key; no fallback key is generated.",
            503,
        )
    cipher = _VaultCipher(intimacy_key)
    main_conn = _open_sqlite(legacy_db_path)
    int_conn = _open_sqlite(intimacy_db_path)
    now = time.time()
    try:
        tables = {
            r["name"]
            for r in main_conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        # Cross-database copy-and-delete is not atomic. Refuse any legacy Intimacy
        # rows until a separately reviewed staged migration can prove parity/recovery.
        intimacy_rows = 0
        if "conversation_messages" in tables:
            cols = {r["name"] for r in main_conn.execute("PRAGMA table_info(conversation_messages)").fetchall()}
            if "mode" in cols:
                intimacy_rows += int(main_conn.execute(
                    "SELECT COUNT(*) FROM conversation_messages WHERE LOWER(mode)='intimacy'"
                ).fetchone()[0])
            elif "mode_used" in cols:
                intimacy_rows += int(main_conn.execute(
                    "SELECT COUNT(*) FROM conversation_messages WHERE LOWER(mode_used)='intimacy'"
                ).fetchone()[0])
        if "memory_items" in tables:
            cols = {r["name"] for r in main_conn.execute("PRAGMA table_info(memory_items)").fetchall()}
            if "category" in cols:
                intimacy_rows += int(main_conn.execute(
                    "SELECT COUNT(*) FROM memory_items WHERE LOWER(category)='intimacy'"
                ).fetchone()[0])
        intimacy_migration = {"staged": 0, "reused_receipts": 0, "verified": 0, "source_rows_deleted": 0}
        if intimacy_rows:
            intimacy_migration = migrate_legacy_intimacy_rows_staged(
                legacy_db_path,
                intimacy_db_path,
                intimacy_key=intimacy_key,
            )
            remaining_messages = 0
            remaining_memories = 0
            if "conversation_messages" in tables:
                cols = {r["name"] for r in main_conn.execute("PRAGMA table_info(conversation_messages)").fetchall()}
                mode_col = "mode" if "mode" in cols else ("mode_used" if "mode_used" in cols else None)
                if mode_col:
                    remaining_messages = int(main_conn.execute(
                        f"SELECT COUNT(*) FROM conversation_messages WHERE LOWER({mode_col})='intimacy'"
                    ).fetchone()[0])
            if "memory_items" in tables:
                cols = {r["name"] for r in main_conn.execute("PRAGMA table_info(memory_items)").fetchall()}
                if "category" in cols:
                    remaining_memories = int(main_conn.execute(
                        "SELECT COUNT(*) FROM memory_items WHERE LOWER(category)='intimacy'"
                    ).fetchone()[0])
            if remaining_messages or remaining_memories:
                raise CoreModeError("migration_incomplete", "Legacy Intimacy source rows remain; standard migration is blocked.", 409)
        int_conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS intimacy_conversations (
                conversation_id TEXT PRIMARY KEY,
                vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS intimacy_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                role TEXT NOT NULL,
                nonce BLOB NOT NULL,
                sealed_content BLOB NOT NULL,
                mac BLOB NOT NULL,
                mode_used TEXT NOT NULL,
                request_id TEXT,
                created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS intimacy_memory_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                scope_type TEXT NOT NULL DEFAULT 'intimacy_vault',
                vault_scope TEXT NOT NULL DEFAULT 'intimacy' CHECK(vault_scope = 'intimacy'),
                category TEXT NOT NULL DEFAULT 'intimacy_note',
                source TEXT NULL,
                nonce BLOB NOT NULL,
                sealed_content BLOB NOT NULL,
                mac BLOB NOT NULL,
                pinned INTEGER NOT NULL DEFAULT 0,
                expires_at REAL NULL,
                created_at REAL NOT NULL
            );
            """
        )

        previous_mode: Optional[str] = None
        if "session_state" in tables:
            row = main_conn.execute("SELECT current_mode FROM session_state LIMIT 1").fetchone()
            if row is not None:
                previous_mode = row["current_mode"]
        if previous_mode in STANDARD_MODES:
            normalized_default = previous_mode
        else:
            normalized_default = DEFAULT_MODE

        main_conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS system_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS conversations (
                conversation_id TEXT PRIMARY KEY,
                mode_override TEXT NULL,
                vault_scope TEXT NOT NULL DEFAULT 'standard' CHECK(vault_scope = 'standard'),
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            );
            """
        )
        main_conn.execute(
            """
            INSERT INTO system_settings(key, value, updated_at)
            VALUES ('global_default_mode', ?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
            """,
            (normalized_default, now),
        )
        main_conn.execute(
            """
            INSERT OR IGNORE INTO conversations(conversation_id, mode_override, vault_scope, created_at, updated_at)
            VALUES (?, NULL, 'standard', ?, ?)
            """,
            (LEGACY_DEFAULT_CONVERSATION_ID, now, now),
        )

        migrated_messages = 0
        quarantined_intimacy_messages = 0
        if "conversation_messages" in tables:
            cols = {
                r["name"]
                for r in main_conn.execute("PRAGMA table_info(conversation_messages)").fetchall()
            }
            if "conversation_id" not in cols:
                main_conn.execute(
                    f"ALTER TABLE conversation_messages ADD COLUMN conversation_id TEXT NOT NULL DEFAULT '{LEGACY_DEFAULT_CONVERSATION_ID}'"
                )
            if "vault_scope" not in cols:
                main_conn.execute(
                    "ALTER TABLE conversation_messages ADD COLUMN vault_scope TEXT NOT NULL DEFAULT 'standard'"
                )
            if "mode_used" not in cols:
                default_col = "mode" if "mode" in cols else None
                main_conn.execute(
                    "ALTER TABLE conversation_messages ADD COLUMN mode_used TEXT NOT NULL DEFAULT 'normal'"
                )
                if default_col is not None:
                    main_conn.execute(
                        "UPDATE conversation_messages SET mode_used = CASE WHEN mode = 'companion' THEN 'normal' ELSE mode END"
                    )
            if "request_id" not in cols:
                main_conn.execute(
                    "ALTER TABLE conversation_messages ADD COLUMN request_id TEXT NULL"
                )
            if "mode" in cols:
                int_msgs = main_conn.execute(
                    "SELECT id, conversation_id, role, content, created_at FROM conversation_messages WHERE LOWER(mode) = 'intimacy'"
                ).fetchall()
                for m in int_msgs:
                    target_cid = (
                        m["conversation_id"]
                        if m["conversation_id"] != LEGACY_DEFAULT_CONVERSATION_ID
                        else "__legacy_intimacy_migrated__"
                    )
                    int_conn.execute(
                        """
                        INSERT OR IGNORE INTO intimacy_conversations(conversation_id, vault_scope, created_at, updated_at)
                        VALUES (?, 'intimacy', ?, ?)
                        """,
                        (target_cid, now, now),
                    )
                    nonce, sealed, mac = cipher.seal(m["content"])
                    int_conn.execute(
                        """
                        INSERT INTO intimacy_messages(
                            conversation_id, vault_scope, role, nonce, sealed_content, mac,
                            mode_used, request_id, created_at
                        )
                        VALUES (?, 'intimacy', ?, ?, ?, ?, 'intimacy', NULL, ?)
                        """,
                        (target_cid, m["role"], nonce, sealed, mac, m["created_at"] or now),
                    )
                    main_conn.execute("DELETE FROM conversation_messages WHERE id = ?", (m["id"],))
                    quarantined_intimacy_messages += 1
                # Rebuild table to remove legacy `mode TEXT NOT NULL` constraint and legacy aliases.
                main_conn.execute("BEGIN")
                try:
                    main_conn.execute(
                        """
                        CREATE TABLE conversation_messages_v2 (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            conversation_id TEXT NOT NULL,
                            vault_scope TEXT NOT NULL DEFAULT 'standard' CHECK(vault_scope = 'standard'),
                            role TEXT NOT NULL,
                            content TEXT NOT NULL,
                            mode_used TEXT NOT NULL,
                            request_id TEXT,
                            created_at REAL NOT NULL
                        )
                        """
                    )
                    main_conn.execute(
                        """
                        INSERT INTO conversation_messages_v2(
                            id, conversation_id, vault_scope, role, content, mode_used, request_id, created_at
                        )
                        SELECT id, conversation_id, vault_scope, role, content,
                               CASE WHEN mode_used = 'companion' THEN 'normal' ELSE mode_used END,
                               request_id, COALESCE(created_at, ?)
                        FROM conversation_messages
                        """,
                        (now,),
                    )
                    main_conn.execute("DROP TABLE conversation_messages")
                    main_conn.execute(
                        "ALTER TABLE conversation_messages_v2 RENAME TO conversation_messages"
                    )
                    main_conn.execute("COMMIT")
                except Exception:
                    main_conn.execute("ROLLBACK")
                    raise
            migrated_messages = int(
                main_conn.execute(
                    "SELECT COUNT(*) FROM conversation_messages WHERE vault_scope = 'standard'"
                ).fetchone()[0]
            )

        migrated_memories = 0
        quarantined_intimacy_memories = 0
        if "memory_items" in tables:
            mcols = {
                r["name"]
                for r in main_conn.execute("PRAGMA table_info(memory_items)").fetchall()
            }
            if "conversation_id" not in mcols:
                main_conn.execute(
                    f"ALTER TABLE memory_items ADD COLUMN conversation_id TEXT NOT NULL DEFAULT '{LEGACY_DEFAULT_CONVERSATION_ID}'"
                )
            if "scope_type" not in mcols:
                main_conn.execute(
                    "ALTER TABLE memory_items ADD COLUMN scope_type TEXT NOT NULL DEFAULT 'global_standard'"
                )
            if "vault_scope" not in mcols:
                main_conn.execute(
                    "ALTER TABLE memory_items ADD COLUMN vault_scope TEXT NOT NULL DEFAULT 'standard'"
                )
            if "pinned" not in mcols:
                main_conn.execute(
                    "ALTER TABLE memory_items ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0"
                )
            if "category" not in mcols:
                main_conn.execute(
                    "ALTER TABLE memory_items ADD COLUMN category TEXT NOT NULL DEFAULT 'note'"
                )
            if "expires_at" not in mcols:
                main_conn.execute(
                    "ALTER TABLE memory_items ADD COLUMN expires_at REAL NULL"
                )
            int_mems = main_conn.execute(
                "SELECT id, conversation_id, category, content, expires_at, created_at FROM memory_items WHERE LOWER(category) = 'intimacy'"
            ).fetchall()
            for mem in int_mems:
                target_cid = (
                    mem["conversation_id"]
                    if mem["conversation_id"] != LEGACY_DEFAULT_CONVERSATION_ID
                    else "__legacy_intimacy_migrated__"
                )
                int_conn.execute(
                    """
                    INSERT OR IGNORE INTO intimacy_conversations(conversation_id, vault_scope, created_at, updated_at)
                    VALUES (?, 'intimacy', ?, ?)
                    """,
                    (target_cid, now, now),
                )
                nonce, sealed, mac = cipher.seal(mem["content"])
                int_conn.execute(
                    """
                    INSERT INTO intimacy_memory_items(
                        conversation_id, scope_type, vault_scope, category,
                        nonce, sealed_content, mac, pinned, expires_at, created_at
                    )
                    VALUES (?, 'intimacy_vault', 'intimacy', ?, ?, ?, ?, 0, ?, ?)
                    """,
                    (target_cid, mem["category"], nonce, sealed, mac, mem["expires_at"], mem["created_at"] or now),
                )
                main_conn.execute("DELETE FROM memory_items WHERE id = ?", (mem["id"],))
                quarantined_intimacy_memories += 1
            if "source" in mcols:
                main_conn.execute("BEGIN")
                try:
                    main_conn.execute(
                        """
                        CREATE TABLE memory_items_v2 (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            conversation_id TEXT NOT NULL,
                            scope_type TEXT NOT NULL DEFAULT 'conversation',
                            vault_scope TEXT NOT NULL DEFAULT 'standard' CHECK(vault_scope = 'standard'),
                            category TEXT NOT NULL DEFAULT 'note',
                            content TEXT NOT NULL,
                            source TEXT NULL,
                            pinned INTEGER NOT NULL DEFAULT 0,
                            expires_at REAL NULL,
                            created_at REAL NOT NULL
                        )
                        """
                    )
                    main_conn.execute(
                        """
                        INSERT INTO memory_items_v2(
                            id, conversation_id, scope_type, vault_scope, category,
                            content, source, pinned, expires_at, created_at
                        )
                        SELECT id, conversation_id, scope_type, vault_scope, category,
                               content, source, pinned, expires_at, COALESCE(created_at, ?)
                        FROM memory_items
                        """,
                        (now,),
                    )
                    main_conn.execute("DROP TABLE memory_items")
                    main_conn.execute("ALTER TABLE memory_items_v2 RENAME TO memory_items")
                    main_conn.execute("COMMIT")
                except Exception:
                    main_conn.execute("ROLLBACK")
                    raise
            migrated_memories = int(
                main_conn.execute(
                    "SELECT COUNT(*) FROM memory_items WHERE vault_scope = 'standard'"
                ).fetchone()[0]
            )

        return {
            "ok": True,
            "previous_global_mode": previous_mode,
            "normalized_global_default": normalized_default,
            "migrated_messages": migrated_messages,
            "migrated_memories": migrated_memories,
            "quarantined_intimacy_messages": quarantined_intimacy_messages,
            "quarantined_intimacy_memories": quarantined_intimacy_memories,
            "intimacy_migration": intimacy_migration,
            "tables_migrated": sorted(tables),
        }
    finally:
        main_conn.close()
        int_conn.close()


def _parse_json_object(raw_body: bytes) -> Dict[str, Any]:
    if not raw_body:
        return {}
    try:
        decoded = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CoreModeError("invalid_request", "Request body must be valid JSON.", 400) from exc
    if not isinstance(decoded, dict):
        raise CoreModeError("invalid_request", "Request must be a JSON object.", 400)
    return decoded


def _json_bytes(obj: Dict[str, Any]) -> bytes:
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")


def make_core_handler(store: CoreModeStore) -> type[BaseHTTPRequestHandler]:
    """Build an isolated HTTP handler class bound to `store` (used in loopback tests)."""

    class CoreModeHTTPHandler(BaseHTTPRequestHandler):
        def _handle(self, method: str) -> None:
            length = int(self.headers.get("Content-Length", "0") or 0)
            body = self.rfile.read(length) if length > 0 else b""
            status, raw, headers = store.dispatch(method, self.path, body)
            self.send_response(status)
            for k, v in headers.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            self._handle("GET")

        def do_POST(self) -> None:
            self._handle("POST")

        def do_PUT(self) -> None:
            self._handle("PUT")

        def log_message(self, *_: Any) -> None:
            return

    return CoreModeHTTPHandler
