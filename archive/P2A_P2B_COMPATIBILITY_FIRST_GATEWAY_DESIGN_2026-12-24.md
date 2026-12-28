# Aadhini OS — P2-A/P2-B Compatibility-First Gateway Design
Date: 2026-12-24
Status: G0 backend decision approved; G0 API contract baseline frozen for G1 mocked tests. No source, database, service, port or Android client changes performed.

## 1. Purpose
Define a reversible API compatibility layer and staged Aadhini Gateway rollout using the audited existing Termux services. This document continues the existing Aadhini OS architecture; it does not replace or restart it.

## 2. Non-negotiable ownership
- Aadhini OS remains the Master System.
- Aadhini Core owns intelligence, context, routing, policy, memory interfaces and governance.
- NiRa remains the companion/UI/persona and 3D presence; it is not a separate brain or OS.
- Existing databases remain untouched in the initial gateway stages.
- No agent or UI may bypass Core policy for a capability action.

## 3. Existing client/API compatibility inventory
| Client/service | Current target | Request | Response behavior to preserve |
|---|---|---|---|
| Newavatar WebView | http://127.0.0.1:8765/chat | POST {message} | Reads data.reply; do not break its current response contract |
| NiRa-Android WebView | 127.0.0.1:8765/health and /chat | POST {message} | Reads data.reply; health check must remain compatible |
| Mobile Agent | Core URL 127.0.0.1:8765/chat via /brain | POST {message} | Forwards Core response unchanged; preserve fields |
| NiRa Core | listens 127.0.0.1:8765 | POST /chat {message} | NiRa-specific reply/mode/route/memory metadata |
| Aadhini Core v3 | default 127.0.0.1:8766 | POST /chat {message} | reply/mode/provider/model/latency_ms/memory_used/memory_saved/memory_id |
| Bridge v02 | default 127.0.0.1:8765 | /chat, /discuss, /schedule, /approve | Preserve task/reply/final_decision, discussion and approval/scheduler response semantics |

**Known collision:** NiRa Core and Bridge v02 both default to port 8765. They cannot both bind the same address/port simultaneously. The audit found no live listener at the snapshot time; this does not resolve the design collision.

## 4. Canonical versioned contract proposal
Introduce a new versioned interface without silently changing legacy endpoints:

### POST /v1/chat
Request fields:
- request_id: unique client-generated or gateway-generated idempotency key.
- conversation_id: stable conversation identifier where available.
- message: required non-empty user text.
- mode: optional existing mode name; preserve unknown legacy values as validation errors rather than silently remapping.
- client: optional client identifier such as nira_android or newavatar.
- locale: optional language/locale hint.

Response fields:
- request_id, conversation_id.
- status: response_only, awaiting_approval, executing, succeeded or failed.
- reply: user-facing text.
- mode.
- provider and model only when the actual provider/model is known; omit or mark unavailable rather than fabricate.
- memory: optional metadata (used/saved/source IDs), without exposing private memory content unnecessarily.
- action: optional structured action state and approval reference; never claim execution from a plan alone.
- error: safe machine-readable code and user-safe message on failure.

### GET /health
Return service identity, API version and component readiness. Do not disclose secrets, environment values, filesystem paths or raw provider errors.

### Compatibility endpoints
- Keep legacy /chat and /health behavior for existing Android clients during migration.
- Keep Mobile Agent /brain response forwarding unchanged until its client is explicitly migrated and tested.
- Keep Bridge /discuss, /schedule, /scheduled and /approve as a separate compatibility surface until their semantics are implemented behind Core policy. Do not map them to unrelated /v1/chat behavior.
- A compatibility adapter must preserve required legacy response fields and status semantics. It must not convert planning_only or approval_ready into success.

## 5. Gateway request flow
1. Client sends request to Gateway.
2. Gateway validates JSON shape, size limits, request_id and supported mode.
3. Gateway identifies client and compatibility contract; Origin checks are supplementary and not authentication.
4. Gateway forwards the request to the selected Aadhini Core backend through an internal adapter.
5. Core builds context, selects provider and applies policy.
6. If no capability action is requested, return a normal response_only result.
7. If an action is requested, return a plan or awaiting_approval until a separately verified executor reports completion.
8. Gateway serializes either the versioned response or the exact legacy response shape required by the caller.
9. Record a privacy-minimized audit event; never log API keys or full sensitive content by default.

