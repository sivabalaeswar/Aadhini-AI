"""Aadhini Gateway — compatibility-first localhost HTTP adapter.

This process owns no memory/database and never executes capability actions.
It forwards chat to Aadhini Core v3 and keeps Bridge endpoints separate.
"""
import json
import os
import socket
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from urllib.parse import quote, unquote
from gateway_contract import (
    CANONICAL_ERROR_CODES,
    ContractError,
    MAX_BODY_BYTES,
    safe_error,
    serialize_core_response,
    translate_legacy_mode_payload,
    validate_conversation_mode_request,
    validate_default_mode_request,
    validate_request,
    validate_session_reset_request,
)

CORE_URL = os.environ.get("AADHINI_CORE_URL", "http://127.0.0.1:8766").rstrip("/")
BRIDGE_URL = os.environ.get("AADHINI_BRIDGE_URL", "http://127.0.0.1:8765").rstrip("/")
HOST = "127.0.0.1"
PORT = int(os.environ.get("AADHINI_GATEWAY_PORT", "8768"))
_TIMEOUT = float(os.environ.get("AADHINI_UPSTREAM_TIMEOUT", "25"))


class UpstreamFailure(Exception):
    def __init__(self, status):
        self.status = status


def _json_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _transport(method, url, body=None, timeout=None):
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    budget = _TIMEOUT if timeout is None else max(0.001, float(timeout))
    try:
        with urllib.request.urlopen(request, timeout=budget) as response:
            return response.status, response.read(MAX_BODY_BYTES + 1), dict(response.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(MAX_BODY_BYTES + 1), dict(exc.headers or {})
    except urllib.error.URLError as exc:
        reason = exc.reason
        if isinstance(reason, (TimeoutError, socket.timeout)):
            raise UpstreamFailure(504)
        if isinstance(reason, ConnectionRefusedError):
            raise UpstreamFailure(503)
        # Other URL/socket errors may occur after bytes were sent; treat the
        # outcome as unknown rather than claiming the Core did not accept it.
        raise UpstreamFailure(504)
    except (TimeoutError, socket.timeout):
        raise UpstreamFailure(504)
    except ConnectionRefusedError:
        raise UpstreamFailure(503)
    except OSError:
        raise UpstreamFailure(504)


def _decode_json(raw):
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ContractError("upstream_invalid_response", "The upstream returned invalid JSON.", 502)


class Gateway:
    """Injectable dispatcher; tests mock transport without binding a socket."""
    def __init__(
        self,
        transport=_transport,
        core_url=CORE_URL,
        bridge_url=BRIDGE_URL,
        deadline_seconds=60.0,
        max_retry_attempts=2,
        retry_backoff_seconds=0.1,
        clock=time.monotonic,
        sleeper=time.sleep,
    ):
        self.transport = transport
        self.core_url = core_url.rstrip("/")
        self.bridge_url = bridge_url.rstrip("/")
        self.deadline_seconds = float(deadline_seconds)
        self.max_retry_attempts = min(2, max(0, int(max_retry_attempts)))
        self.retry_backoff_seconds = max(0.0, float(retry_backoff_seconds))
        self.clock = clock
        self.sleeper = sleeper

    def _upstream(self, method, url, body=None, *, retry_safe=False, deadline=None):
        request_deadline = self.clock() + self.deadline_seconds if deadline is None else deadline
        retries = self.max_retry_attempts if retry_safe else 0
        for attempt in range(retries + 1):
            remaining = request_deadline - self.clock()
            if remaining <= 0:
                raise UpstreamFailure(504)
            failure = None
            try:
                timeout = min(_TIMEOUT, remaining)
                status, raw, headers = self.transport(method, url, body, timeout=timeout)
                if self.clock() >= request_deadline:
                    raise UpstreamFailure(504)
                if len(raw) > MAX_BODY_BYTES:
                    raise ContractError("upstream_invalid_response", "The upstream response is too large.", 502)
                return status, raw, headers
            except UpstreamFailure as exc:
                failure = exc
            except (TimeoutError, socket.timeout):
                failure = UpstreamFailure(504)
            except ConnectionRefusedError:
                failure = UpstreamFailure(503)
            except OSError:
                failure = UpstreamFailure(504)

            # Only connection refusal proves that the request was not
            # accepted. A timeout/reset can happen after Core committed; until
            # durable in-flight coalescing exists, never auto-retry that case.
            if attempt >= retries or failure.status != 503:
                raise failure
            remaining = request_deadline - self.clock()
            delay = min(self.retry_backoff_seconds * (attempt + 1), remaining)
            if delay <= 0 or delay >= remaining:
                raise UpstreamFailure(504)
            self.sleeper(delay)
        raise UpstreamFailure(504)

    @staticmethod
    def _parse_json_object(raw_body):
        if len(raw_body) > MAX_BODY_BYTES:
            raise ContractError("request_too_large", "Request body exceeds the allowed size.", 413)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ContractError("invalid_request", "Request must be valid JSON.", 400)
        if not isinstance(payload, dict):
            raise ContractError("invalid_request", "Request must be a JSON object.", 400)
        return payload

    def _upstream_error(self, status, raw, request_id):
        try:
            decoded = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            decoded = None
        if isinstance(decoded, dict) and isinstance(decoded.get("error"), dict):
            err_code = decoded["error"].get("code")
            if isinstance(err_code, str) and err_code in CANONICAL_ERROR_CODES:
                return self._error(status, request_id, err_code)
        if status == 504:
            return self._error(504, request_id, "upstream_timeout")
        if status >= 500:
            return self._error(503, request_id, "core_unavailable")
        return self._error(502, request_id, "upstream_error")

    def dispatch(self, method, path, raw_body=b""):
        request_id = None
        clean_path = path.split("?", 1)[0]
        try:
            if method == "GET" and clean_path == "/health":
                status, raw, _ = self._upstream("GET", self.core_url + "/health")
                if status < 200 or status >= 300:
                    return self._error(503, request_id, "core_unavailable")
                health = _decode_json(raw)
                if not isinstance(health, dict):
                    return self._error(503, request_id, "core_unavailable")
                health["gateway"] = {"service": "Aadhini Gateway", "api_version": "1"}
                return status, _json_bytes(health), {"Content-Type": "application/json; charset=utf-8"}

            if clean_path == "/v1/mode/default" and method in ("GET", "PUT"):
                if method == "GET":
                    status, raw, _ = self._upstream("GET", self.core_url + "/v1/mode/default")
                    if status < 200 or status >= 300:
                        return self._upstream_error(status, raw, request_id)
                    body = _decode_json(raw)
                    if not isinstance(body, dict):
                        return self._error(502, request_id, "upstream_error")
                    return 200, _json_bytes(body), {"Content-Type": "application/json; charset=utf-8"}
                payload = self._parse_json_object(raw_body)
                if isinstance(payload.get("request_id"), str) and payload["request_id"].strip():
                    request_id = payload["request_id"].strip()
                req = validate_default_mode_request(payload, raw_body=raw_body)
                request_id = req["request_id"]
                status, raw, _ = self._upstream(
                    "PUT", self.core_url + "/v1/mode/default", _json_bytes(req), retry_safe=True
                )
                if status < 200 or status >= 300:
                    return self._upstream_error(status, raw, request_id)
                body = _decode_json(raw)
                if not isinstance(body, dict):
                    return self._error(502, request_id, "upstream_error")
                return 200, _json_bytes(body), {"Content-Type": "application/json; charset=utf-8"}

            if clean_path.startswith("/v1/conversations/") and clean_path.endswith("/mode") and method in ("GET", "PUT"):
                raw_cid = clean_path[len("/v1/conversations/") : -len("/mode")]
                cid = unquote(raw_cid)
                if "/" in cid or not cid.strip():
                    raise ContractError("invalid_request", "conversation_id path parameter is invalid.", 400)
                target = f"{self.core_url}/v1/conversations/{quote(cid, safe='-_.~')}/mode"
                if method == "GET":
                    status, raw, _ = self._upstream("GET", target)
                    if status < 200 or status >= 300:
                        return self._upstream_error(status, raw, request_id)
                    body = _decode_json(raw)
                    if not isinstance(body, dict):
                        return self._error(502, request_id, "upstream_error")
                    return 200, _json_bytes(body), {"Content-Type": "application/json; charset=utf-8"}
                payload = self._parse_json_object(raw_body)
                if isinstance(payload.get("request_id"), str) and payload["request_id"].strip():
                    request_id = payload["request_id"].strip()
                req = validate_conversation_mode_request(cid, payload, raw_body=raw_body)
                request_id = req["request_id"]
                status, raw, _ = self._upstream("PUT", target, _json_bytes(req), retry_safe=True)
                if status < 200 or status >= 300:
                    return self._upstream_error(status, raw, request_id)
                upstream = _decode_json(raw)
                if not isinstance(upstream, dict):
                    return self._error(502, request_id, "upstream_error")
                if "reply" in upstream:
                    result = serialize_core_response(req, upstream)
                    return 200, _json_bytes(result), {"Content-Type": "application/json; charset=utf-8"}
                return 200, _json_bytes(upstream), {"Content-Type": "application/json; charset=utf-8"}

            if clean_path == "/v1/session/reset" and method == "POST":
                payload = self._parse_json_object(raw_body)
                if isinstance(payload.get("request_id"), str) and payload["request_id"].strip():
                    request_id = payload["request_id"].strip()
                req = validate_session_reset_request(payload, raw_body=raw_body)
                request_id = req["request_id"]
                status, raw, _ = self._upstream(
                    "POST", self.core_url + "/v1/session/reset", _json_bytes(req), retry_safe=True
                )
                if status < 200 or status >= 300:
                    return self._upstream_error(status, raw, request_id)
                body = _decode_json(raw)
                if not isinstance(body, dict):
                    return self._error(502, request_id, "upstream_error")
                return 200, _json_bytes(body), {"Content-Type": "application/json; charset=utf-8"}

            if clean_path == "/chat" and method == "POST":
                payload = self._parse_json_object(raw_body)
                translated = translate_legacy_mode_payload(payload, raw_body=raw_body)
                status, raw, headers = self._upstream(
                    "POST", self.core_url + "/chat", _json_bytes(translated)
                )
                return status, raw, self._safe_content_headers(headers)

            if clean_path in ("/discuss", "/schedule", "/approve") and method == "POST":
                status, raw, headers = self._upstream("POST", self.bridge_url + clean_path, raw_body)
                return status, raw, self._safe_content_headers(headers)

            if clean_path == "/scheduled" and method == "GET":
                status, raw, headers = self._upstream("GET", self.bridge_url + clean_path)
                return status, raw, self._safe_content_headers(headers)

            if clean_path == "/v1/chat" and method == "POST":
                payload = self._parse_json_object(raw_body)
                if isinstance(payload.get("request_id"), str) and payload["request_id"].strip():
                    request_id = payload["request_id"].strip()
                request = validate_request(payload, raw_body=raw_body)
                request_id = request["request_id"]
                status, raw, _ = self._upstream(
                    "POST", self.core_url + "/v1/chat", _json_bytes(request), retry_safe=True
                )
                if status < 200 or status >= 300:
                    return self._upstream_error(status, raw, request_id)
                upstream = _decode_json(raw)
                result = serialize_core_response(request, upstream)
                return 200, _json_bytes(result), {"Content-Type": "application/json; charset=utf-8"}

            return self._error(404, request_id, "resource_not_found")
        except ContractError as exc:
            return self._error(exc.http_status, request_id, exc.code)
        except UpstreamFailure as exc:
            return self._error(exc.status, request_id, "upstream_timeout" if exc.status == 504 else "core_unavailable")
        except Exception:
            return self._error(500, request_id, "internal_error")

    @staticmethod
    def _safe_content_headers(headers):
        content_type = headers.get("Content-Type", "application/json; charset=utf-8")
        return {"Content-Type": content_type}

    @staticmethod
    def _error(status, request_id=None, code=None):
        return status, _json_bytes(safe_error(code, status, request_id)), {
            "Content-Type": "application/json; charset=utf-8"
        }


class Handler(BaseHTTPRequestHandler):
    gateway = Gateway()

    def _run(self):
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            length = MAX_BODY_BYTES + 1
        if length < 0 or length > MAX_BODY_BYTES:
            status, body, headers = self.gateway._error(413)
        else:
            raw = self.rfile.read(length) if length else b""
            status, body, headers = self.gateway.dispatch(self.command, urlsplit(self.path).path, raw)
        self.send_response(status)
        for key, value in headers.items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = _run
    do_POST = _run
    do_PUT = _run

    def log_message(self, fmt, *args):
        super().log_message("%s", urlsplit(self.path).path)


def main():
    for upstream in (CORE_URL, BRIDGE_URL):
        if not upstream.startswith("http://127.0.0.1:"):
            raise SystemExit("Gateway upstreams must use localhost HTTP during initial rollout.")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("Aadhini Gateway listening on http://127.0.0.1:%d" % PORT)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
