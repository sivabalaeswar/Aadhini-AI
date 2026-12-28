# WRK-04 — Core v3 + Bridge v02 Contract Audit
**Audit date:** 2026-12-28  
**Audit type:** Read-only repository/evidence review; no runtime services started and no application source changed.  
**Repository baseline:** `sivabalaeswar/Aadhini-AI`  
**Baseline branch:** `fix/windows-invalid-core-readme-path`  
**Baseline commit:** `029f0cd7a42e60e9eacec4df31c9e9698dd418a5`  
**Status:** PARTIAL — historical source audit evidence recovered; fresh Termux source/runtime verification required.

## 1. Executive result

The current GitHub checkout contains the Gateway G1 implementation and Kotlin Core/Platform/Android modules, but it does **not** contain the selected transitional Python Core v3 runtime or Bridge v02 source package. The repository tree at the baseline commit has 397 entries; no `aadhini_core/app/aadhini_engine_v3.py`, Bridge `server.py`, or Bridge task/approval implementation files are present.

The project archive contains a detailed read-only Motorola/Termux source audit dated 2026-12-24. It records meaningful historical findings, but it is not a fresh inspection of the current device files. The archive does not record source hashes or complete endpoint request/response schemas. Therefore this report distinguishes historical source findings from current contracts that remain unverified.

No Core, Bridge, Gateway, database, service, port, Android client, or APK changes were made in this audit.

## 2. Evidence inspected

1. GitHub recursive tree for `fix/windows-invalid-core-readme-path` at `029f0cd7a42e60e9eacec4df31c9e9698dd418a5` (397 entries; not truncated).
2. `archive/PHASE1_RUNTIME_INTEGRATION_AUDIT_2026-12-24.md`.
3. `archive/PHASE2_INTEGRATION_BLUEPRINT_2026-12-24.md`.
4. `archive/PHASE2_P1.2_MEMORY_PROVIDER_AUDIT_2026-12-24.md`.
5. `archive/P2_GATEWAY_G0_BACKEND_DECISION_AND_CONTRACT_2026-12-24.md`.
6. `archive/P2_GATEWAY_G1_IMPLEMENTATION_REPORT_2026-12-25.md`.
7. Current Gateway source/test files at the same baseline commit.

Evidence hierarchy: committed source and current device source are authoritative for implementation; prior audit documents are historical source-inspection evidence only; design/decision documents establish intended ownership, not implementation proof.

## 3. Core v3 — historical source findings

The 2026-12-24 Phase 1 audit records that it inspected:
- `aadhini_core/app/aadhini_engine_v3.py` and related version files.

The recorded findings are:
- Exposes health, memory list/add/forget/pin, mode switch, and chat routes.
- Uses SQLite via an environment-configurable DB path, defaulting to Aadhini's `aadhini.db`.
- Has companion, task, work, emotional, guardian, bike, and TV/work mode contexts.
- Conversation history is limited to the latest 12 messages; memory matching scans a bounded recent DB window and includes pinned memories.
- Forget and pin endpoints mutate SQLite; no authentication/approval gate was evident in the audited route code. The historical audit therefore recommends loopback-only operation until a security boundary is implemented and tested.
- The inspected Android app path did not establish that the current Android chat path calls this runtime.

The 2026-12-25 Gateway G1 implementation report additionally describes the existing Core v3 mode API as **session-level**, and states that per-conversation isolation is not implemented by the Gateway.

### Core v3 contract gaps still requiring fresh source proof

- Exact URL paths, HTTP methods, request/response JSON shapes, and status codes for every Core route.
- Whether the current Core v3 source now supports `conversation_id` and request-scoped mode; whether its mode state remains process/session-global.
- Whether chat persists conversation messages against a supplied conversation identifier, and the exact session-state schema/semantics.
- Memory list/add/forget/pin schemas, ownership checks, and whether any authentication/authorization has since been added.
- Health readiness fields and provider/model/latency/memory response fields.
- Current process bind host/port and start-script configuration.

**Do not infer** that a route accepts `conversation_id` merely because the Gateway contract carries the field.

## 4. Bridge v02 — historical source findings

The 2026-12-24 Phase 1 audit records inspection of:
- `server.py`
- `integration_engine.py`
- `agents/agent_dispatcher.py`
- `agents/api_orchestrator.py`
- `agents/brain_router.py`
- `agents/orchestrator.py`
- `agents/file_agent.py`
- `agents/research_agent.py`
- `agents/coding_agent.py`
- `security/permission_engine.py`
- `tools/tool_registry.py`
- `tasks/task_engine.py`
- `tasks/scheduler.py`

