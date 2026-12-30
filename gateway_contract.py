"""Pure contract helpers for Aadhini Gateway; stateless validation only (Core owns mode authority)."""
from copy import deepcopy
from uuid import uuid4

CANONICAL_MODES = ("normal", "work", "task", "emotional", "guardian", "intimacy")
STANDARD_MODES = ("normal", "work", "task", "emotional", "guardian")
SUPPORTED_MODES = set(CANONICAL_MODES)
LEGACY_MODE_ALIASES = {"companion"}
LEGACY_CONTEXT_TOKENS = {"bike", "tv_kids", "tv_entertainment", "tv_work", "avita_work"}
NON_INTERACTIVE_ACTIVATION_SOURCES = {
    "scheduler",
    "background",
    "notification",
    "boot",
    "automation",
    "classifier",
    "llm_intent",
}
INTIMACY_INTERACTIVE_SOURCE = "user_interactive"
MAX_MESSAGE_CHARS = 12000
MAX_BODY_BYTES = 65536
VALID_STATUSES = {"response_only", "awaiting_approval", "executing", "succeeded", "failed"}

CANONICAL_ERROR_CODES = {
    "invalid_request",
    "authentication_failed",
    "permission_denied",
    "resource_not_found",
    "idempotency_conflict",
    "rate_limited",
    "core_unavailable",
    "upstream_timeout",
    "internal_error",
    "request_too_large",
    "message_too_long",
    "upstream_error",
    "upstream_unavailable",
}
RETRYABLE_ERROR_CODES = {
    "core_unavailable",
    "upstream_unavailable",
    "upstream_timeout",
    "rate_limited",
    "internal_error",
}


class ContractError(ValueError):
    def __init__(self, code, message, http_status):
        super().__init__(message)
        self.code, self.message, self.http_status = code, message, http_status


def _optional_string(payload, key):
    value = payload.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ContractError("invalid_request", f"{key} must be a string.", 400)
    return value.strip() or None


def _require_body_and_object(payload, raw_body=None):
    if raw_body is not None and len(raw_body) > MAX_BODY_BYTES:
        raise ContractError("request_too_large", "Request body exceeds the allowed size.", 413)
    if not isinstance(payload, dict):
        raise ContractError("invalid_request", "Request must be a JSON object.", 400)


def _validate_canonical_mode(mode, *, allow_none=False, allow_intimacy=True, activation_source=None):
    if mode is None:
        if allow_none:
            return None
        raise ContractError("invalid_request", "mode must be a non-empty string.", 400)
    if not isinstance(mode, str) or not mode.strip():
        raise ContractError("invalid_request", "mode must be a non-empty string.", 400)
    normalized = mode.strip()
    if normalized in LEGACY_MODE_ALIASES:
        raise ContractError(
            "invalid_request",
            "Legacy alias 'companion' is not supported on canonical routes; use 'normal'.",
            400,
        )
    if normalized in LEGACY_CONTEXT_TOKENS:
        raise ContractError(
            "invalid_request",
            f"Legacy context token '{normalized}' cannot be used as a mode; supply it in environment metadata.",
            400,
        )
    if normalized not in SUPPORTED_MODES:
        raise ContractError("invalid_request", "The requested mode is not supported.", 400)
    if normalized == "intimacy":
        if not allow_intimacy:
            raise ContractError("invalid_request", "intimacy cannot be set as the global default mode.", 400)
        if activation_source in NON_INTERACTIVE_ACTIVATION_SOURCES:
            raise ContractError(
                "permission_denied",
                f"Intimacy cannot be activated from '{activation_source}'.",
                403,
            )
        if activation_source != INTIMACY_INTERACTIVE_SOURCE:
            raise ContractError(
                "permission_denied",
                "Intimacy requires explicit user_interactive activation.",
                403,
            )
    return normalized


