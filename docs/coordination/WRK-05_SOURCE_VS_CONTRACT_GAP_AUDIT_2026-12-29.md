# WRK-05 Source-vs-Contract Gap Audit — Final Result
**Date:** 29 December 2026  
**Repository:** sivabalaeswar/Aadhini-AI  
**Base:** coordination/wrk-05-contract-remediation  
**Audit branch:** coordination/wrk-05-source-gap-audit  
**Scope:** Laptop-free comparison of approved WRK-05 decisions against the available G1 Gateway source, tests, Termux source identity manifest and WRK-06 evidence.

## 1. Executive result

**Direction is correct; the project is at the design-to-implementation transition, not fully integrated.** This audit found specific, source-verifiable G1 Gateway mismatches. It did not establish that the production Termux Core v3 or Bridge v02 have the same behaviour, because their source contents are not in the GitHub evidence set.

- WRK-05 policy/design: complete; 13/13 Product Owner decisions approved and WRK-05A–F reconciliation artifacts published.
- WRK-05.1 source identity: complete; issue #11 closed and six Termux source paths/hashes recorded.
- G1 Gateway: isolated engineering-branch source available; mismatches documented below.
- Current Termux Core v3 / Bridge v02 conformance: not functionally auditable from current GitHub evidence. The manifest contains path, size, timestamp and SHA-256, not source text.
- WRK-06 security design: published; runtime security proof incomplete.
- End-to-end Tier 1–4 verification: pending. Available G1 CI evidence is mocked/dispatcher-level, not real Termux, Android or live integration.

No runtime code, database, APK, UI, service, port or production state was changed by this audit. No new tests were run.

## 2. Evidence inspected

### Canonical and workstream documents
- WRK-05 Canonical Contract Baseline v1.0.
- WRK-05A Final API Contract Reconciliation v1.0 and the source-backed G1 API contract.
- WRK-05B Final Mode Isolation Reconciliation v1.0.
- WRK-05C Final Memory & Storage Reconciliation v1.0.
- WRK-05D Final Task/Schedule/Approval Contract v1.0.
- WRK-05E Final Gateway Reliability Contract v1.0.
- WRK-05F Final Integration Verification Plan v1.0.
- WRK-05 final workstream status report.
- WRK-05.1 Termux Core/Bridge source identity manifest.
- WRK-06 Security & Android Transport Design v0.1.
- GitHub issues #3, #5–#14 and relevant available comments.

### Actual G1 Gateway source inspected
Branch: engineering/aadhini-gateway-v1  
Evidence baseline commit: c8180219c06ac41158e17f4b9d681e45fd4ec25d

| File | Retrieved blob SHA |
|---|---|
| gateway_server.py | 2e220a1b65921be3eb53150af184a251e579e054 |
| gateway_contract.py | b47e8d9357fbeb0c69ed45a1d1262f9982dcb853 |
| tests/test_gateway_server.py | 4262b04855b4089927e89f641cbe8232243e8dd0 |

The GitHub Actions “Aadhini Gateway Tests” run for commit c8180219c06ac41158e17f4b9d681e45fd4ec25d completed successfully. The inspected tests inject a mock transport; they do not start a real HTTP listener or contact Termux Core/Bridge. This is mocked Gateway CI evidence, not live integration evidence.

### Termux source identity
The manifest records six existing files:
- Core v3: app/aadhini_engine_v3.py
- Bridge v02: server.py, integration_engine.py, tasks/scheduler.py, security/approval_workflow.py, tasks/task_engine.py

Sizes, modification times and SHA-256 values are recorded. No Git branch/commit identity was established for these external Termux files. Their source contents were not available in the repository documents inspected for this audit.

## 3. Verified G1 Gateway gaps against the canonical contract

The following are source-verified in the retrieved G1 Gateway files. They are not inferred from the Termux source manifest.