Recorded endpoint surface:
- `/health`
- `/scheduled`
- `/discuss`
- `/chat`
- `/approve`
- `/schedule`

Recorded implementation findings:
- Active `/chat` calls `process_chat(body, ask_gemini, discussion)`; Gemini was the active provider path in the audited source.
- Server binds to loopback.
- No separate authentication check was evident in the audited `/approve` route; CORS is not authentication.
- Approval records are persistent SQLite UUID records, bound to exact task and mode; pending decisions transition to approved or rejected.
- The inspected integration path requests approval and returns when approval is missing. Approval itself does not perform the requested action.
- Scheduler stores timezone-aware tasks, polls every 15 seconds, changes due tasks to `awaiting_approval`, creates an approval request, and after approval sets `approved_ready` (or `rejected`). No post-approval executor was found.
- Task CRUD exists in a separate SQLite task store. Update/delete require `approved=True`; the audited chat path did not show direct dispatch to these CRUD functions.
- Permission engine and tool registry are decision/catalogue components, not general capability executors. General file/research/coding/system actions were reported as planning-only; no general executor was found.
- Bridge memory engine owns a separate memories table but was not called by the audited `process_chat` path; its reported table had zero rows at the inventory snapshot.

### Bridge contract gaps still requiring fresh source proof

- Exact request/response shapes and status transitions for `/schedule`, `/scheduled`, `/approve`, `/discuss`, and `/chat`.
- Whether approval identifiers are single-use, expire, resist replay, and bind to action parameters/requester (historical notes confirm task + mode binding only).
- Exact authentication/authorization behaviour on current `/approve` and `/schedule`.
- Whether a post-approval executor has since been introduced.
- Whether task lifecycle remains in Bridge SQLite or is now delegated to Core.
- Current server host/port and collision resolution.

## 5. Port and storage observations

Historical Phase 1 inventory recorded:
- Aadhini Core v3 default: `127.0.0.1:8766`.
- NiRa Core default: `127.0.0.1:8765`.
- Bridge v02 default: `127.0.0.1:8765`, conflicting with NiRa Core if both start on the same address/port.
- Mobile Agent: `127.0.0.1:8767`.
- Gateway candidate: `8768`, not approved or live-checked.

At the time of that historical snapshot, no processes/listeners on 8765/8766/8768 were reported. This is stale evidence, not a current listener check.

The Phase 1 audit reported seven SQLite databases with `PRAGMA integrity_check = ok` and an existing verified backup. The stores are separate and have non-uniform schemas. **Do not merge, migrate, modify, or delete any existing database as part of this audit.**

## 6. Reconciliation with approved architecture decisions

| Decision | Intended authority | Historical implementation evidence | Current assessment |
|---|---|---|---|
| D-01 Conversation mode | Global default + per-conversation override; isolated | Core v3 mode API recorded as session-level; Gateway changes mode globally and drops conversation_id when forwarding to /chat | FAIL at Gateway G1; Core capability pending fresh proof |
| D-02 Memory | UI → Gateway → Core → Storage; Core owns memory; unified facade | Core v3 has own SQLite memory APIs; NiRa Core and Bridge have separate stores; Bridge memory not used by process_chat | PARTIAL; unified facade not implemented/verified |
| D-03 Tasks/schedules/approvals | Core owns records, lifecycle, schedule definitions, approval policy; Bridge advisory only | Bridge has task, approval and scheduler SQLite stores/routes; approved_ready has no recorded executor | CONFLICT / FAIL against canonical ownership; legacy compatibility intent does not grant Bridge authority |
| D-04 Security | Runtime permissions on Android; Core approval authority; encrypted storage; metadata-only audit | Bridge /approve lacked evident auth; Core forget/pin lacked evident auth; loopback restrictions recorded; encryption/key ownership not established in these route audits | PARTIAL / HIGH-RISK GAPS |
| Dependency direction | Android → Platform → Core; Bridge advisory | Gateway is a separate localhost adapter; Bridge routes are raw compatibility proxies | PARTIAL; route authority boundary must be corrected before production use |

### Compatibility contract discrepancy

The frozen G0 Gateway contract intentionally says Bridge `/discuss`, `/schedule`, `/scheduled`, and `/approve` remain distinct compatibility endpoints and are not silently redirected to `/v1/chat`. That preserves endpoint compatibility, but it does **not** authorize Bridge to become the authoritative task database or approval authority. Under the later WRK-03 D-03 decision, any compatibility adapter must delegate or validate task/approval policy through Core, or remain explicitly disabled/non-authoritative during transition. This discrepancy must be resolved in the API contract before any route implementation change.

