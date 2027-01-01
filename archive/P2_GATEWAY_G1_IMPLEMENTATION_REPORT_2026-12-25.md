# Aadhini Gateway — G1 Implementation & Mocked Integration Report
Date: 2026-12-25
Status: G1 implementation committed; GitHub Actions compile + mocked test job PASSED. G2 not started.

## What was implemented
- `gateway_server.py`: isolated standard-library HTTP server and injectable Gateway dispatcher.
- `POST /v1/chat`: validates the frozen G0 contract, routes through Aadhini Core v3 HTTP API, and serializes only backend-reported provider/model and memory metadata.
- Legacy `POST /chat`: forwards to Aadhini Core and preserves the upstream response bytes/fields.
- `GET /health`: forwards Core health and adds Gateway identity/version.
- Bridge compatibility routes remain separate proxies: `/discuss`, `/schedule`, `/scheduled`, `/approve`.
- Local-only listener: `127.0.0.1`; default Gateway port is configurable (8768 is a candidate only, not approved/live-checked).
- No SQLite direct access, schema changes, DB merges, capability executor, provider-key access, or secret logging.

## Test evidence
- Existing contract suite: 14 tests, previously passed and committed in G1 baseline.
- New Gateway dispatcher suite: 12 mocked integration tests covering Core routing, mode switch, legacy byte passthrough, Bridge route separation, health, validation, provider metadata omission, redacted upstream failures and non-success planning/approval states.
- GitHub Actions run: [51651497061](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/51651497061) — completed SUCCESS.
- CI steps: Python 3.12 setup, `py_compile` for Gateway modules, and `python -m unittest discover -s tests -v`.
- This proves source compilation and mocked dispatcher behavior in GitHub Actions; it does not prove live Termux/Core/Bridge or Motorola integration.

## Important limitations / deployment gates
1. The existing Aadhini Core v3 mode API is session-level. The Gateway serializes its own mode-switch + chat pair, but other direct Core clients could still change the shared mode. Conversation-isolated mode state is not implemented here.
2. Bridge currently defaults to port 8765, which conflicts with NiRa Core's audited default. The Bridge proxy is configurable but will not work until the existing collision is resolved in a separate, verified cutover.
3. The default Gateway port 8768 is not confirmed free. Do not start this service until G2 performs a fresh consolidated listener/startup check and records the port decision.
4. No Android client base URL was changed. No APK was built or installed. No live service was started.
5. No cloud storage or bidirectional ChatGPT memory sync is implemented by this Gateway.
6. Gateway is a localhost compatibility adapter, not a general capability executor. Plans/approval states cannot be reported as completed execution.

## Files and branch
Branch: `engineering/aadhini-gateway-v1`
- `gateway_server.py`
- `tests/test_gateway_server.py`
- `.github/workflows/gateway-tests.yml`

The archive branch and default branch were not modified. Production Core, NiRa, Bridge, Mobile Agent, Android client code and all seven SQLite databases remain untouched.

## Next gate
G2: read-only consolidated Termux process/listener/startup audit; resolve backend/Bridge port allocation without changing existing services; then run the Gateway against one selected local Core backend using a reversible localhost-only pilot. Android migration remains a later gate.