| ID | Approved target | G1 source behaviour | Finding |
|---|---|---|---|
| G01 | Exactly six modes: normal, work, task, emotional, guardian, intimacy. | Helper accepts companion, task, work, emotional, guardian, bike, tv_kids, tv_entertainment, tv_work, avita_work; it rejects normal and intimacy. | Mismatch: legacy/context labels are treated as modes; two canonical modes are not accepted. |
| G02 | Chat mode is a one-turn hint. Persistent override is per-conversation and changes only through explicit mode-switch action. | When mode is supplied, Gateway calls Core /mode/switch before /chat. | Mismatch: ordinary chat triggers persistent/session mode mutation. |
| G03 | Canonical chat requires Android-created conversation_id; Core resolves and persists conversation context. | Gateway generates an ID when absent but forwards only a message field to Core. | Mismatch: the returned/generated conversation ID is not used by Core in this path. |
| G04 | Android-created request_id is forwarded unchanged; Core owns durable mutation idempotency. | Gateway may generate/echo request_id but does not include it in the Core request body. No durable idempotency store appears in retrieved Gateway code. | Mismatch: Gateway correlation is not Core idempotency. |
| G05 | Mode switch plus first chat turn must commit atomically in Core. | Two sequential upstream calls: mode switch, then chat. There is no rollback if the second call fails. | Mismatch and partial-state risk. |
| G06 | Core owns memory; canonical memory API is defined by WRK-05C. | G1 has no versioned memory routes. | Missing implementation in this Gateway source. |
| G07 | Core owns tasks, schedules, approvals and authoritative results; Bridge is advisory only. | Legacy /schedule, /approve and /scheduled are forwarded directly to Bridge. | Authority boundary is not enforced by this Gateway; delegate to Core or truthfully reject. |
| G08 | Legacy mutation inputs must be validated against caller fixtures. | Legacy POST routes forward raw request bodies; no route-specific schema validation appears in the dispatcher. | Mismatch: global body-size cap is not schema validation. |
| G09 | Every error has a correlation ID and canonical error envelope. | request_id is assigned only after successful request validation. Earlier failures can return null ID. Current envelope differs from canonical ok/request_id/error shape. | Mismatch: invalid requests lack diagnostic correlation. |
| G10 | Canonical invalid input is 400; unknown route is 404/resource_not_found; Core unavailable 503; timeout 504. | G1 uses 413 for size and 422 for unsupported mode. safe_error chooses code from status, not supplied code. 404 has no map entry and falls back to internal_error. | Mismatch in status and stable error mapping. |
| G11 | Connection refusal/unavailable is 503; actual timeout is 504. | Transport groups URLError, TimeoutError and OSError into 504. | Mismatch: refusal and timeout are not distinguished. |
| G12 | One 60-second end-to-end deadline, including lock wait and all hops; max two retries after initial attempt only when safe. | A fixed 25-second timeout is applied per upstream call. No shared remaining-deadline budget or retry/idempotent replay system appears. | Mismatch: no end-to-end deadline or safe retry machinery. |
| G13 | Actual Android client path must use Gateway; Android read timeout target is at least 65 seconds. | G1 Gateway listens on loopback at default port 8768. Available Android/Newavatar audit does not establish a production client path through this Gateway. | Integration gap: actual Android base URL and timeout need source verification. |
| G14 | Signed client authentication, Host/Origin checks, CSRF/CORS/OPTIONS and approved local transport controls under WRK-06. | G1 has no caller authentication, Host/Origin validation, CSRF/CORS policy or OPTIONS handler in the inspected handler. It binds to loopback. | Security gap: loopback binding is useful but is not caller authentication. |
| G15 | Parse and validate configured upstream destinations structurally; reject unexpected hosts/userinfo. | Startup checks whether upstream strings start with http://127.0.0.1:; this is not full URL/authority validation. | Hardening gap: parse host/port/userinfo before trusting configuration. |