def validate_request(payload, raw_body=None):
    _require_body_and_object(payload, raw_body=raw_body)
    conversation_id = _optional_string(payload, "conversation_id")
    if not conversation_id:
        raise ContractError("invalid_request", "conversation_id is required.", 400)
    message = payload.get("message")
    if not isinstance(message, str) or not message.strip():
        raise ContractError("invalid_request", "A non-empty message is required.", 400)
    if len(message) > MAX_MESSAGE_CHARS:
        raise ContractError("message_too_long", "Message exceeds the allowed length.", 413)

    activation_source = _optional_string(payload, "activation_source")
    if "mode" in payload and payload.get("mode") is not None:
        validated_mode = _validate_canonical_mode(
            payload.get("mode"),
            allow_none=False,
            allow_intimacy=True,
            activation_source=activation_source,
        )
    elif "mode" in payload and payload.get("mode") is None:
        validated_mode = None
    else:
        validated_mode = None

    out = {
        "request_id": _optional_string(payload, "request_id") or str(uuid4()),
        "conversation_id": conversation_id,
        "message": message.strip(),
    }
    if validated_mode is not None:
        out["mode"] = validated_mode
    for key in ("client", "locale", "environment", "activation_source", "app_session_id"):
        value = _optional_string(payload, key)
        if value is not None:
            out[key] = value
    return out


def validate_default_mode_request(payload, raw_body=None):
    _require_body_and_object(payload, raw_body=raw_body)
    request_id = _optional_string(payload, "request_id")
    if not request_id:
        raise ContractError("invalid_request", "request_id is required.", 400)
    mode = _validate_canonical_mode(payload.get("mode"), allow_none=False, allow_intimacy=False)
    return {"request_id": request_id, "mode": mode}


def validate_conversation_mode_request(conversation_id, payload, raw_body=None):
    _require_body_and_object(payload, raw_body=raw_body)
    if not isinstance(conversation_id, str) or not conversation_id.strip():
        raise ContractError("invalid_request", "conversation_id is required.", 400)
    cid = conversation_id.strip()
    body_cid = _optional_string(payload, "conversation_id")
    if body_cid is not None and body_cid != cid:
        raise ContractError("invalid_request", "Body conversation_id does not match URL.", 400)
    request_id = _optional_string(payload, "request_id")
    if not request_id:
        raise ContractError("invalid_request", "request_id is required.", 400)
    if "mode" not in payload:
        raise ContractError("invalid_request", "mode field is required (use null to clear override).", 400)

    activation_source = _optional_string(payload, "activation_source")
    mode = _validate_canonical_mode(
        payload.get("mode"),
        allow_none=True,
        allow_intimacy=True,
        activation_source=activation_source,
    )

    out = {"request_id": request_id, "conversation_id": cid, "mode": mode}
    if "message" in payload and payload.get("message") is not None:
        message = payload.get("message")
        if not isinstance(message, str) or not message.strip():
            raise ContractError("invalid_request", "message must be a non-empty string.", 400)
        if len(message) > MAX_MESSAGE_CHARS:
            raise ContractError("message_too_long", "Message exceeds the allowed length.", 413)
        out["message"] = message.strip()
    for key in ("client", "locale", "environment", "activation_source", "app_session_id"):
        value = _optional_string(payload, key)
        if value is not None:
            out[key] = value
    return out


def validate_session_reset_request(payload, raw_body=None):
    _require_body_and_object(payload, raw_body=raw_body)
    request_id = _optional_string(payload, "request_id")
    if not request_id:
        raise ContractError("invalid_request", "request_id is required.", 400)
    out = {"request_id": request_id}
    reason = _optional_string(payload, "reason")
    if reason is not None:
        out["reason"] = reason
    return out


def translate_legacy_mode_payload(payload, raw_body=None):
    """Translate legacy POST /chat aliases at Gateway boundary only."""
    _require_body_and_object(payload, raw_body=raw_body)
    out = deepcopy(payload)
    if "mode" in out and out["mode"] is not None:
        mode = out["mode"]
        if not isinstance(mode, str) or not mode.strip():
            raise ContractError("invalid_request", "mode must be a non-empty string.", 400)
        normalized = mode.strip()
        if normalized == "companion":
            out["mode"] = "normal"
        elif normalized == "intimacy":
            raise ContractError("permission_denied", "Legacy /chat cannot access Intimacy mode.", 403)
        elif normalized in LEGACY_CONTEXT_TOKENS:
            raise ContractError(
                "invalid_request",
                f"Legacy context token '{normalized}' cannot be used as a mode.",
                400,
            )
        elif normalized not in STANDARD_MODES:
            raise ContractError("invalid_request", "The requested mode is not supported.", 400)
        else:
            out["mode"] = normalized
    return out