## 7. Confirmed Gateway G1 defects carried forward from independent review

At baseline commit `029f0cd7a42e60e9eacec4df31c9e9698dd418a5`:
- `POST /v1/chat` uses Core `/mode/switch` with a shared mode state, then sends only `{"message": ...}` to `/chat`; it does not forward `conversation_id`, `request_id`, `client`, or `locale` to Core.
- `/schedule`, `/approve`, and `/scheduled` are passed directly to Bridge as raw passthrough routes.
- `bridge_action_status` exists and is unit-tested but is not called from Gateway dispatch.
- `safe_error` ignores its supplied code and has no 404 mapping.
- Every non-2xx response from Core `/mode/switch` is mapped to HTTP 422.
- G1 tests are mocked dispatcher/contract tests; no live Core/Bridge or listener verification is claimed.

The owner/Codex baseline result of 27 tests passing is valid as a test-run result. It is not evidence of architecture compliance or live integration.

## 8. Risk register

| ID | Severity | Finding | Evidence/status |
|---|---|---|---|
| WRK04-CB-01 | P0 / release blocker | Per-conversation mode isolation is not implemented at Gateway; global Core mode can leak across conversations | Confirmed in Gateway source + G1 report |
| WRK04-CB-02 | P1 | Bridge owns/receives task and approval compatibility routes despite Core-authoritative D-03 | Gateway source + historical Bridge source audit; current runtime pending |
| WRK04-CB-03 | P1 | Bridge approval endpoint lacked evident authentication; Core mutation endpoints lacked evident auth/approval gates | Historical source audit; re-check current sources |
| WRK04-CB-04 | P1 | Scheduler reaches `approved_ready` but no executor was found | Historical Bridge source audit |
| WRK04-CB-05 | P1 | Three separate memory stores; no verified unified Gateway/Core facade | Historical DB/source audits |
| WRK04-CB-06 | P1 | Bridge/NiRa Core port 8765 collision; current listener state unknown | Historical configuration; live check pending |
| WRK04-CB-07 | P2 | Gateway safe error mapping and /mode/switch upstream status mapping defects | Confirmed in Gateway G1 source |
| WRK04-CB-08 | P2 | HTTP handler / transport edge cases not covered by current mocked tests | Gemini review; handler-level tests absent |

## 9. Required next evidence — read-only only

The current repository cannot supply the missing Python runtime files. To complete this audit, collect a fresh, read-only source snapshot from the Motorola Termux environment:

**Aadhini Core v3**
- `aadhini_core/app/aadhini_engine_v3.py`
- Any imported local Python modules that define routes, mode/session state, conversation persistence, memory storage, authentication, or approval.

**Bridge v02**
- `server.py`
- `integration_engine.py`
- `security/approval_workflow.py`
- `security/permission_engine.py`
- `tasks/task_engine.py`
- `tasks/scheduler.py`
- Any route/request schema module imported by those files.

**Runtime evidence**
- Current start scripts/configuration with secret values excluded.
- Current process and listener inventory for 8765, 8766, 8767 and 8768.
- Do not start/stop services, change ports, run migration scripts, inspect `.env` contents, print API keys, or open/write SQLite databases. Existing database files remain untouched.

For the next device collection, source files must be accompanied by SHA-256 hashes and relative paths. The snapshot should exclude `.env`, secret files, database files, backups, user memory content, and generated caches.

## 10. Exit criteria for this audit

- [ ] Fresh Core v3 source snapshot and SHA-256 manifest reviewed.
- [ ] Fresh Bridge v02 source snapshot and SHA-256 manifest reviewed.
- [ ] Exact endpoint method/path/request/response/status matrix documented.
- [ ] Conversation/session/mode ownership and scope proved from current code.
- [ ] Task/schedule/approval authority and approval replay/expiry semantics proved.
- [ ] Memory API and storage ownership mapped without exposing memory content.
- [ ] Current process/listener/startup configuration captured read-only.
- [ ] G0 compatibility contract discrepancy reconciled with WRK-03 D-03.
- [ ] Final Core/Bridge contract audit reviewed independently by Gemini and cross-checked by Organizer.

**Current conclusion:** This is a useful historical contract map, not a completed live contract audit. Keep WRK-04 implementation in REVIEW/BLOCKED for route and architecture changes until the fresh Termux evidence is supplied and reconciled.