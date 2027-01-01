"""Pure contract helpers for Aadhini Gateway G1; not a running server."""
from copy import deepcopy
from uuid import uuid4

SUPPORTED_MODES = {"companion","task","work","emotional","guardian","bike","tv_kids","tv_entertainment","tv_work","avita_work"}
MAX_MESSAGE_CHARS = 12000
MAX_BODY_BYTES = 65536
VALID_STATUSES = {"response_only","awaiting_approval","executing","succeeded","failed"}

class ContractError(ValueError):
    def __init__(self, code, message, http_status):
        super().__init__(message)
        self.code, self.message, self.http_status = code, message, http_status

def _optional_string(payload, key):
    value = payload.get(key)
    if value is None: return None
    if not isinstance(value, str): raise ContractError("invalid_field", f"{key} must be a string.", 400)
    return value.strip() or None

def extract_request_id(raw_body):
    """Return only a safely extractable, valid supplied ID; never parse arbitrary malformed text."""
    try:
        payload = __import__("json").loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, AttributeError):
        return None
    if not isinstance(payload, dict):
        return None
    value = payload.get("request_id")
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 128:
        return None
    return value

def validate_request(payload, raw_body=None, diagnostic_request_id=None):
    if raw_body is not None and len(raw_body) > MAX_BODY_BYTES:
        raise ContractError("request_too_large", "Request body exceeds the allowed size.", 400)
    if not isinstance(payload, dict):
        raise ContractError("invalid_json_shape", "Request must be a JSON object.", 400)
    message = payload.get("message")
    if not isinstance(message, str) or not message.strip():
        raise ContractError("message_required", "A non-empty message is required.", 400)
    if len(message) > MAX_MESSAGE_CHARS:
        raise ContractError("message_too_long", "Message exceeds the allowed length.", 400)
    mode = payload.get("mode")
    if mode is not None and (not isinstance(mode, str) or mode not in SUPPORTED_MODES):
        raise ContractError("unsupported_mode", "The requested mode is not supported.", 400)
    supplied_id = _optional_string(payload, "request_id")
    out = {"request_id": supplied_id or diagnostic_request_id or str(uuid4()),
           "conversation_id": _optional_string(payload,"conversation_id") or str(uuid4()),
           "message": message.strip()}
    for key in ("mode","client","locale"):
        value = _optional_string(payload,key)
        if value is not None: out[key] = value
    return out

def serialize_core_response(request, upstream):
    if not isinstance(upstream,dict) or not isinstance(upstream.get("reply"),str):
        raise ContractError("upstream_invalid_response", "The Core returned an invalid response.", 500)
    status = upstream.get("action_status","response_only")
    if status not in VALID_STATUSES: status = "failed"
    if status == "succeeded" and upstream.get("executor_confirmed") is not True:
        status = "response_only"
    out = {"request_id":request["request_id"],"conversation_id":request["conversation_id"],
           "status":status,"reply":upstream["reply"]}
    if isinstance(upstream.get("mode"),str): out["mode"] = upstream["mode"]
    for key in ("provider","model"):
        value = upstream.get(key)
        if isinstance(value,str) and value.strip(): out[key] = value
    memory = {}
    if isinstance(upstream.get("memory_used"),bool): memory["used"] = upstream["memory_used"]
    if isinstance(upstream.get("memory_saved"),bool): memory["saved"] = upstream["memory_saved"]
    if isinstance(upstream.get("memory_id"),(str,int)): memory["source_id"] = str(upstream["memory_id"])
    if memory: out["memory"] = memory
    if isinstance(upstream.get("action"),dict): out["action"] = deepcopy(upstream["action"])
    return out

def legacy_passthrough(upstream_response):
    return upstream_response

def bridge_action_status(response):
    state = response.get("execution") or response.get("status")
    if state == "planning_only": return "response_only"
    if state in {"approval_ready","awaiting_approval","pending"}: return "awaiting_approval"
    if state in {"succeeded","completed"} and response.get("executor_confirmed") is True: return "succeeded"
    if state in {"failed","rejected"}: return "failed"
    if state == "executing": return "executing"
    return "response_only"

def safe_error(code, http_status, request_id, retryable=None):
    """Build the stable WRK-05E error envelope without reflecting untrusted details."""
    mapping = {
        400: ("invalid_request", "The request is invalid.", False),
        401: ("authentication_failed", "Authentication failed.", False),
        403: ("permission_denied", "Permission denied.", False),
        404: ("resource_not_found", "The requested resource was not found.", False),
        409: ("idempotency_conflict", "The request ID conflicts with a previous request.", False),
        429: ("rate_limited", "Too many requests. Try again later.", False),
        500: ("internal_error", "The request could not be completed.", False),
        503: ("core_unavailable", "Aadhini Core is temporarily unavailable.", False),
        504: ("upstream_timeout", "The request deadline was exceeded.", False),
    }
    safe_code, message, default_retryable = mapping.get(http_status, mapping[500])
    return {
        "ok": False,
        "request_id": request_id or str(uuid4()),
        "error": {
            "code": safe_code,
            "message": message,
            "retryable": default_retryable if retryable is None else bool(retryable),
        },
    }