Positive observations:
- G1 listener binds to 127.0.0.1, not all network interfaces.
- The inspected handler logs the request path rather than the request body; upstream exception text is not copied into safe error responses.
- Gateway source does not directly access SQLite.
- Mock tests cover route selection, pass-through, validation, response serialization, redaction and non-success Bridge states.

These do not close the authentication, privacy, idempotency, Core-authority or end-to-end gates.

## 4. Cross-workstream architecture gaps

### WRK-05B — Modes and conversation isolation
- Target policy is coherent: six canonical modes, global default plus per-conversation sticky override, one-turn hint semantics, explicit mode switch, immutable Standard/Intimacy vault boundary, app cold-start resets active mode to Normal.
- Migration must scope both conversation messages and memory_items.
- G1 does not pass conversation identity to Core and mutates mode before chat.
- Current Termux Core schema/functions and Android app-launch/session signalling remain unverified.

### WRK-05C — Unified memory and storage
- Target policy is coherent: Core-only memory ownership, two separately encrypted stores, distinct Intimacy key, 7-day temporary-memory retrieval expiry without automatic deletion, permanent-by-default chat history, explicit promotion and preview/token/confirmation cleanup.
- Target /v1/memory/* and /v1/storage/* routes are design targets, not implementation evidence.
- Current DB paths/schema, WAL mode, row counts, encryption state, integrity and exact mapping of both messages and memory items remain unverified. No DB contents were inspected.

### WRK-05D — Tasks, schedules and approvals
- Target policy is coherent: Core sole authority; Android adapter checks OS permissions; Bridge advisory only; approvals bind actor, operation and parameter hash, have a 10-minute default expiry and are consumed atomically at dispatch.
- Target /v1/tasks/*, /v1/schedules/* and /v1/approvals/* routes are not proven to exist in current Core.
- G1 Bridge pass-through does not enforce the target authority boundary.
- No Android adapter dispatch/result protocol has been verified.

### WRK-05E — Reliability
- Target policy is coherent: Core durable idempotency, 30-day retention for completed mutations, same-ID/same-payload replay, different-payload 409, 60-second deadline, max two retries after initial attempt and Android read timeout at least 65 seconds.
- None of these durable Core/Gateway mechanisms is implemented in the inspected G1 files.
- Mutation retries must remain disabled until Core idempotency is implemented and tested.

### WRK-05F — Verification
- Tier 1 mocked, Tier 2 local HTTP/concurrency, Tier 3 fixtures/disposable-copy migration, Tier 4 separately approved physical-device pilot are clearly separated.
- The available G1 CI success is mock-transport evidence. No new Tier 1–4 tests were executed by this audit.

## 5. Additional security and device findings already recorded

The WRK-06A read-only audit records these Newavatar findings:
- global Android cleartext traffic allowance;
- WebView mixed content enabled and WebView debugging enabled;
- Gemini API key stored in WebView localStorage and direct provider calls made from page code with the key in the URL query;
- local client requests do not carry the approved signed identity/request envelope.

These are findings already recorded by WRK-06A. They require a separately scoped remediation package; this audit changed nothing in the app.

The Termux source identity manifest records:
- Core v3 default bind: 127.0.0.1:8766;
- Bridge v02 default bind: 127.0.0.1:8765;
- NiRa Core historically recorded at 127.0.0.1:8765 as well.

This is a documented default-port collision between Bridge v02 and NiRa Core. It is not proof both listeners are running now. Reconcile actual process ownership/ports only in a named, approved read-only device check; do not change ports in this audit.

SQLCipher:
- Termux native SQLCipher ctypes create/write/reopen/query and wrong-key rejection passed on Motorola Edge 60 Pro.
- This does not prove an installed Python DB-API binding, Android Keystore access, Android SQLCipher build, cross-runtime DB compatibility, WAL/backup/integrity or production key custody.

## 6. Workstream status and bottleneck

| Workstream | Current status | Remaining |
|---|---|---|
| WRK-05 policy/design | Complete | No more policy clarification needed for audited topics. |
| WRK-05.1 source identity #11 | Closed / complete | Source-content contract review is separate. |
| WRK-05A API contract | Design complete | Map current Core/Bridge source and fixtures to approved routes/schemas. |
| WRK-05B modes | Design complete | Core schema/functions and Android lifecycle proof; implementation/tests. |
| WRK-05C memory | Design complete | Read-only DB/schema audit; encrypted-scope design implementation after gates. |
| WRK-05D tasks/approvals | Design complete | Actual Core route/lifecycle and Android adapter proof; implementation/tests. |
| WRK-05E reliability | Policy complete; G1 defects verified | Core idempotency, deadline/error/retry and atomic chat implementation/tests. |
| WRK-05F verification | Strategy complete | Execute tiers 1–3; live tier 4 separately gated. |
| WRK-06A source audit | Closed for audit scope | Findings still require remediation. |
| WRK-06B #14 | Open | Android Keystore, Android SQLCipher, cross-runtime and IPC tests. |
| WRK-06 #12 | Open | Security and transport implementation/verification. |

**Main bottleneck:** not lack of design decisions. The main blocker is missing source-content/runtime evidence for Core v3 and Bridge v02, plus the unbuilt Android native POC. A secondary coordination inefficiency is that WRK-05A–F have separate final design docs, while the next engineering work packages and one-writer implementation plan are not yet fully operationalised.

**Are we stuck?** No prolonged deadlock is demonstrated by the evidence. We are at a real engineering gate. Re-discussing already approved policy would waste time; the next work should gather narrowly scoped source excerpts and then move into single-writer implementation packages.

## 7. Recommended execution order

1. Finish source-contract verification without a laptop: from Termux, capture small, sanitized excerpts for the six hash-identified Core/Bridge files—only route declarations, request parsing, mode resolution, memory/schema ownership, task/approval authority, idempotency and scheduler/executor call sites. Exclude secrets, .env, database contents, chat and private memory. Compare captured excerpts to the recorded source hashes.
2. Reconcile actual Core/Bridge routes and data ownership with target APIs. Mark each present, partial, absent or ambiguous; do not invent endpoints.
3. Prepare one-writer implementation work packages for G1 Gateway mismatches and Core gaps. Keep production Core/Bridge files untouched until current source and tests are mapped.
4. Run isolated mocked/unit and local ephemeral HTTP tests; then disposable-copy schema/migration tests.
5. Complete Android Keystore/SQLCipher proof and authenticated IPC decision before encrypted production storage or cross-runtime DB changes.
6. Only then request separate go/no-go for physical-device/live integration. Keep UI frozen and Termux services manually started only for named tests.

## 8. Audit limitations and no false claims

- Current Termux source contents were not accessible through this GitHub repository; only the source identity manifest was inspected.
- No DB files, WAL/SHM, rows, private memory, secrets or .env values were opened.
- No Termux service was started.
- No runtime code, database, port, APK, UI or deployment was changed.
- No tests were run by this audit. The cited CI run is pre-existing mocked Gateway evidence.
- Current production app/client routing and live process/port ownership were not verified.
- This is a source-vs-contract gap audit, not a security certification or production-readiness approval.

## 9. Final disposition

**Audit result: COMPLETE for currently available evidence; runtime conformance remains PARTIALLY UNVERIFIED.**

The G1 Gateway source has concrete implementation gaps in request identity propagation/idempotency, atomic mode-aware chat, Core-owned task/approval routing, canonical error/deadline handling and authenticated local-client transport. Do not integrate this G1 branch into production as-is.

**Next action:** Termux read-only sanitized source-excerpt capture for the six hash-identified Core v3 / Bridge v02 files. This is laptop-free and is the shortest route to close the remaining source-conformance uncertainty.

No production implementation or migration is authorized by this report.
