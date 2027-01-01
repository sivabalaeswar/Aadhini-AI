"""Aadhini Gateway — compatibility-first localhost HTTP adapter.

This process owns no memory/database and never executes capability actions.
It forwards chat to Aadhini Core v3 and keeps Bridge endpoints separate.
"""
import json
import os
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from gateway_contract import ContractError, validate_request, serialize_core_response, safe_error, MAX_BODY_BYTES

CORE_URL = os.environ.get("AADHINI_CORE_URL", "http://127.0.0.1:8766").rstrip("/")
BRIDGE_URL = os.environ.get("AADHINI_BRIDGE_URL", "http://127.0.0.1:8765").rstrip("/")
HOST = "127.0.0.1"
PORT = int(os.environ.get("AADHINI_GATEWAY_PORT", "8768"))
_TIMEOUT = float(os.environ.get("AADHINI_UPSTREAM_TIMEOUT", "25"))
_mode_lock = threading.RLock()


class UpstreamFailure(Exception):
    def __init__(self, status):
        self.status = status


def _json_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _transport(method, url, body=None):
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=_TIMEOUT) as response:
            return response.status, response.read(MAX_BODY_BYTES + 1), dict(response.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(MAX_BODY_BYTES + 1), dict(exc.headers or {})
    except (urllib.error.URLError, TimeoutError, OSError):
        raise UpstreamFailure(504)


def _decode_json(raw):
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ContractError("upstream_invalid_response", "The upstream returned invalid JSON.", 502)


class Gateway:
    """Injectable dispatcher; tests mock transport without binding a socket."""
    def __init__(self, transport=_transport, core_url=CORE_URL, bridge_url=BRIDGE_URL):
        self.transport = transport
        self.core_url = core_url.rstrip("/")
        self.bridge_url = bridge_url.rstrip("/")

    def _upstream(self, method, url, body=None):
        try:
            status, raw, headers = self.transport(method, url, body)
        except UpstreamFailure:
            raise
        except (OSError, TimeoutError):
            raise UpstreamFailure(504)
        if len(raw) > MAX_BODY_BYTES:
            raise ContractError("upstream_invalid_response", "The upstream response is too large.", 502)
        return status, raw, headers

    def dispatch(self, method, path, raw_body=b""):
        request_id = None
        try:
            if method == "GET" and path == "/health":
                status, raw, _ = self._upstream("GET", self.core_url + "/health")
                if status < 200 or status >= 300:
                    return self._error(503, request_id)
                health = _decode_json(raw)
                if not isinstance(health, dict):
                    return self._error(503, request_id)
                health["gateway"] = {"service": "Aadhini Gateway", "api_version": "1"}
                return status, _json_bytes(health), {"Content-Type": "application/json; charset=utf-8"}

            if path in ("/chat", "/discuss", "/schedule", "/approve") and method == "POST":
                target = self.core_url + path if path == "/chat" else self.bridge_url + path
                status, raw, headers = self._upstream("POST", target, raw_body)
                return status, raw, self._safe_content_headers(headers)

            if path == "/scheduled" and method == "GET":
                status, raw, headers = self._upstream("GET", self.bridge_url + path)
                return status, raw, self._safe_content_headers(headers)

            if path == "/v1/chat" and method == "POST":
                if len(raw_body) > MAX_BODY_BYTES:
                    raise ContractError("request_too_large", "Request body exceeds the allowed size.", 413)
                try:
                    payload = json.loads(raw_body.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    raise ContractError("invalid_json_shape", "Request must be valid JSON.", 400)
                request = validate_request(payload, raw_body=raw_body)
                request_id = request["request_id"]
                with _mode_lock:
                    if request.get("mode"):
                        mode_body = _json_bytes({"mode": request["mode"]})
                        mode_status, mode_raw, _ = self._upstream(
                            "POST", self.core_url + "/mode/switch", mode_body
                        )
                        if mode_status < 200 or mode_status >= 300:
                            return self._error(422, request_id)
                        _decode_json(mode_raw)
                    core_body = _json_bytes({"message": request["message"]})
                    status, raw, _ = self._upstream("POST", self.core_url + "/chat", core_body)
                if status < 200 or status >= 300:
                    return self._error(503 if status >= 500 else 502, request_id)
                upstream = _decode_json(raw)
                result = serialize_core_response(request, upstream)
                return 200, _json_bytes(result), {"Content-Type": "application/json; charset=utf-8"}

            return self._error(404, request_id)
        except ContractError as exc:
            return self._error(exc.http_status, request_id, exc.code)
        except UpstreamFailure as exc:
            return self._error(exc.status, request_id)
        except Exception:
            return self._error(500, request_id)

    @staticmethod
    def _safe_content_headers(headers):
        content_type = headers.get("Content-Type", "application/json; charset=utf-8")
        return {"Content-Type": content_type}

    @staticmethod
    def _error(status, request_id=None, code="internal_error"):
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