def serialize_core_response(request, upstream):
    if not isinstance(upstream, dict) or not isinstance(upstream.get("reply"), str):
        raise ContractError("upstream_error", "The Core returned an invalid response.", 502)
    status = upstream.get("action_status", "response_only")
    if status not in VALID_STATUSES:
        status = "failed"
    if status == "succeeded" and upstream.get("executor_confirmed") is not True:
        status = "response_only"
    out = {
        "ok": True,
        "request_id": request["request_id"],
        "conversation_id": request["conversation_id"],
        "status": status,
        "reply": upstream["reply"],
    }
    for key in ("mode", "mode_override", "global_default_mode", "mode_source", "vault_scope"):
        value = upstream.get(key)
        if key == "mode_override" and key in upstream:
            out[key] = value
        elif isinstance(value, str) and value.strip():
            out[key] = value
    for key in ("override_persisted", "intimacy_active"):
        if isinstance(upstream.get(key), bool):
            out[key] = upstream[key]
    if isinstance(upstream.get("session_epoch"), int):
        out["session_epoch"] = upstream["session_epoch"]
    for key in ("provider", "model"):
        value = upstream.get(key)
        if isinstance(value, str) and value.strip():
            out[key] = value
    memory = {}
    if isinstance(upstream.get("memory_used"), bool):
        memory["used"] = upstream["memory_used"]
    if isinstance(upstream.get("memory_saved"), bool):
        memory["saved"] = upstream["memory_saved"]
    if isinstance(upstream.get("memory_id"), (str, int)):
        memory["source_id"] = str(upstream["memory_id"])
    if memory:
        out["memory"] = memory
    if isinstance(upstream.get("action"), dict):
        out["action"] = deepcopy(upstream["action"])
    return out


def legacy_passthrough(upstream_response):
    return upstream_response


def bridge_action_status(response):
    state = response.get("execution") or response.get("status")
    if state == "planning_only":
        return "response_only"
    if state in {"approval_ready", "awaiting_approval", "pending"}:
        return "awaiting_approval"
    if state in {"succeeded", "completed"} and response.get("executor_confirmed") is True:
        return "succeeded"
    if state in {"failed", "rejected"}:
        return "failed"
    if state == "executing":
        return "executing"
    return "response_only"


def safe_error(code, http_status, request_id):
    safe = {
        400: ("invalid_request", "The request is invalid."),
        401: ("authentication_failed", "Authentication is required."),
        403: ("permission_denied", "The requested action is not permitted."),
        404: ("resource_not_found", "The requested resource was not found."),
        409: ("idempotency_conflict", "The request conflicts with a prior request_id payload."),
        413: ("request_too_large", "The request exceeds the allowed size."),
        422: ("invalid_request", "The request is invalid."),
        429: ("rate_limited", "Rate limit exceeded."),
        502: ("upstream_error", "The Core returned an invalid response."),
        503: ("core_unavailable", "The Core is temporarily unavailable."),
        504: ("upstream_timeout", "The Core request timed out."),
        500: ("internal_error", "The request could not be completed."),
    }
    safe_code, default_message = safe.get(http_status, safe[500])
    resolved_code = code if code in CANONICAL_ERROR_CODES else safe_code
    message_by_code = {
        "invalid_request": "The request is invalid.",
        "authentication_failed": "Authentication is required.",
        "permission_denied": "The requested action is not permitted.",
        "resource_not_found": "The requested resource was not found.",
        "idempotency_conflict": "The request conflicts with a prior request_id payload.",
        "rate_limited": "Rate limit exceeded.",
        "core_unavailable": "The Core is temporarily unavailable.",
        "upstream_unavailable": "The Core is temporarily unavailable.",
        "upstream_timeout": "The Core request timed out.",
        "upstream_error": "The Core returned an invalid response.",
        "request_too_large": "The request exceeds the allowed size.",
        "message_too_long": "Message exceeds the allowed length.",
        "internal_error": "The request could not be completed.",
    }
    message = message_by_code.get(resolved_code, default_message)
    return {
        "ok": False,
        "request_id": request_id,
        "status": "failed",
        "error": {
            "code": resolved_code,
            "message": message,
            "retryable": resolved_code in RETRYABLE_ERROR_CODES,
        },
    }