## 6. Reversible rollout stages
**G0 — Design freeze:** approve endpoint schema, error/status vocabulary, compatibility matrix and gateway ownership. No runtime changes.
**G1 — Shadow adapter tests:** implement contract tests using mocked upstream responses. Do not start or bind a service. Confirm exact legacy response compatibility.
**G2 — Local isolated gateway:** add a new Gateway process on a candidate localhost port only after a fresh listener check. Keep all existing services and clients unchanged. Use mock upstreams first; then test against one selected backend.
**G3 — Compatibility client pilot:** migrate one test client only after G2 passes. Keep rollback to its previous base URL. Do not change all Android clients at once.
**G4 — Canonical routing:** after a successful Motorola test, migrate remaining clients gradually and retain compatibility routes for a defined period.
**G5 — Retire duplicate paths:** only after logs/tests prove no client depends on the legacy endpoint and user approves removal.

## 7. Port strategy — explicitly unresolved
- Do not assume 8768 or any other port is free based on an old snapshot.
- Before G2, re-check current listeners and service startup configuration in one consolidated read-only command.
- Keep existing service ports unchanged during G0/G1.
- Resolve the NiRa Core/Bridge 8765 collision by assigning distinct backend ports only in a documented cutover plan with rollback. Do not move either service yet.
- Gateway candidate port is selected only after the live check and a recorded decision.

## 8. Backend selection decision — APPROVED
The project owner selected **Aadhini Core v3 Python** as the initial transitional backend behind the Gateway.
- This is a transitional runtime choice; it does not change canonical ownership or reject the Kotlin Core prototype.
- Gateway uses a narrow internal adapter to Aadhini Core v3. Gateway must not access SQLite directly or bypass Core policy.
- Provider/model response metadata is included only when actually confirmed by the backend.
- The decision and frozen G1 API baseline are recorded in `P2_GATEWAY_G0_BACKEND_DECISION_AND_CONTRACT_2026-12-24.md`.
- Universal Memory v2 cloud/ChatGPT sync and full capability execution remain unimplemented/unverified.

## 9. Test matrix and acceptance gates
- Contract validation: valid request, missing message, malformed JSON, oversized body, unsupported mode.
- Legacy parity: Newavatar and NiRa-Android /chat reply parsing; health checks; Mobile Agent /brain response passthrough.
- Bridge compatibility: /discuss, /schedule timezone validation, /scheduled state, /approve state semantics.
- Provider behavior: actual provider metadata, timeout, provider failure and fallback; no secrets in errors/logs.
- Governance: approval denied, expired, replayed, mismatched action/parameters; no execution without approval.
- Reliability: Gateway unavailable, upstream unavailable, duplicate request_id, timeout and retry.
- Rollback: restore prior client base URL and stop Gateway without touching any database.
- Device validation: Motorola install/runtime tests are distinct from source tests and CI build success.

## 10. Security constraints
- Bind local Gateway/upstreams to 127.0.0.1 only for initial local use.
- Keep provider keys in protected backend-side secret storage; never expose them in WebView localStorage or client JS.
- Do not add permissive CORS as a substitute for authentication.
- Use request size limits, strict schemas, timeouts, safe error redaction and rate limits.
- Gateway does not itself grant capability permissions; Core policy remains authoritative.

## 11. Explicitly out of scope for P2-A/P2-B
- No SQLite schema changes, database merging or memory migration.
- No cloud sync or ChatGPT sync implementation.
- No provider-key rotation or security-setting changes.
- No general-purpose Android automation or scheduler executor.
- No BIK-E hardware integration.
- No port changes, Android app edits, APK build/install or service start in this design-only stage.

## 12. G0 decision and next gates
1. **Backend:** approved — Aadhini Core v3 Python (transitional).
2. **API contract:** G1 baseline frozen in `P2_GATEWAY_G0_BACKEND_DECISION_AND_CONTRACT_2026-12-24.md`.
3. **Next:** G1 mocked contract tests only; no service start or socket bind.
4. **Before G2:** perform a fresh consolidated Termux listener/startup check, then record Gateway/backend port allocation and rollback plan.

## 13. Current status
P2-A/P2-B design documented; G0 backend decision and G1 contract baseline recorded. G1 implementation/tests have not yet been run. Existing application source, databases, ports, running services and Android clients remain unchanged.