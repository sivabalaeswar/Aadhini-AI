# WRK-05F — Final Integration & Regression Verification Plan v1.0

**Authority:** Organizer final reconciliation under Product Owner authorization.
**Status:** Test plan finalized; no tests executed by this document.
**Baseline:** [WRK-05 Canonical Contract Baseline v1.0](WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md)
**Contracts:** WRK-05A through WRK-05E final reconciliation documents in the same coordination directory.
**Source strategy reviewed:** Antigravity WRK-05F final strategy, branch `docs/wrk-05b-05f-final-reports` @ `aefe850f47d67e2b823e52cbdebbacf554847e21`.

## 1. Verification rules

- Mocked tests, local loopback HTTP tests, fixture/migration tests and physical-device/live tests are four distinct evidence classes. Never report one tier as another.
- The historical G1 result of 27/27 mocked tests is prior evidence only; it is not a fresh run and does not prove live integration.
- All implementation testing occurs on isolated branches with one writer per file.
- No fixed production/Termux ports are used in Tier 2. Bind real local test servers only to ephemeral `127.0.0.1:0`.
- Tier 3 uses synthetic or sanitized schema fixtures and verified database backup **copies**, never live Termux DBs.
- Tier 4 is separately gated. It uses the user's manual Termux workflow: start only named services for the scoped test window, then stop immediately and confirm teardown.
- Frozen Android UI/avatar layouts are regression subjects, not redesign scope.

## 2. Four verification tiers

### Tier 1 — Pure unit and contract tests
- Deterministic clocks for 7-day expiry and approval expiry.
- In-memory SQLite for mode resolution, idempotency, cleanup preview tokens and lifecycle transitions.
- Zero sockets, no real API calls, no device DB access.

### Tier 2 — Local loopback HTTP and concurrency
- Gateway + stub Core/provider/adapter on ephemeral `127.0.0.1:0`.
- Real HTTP framing, JSON/body limits, malformed content, content-length/chunked behaviour, CORS/OPTIONS, client disconnect, concurrency and timeout injection.
- Verify connection refusal 503 versus actual timeout 504, shared 60-second deadline, max two retries after initial attempt, same-ID replay/conflict, error redaction and atomic mode/chat.
- Production ports 8765–8768 must not be occupied or reused by these tests.

### Tier 3 — Fixture parity and non-destructive migration dry-run
- Use audited request/response fixtures for legacy `/chat`, Bridge compatibility routes, Newavatar/NiRa-Android and the actual selected Android client.
- Use sanitized schema-only fixtures or verified backup copies.
- Verify migration of both conversation history and memory items, row counts, key/scope distributions, content hashes, integrity and rollback.
- Never read private memory or secrets for evidence collection; do not mutate the original database.

### Tier 4 — Live loopback and physical Motorola device
This tier requires a separate written go/no-go gate. Preconditions:
1. WRK-05A–F reconciliation docs reviewed and cross-linked.
2. Current Termux Core v3 and Bridge v02 source snapshots/paths and SHA-256 hashes captured without secrets, DB contents or private memory.
3. Read-only schema/integrity and fresh backup/hash manifest verified.
4. WRK-06 authentication, CSRF/Origin/Host, Android transport, approval replay/expiry and encryption/key custody gates passed.
5. Actual Android client path/base URL/timeout verified from source; no assumed Gateway integration.
6. Listener/port map approved; no port changes by this test plan.
7. Exact test cases, data fixture, rollback and service teardown steps recorded.
8. Separate Product Owner approval for the live test window.

During the window, manually start only services needed by that test, run the specified Motorola Edge 60 Pro flow, stop all services immediately, then confirm no lingering listeners. A stopped Termux service outside a named test window is normal and is not a failure.

## 3. Final acceptance matrix

| Area | Required cases | Pass condition |
|---|---|---|
| Chat/E2E | Android → Gateway → Core → provider → Core → Gateway → Android; correlation/context fidelity | Correct reply and IDs; Core effective mode/provider metadata only; no fake success |
| Mode isolation | Six modes; global default; per-conversation sticky override; one-turn mode hint; atomic explicit mode switch + chat | No cross-conversation bleed; ordinary chat hint never persists; transaction commits both or neither |
| Intimacy | Interactive-only activation; no auto/global/background activation; app close/reopen reset; separate encrypted vault | App reopens Normal; raw Intimacy data invisible to standard modes; explicit re-entry restores history |
| Memory | Global, conversation, mode and character identity scopes; 7-day expiry; explicit promotion | Scope isolation; expired items excluded; permanent chat history unchanged; no unapproved promotion |
| Storage cleanup | Low-storage prompt; grouped candidates; preview token; explicit confirmation; Intimacy excluded | Zero delete before confirmation; only exact selected IDs deleted; token replay/mismatch/expiry rejected |
| Tasks | Core authority; task lifecycle; cancellation and unknown outcome | No success before correlated adapter result; no duplicate execution |
| Schedules | IANA timezone; recurrence; due recheck; duplicate/missed wake-up; approval at due time | Core decides due state and per-occurrence approval; Android wake-up cannot authorize work |
| Approvals | Authenticated actor; 10-minute default expiry; exact parameter binding; one-time consumption and replay | Wrong actor/expired/changed/replayed/consumed approval cannot dispatch |
| Idempotency | Same-ID replay and payload/operation/principal conflict; 30-day completed retention | One side effect; stable replay; conflict 409; pending records protected |
| Reliability/errors | 60-second deadline; max two retries after initial attempt; 503 refusal; 504 timeout; standard errors; diagnostic IDs | Exact status/envelope; same ID on retries; no blind mutation retry; redacted errors |
| Legacy compatibility | Actual caller fixtures; Core delegation; Bridge advisory only | Compatible payload/status semantics where required; Bridge cannot own effects |
| Android regression | Build and existing chat, voice, TTS, avatar, offline behaviour; target client path | Existing UI unchanged; client read timeout ≥65 sec; permissions handled without bypass |
| Security/privacy | Authenticated local client, approval checks, encrypted stores/keys, log scans, API key handling | No secret/plaintext Intimacy leakage; metadata-only audit; deny unauthorized actions |

## 4. Corrections to the earlier Antigravity test strategy

1. The previous proposal tested Core-process restart as a required Intimacy reset. Remove it as a Product Owner acceptance condition; only Android full app close/reopen reset is locked. Process restart may clear volatile grants as an implementation side effect.
2. The previous proposal treated `mode` in ordinary chat as a sticky override. Replace with a one-turn hint; persistent override changes only through explicit mode-switch action.
3. Replace provisional 30-second Android read timeout assumption with target ≥65 seconds, then verify actual client source. The Gateway logical deadline remains 60 seconds.
4. Replace old open status/retry/idempotency questions with final WRK-05E rules: 30-day completed mutation records, HTTP 409 idempotency conflict, 60-second deadline, maximum two retries after initial attempt, 503 refusal/unavailable and 504 timeout.
5. Replace old global/legacy mode ambiguity with six canonical tokens and Gateway-only legacy mappings.
6. Replace generic cleanup tests with the final request-bound, short-lived, one-time preview token and explicit-confirm process.
7. Add required `memory_items` scope migration alongside conversation history.
8. Remove any assumption that Bridge `approved_ready` is execution or that Bridge contains an executor.

## 5. Execution order and gates

**Stage 0 — Contract & source evidence**
- Cross-review WRK-05A–F reconciliation docs.
- Capture Core v3/Bridge v02 source snapshots and hashes, Android source path/base URL/timeout, without secrets/DB/private memory.
- Read-only schema audit and backup/hash manifest.

**Stage 1 — Tier 1**
- Implement isolated test helpers and run pure unit/contract tests.
- Exit: deterministic mode, memory, cleanup, approval, idempotency and error tests pass.

**Stage 2 — Tier 2**
- Run local ephemeral HTTP and concurrency tests.
- Exit: transport, CORS/OPTIONS, deadline/retry, errors and atomicity pass.

**Stage 3 — Tier 3**
- Run fixtures and backup-copy migration parity checks.
- Exit: legacy parity, schema mapping, integrity, hashes and rollback evidence pass.

**Stage 4 — WRK-06 security and transport**
- Complete authenticated local client, CSRF/Origin/Host, approval actor/expiry/replay, encryption/key lifecycle and API key storage.
- Exit: no open P0/P1 security defect; encrypted stores verified on target runtime.

**Stage 5 — Tier 4 live pilot**
- Only after separate Product Owner go/no-go approval and all preceding exits.
- Manual Termux start/stop only; Motorola live verification; mandatory teardown and redacted evidence.

## 6. Final disposition

**WRK-05F verification plan: COMPLETE at strategy level.** No tests have been executed by this reconciliation. Stage 0 source evidence, all test tiers, WRK-06 and live pilot remain pending. A 27/27 mocked pass from the historical G1 baseline is not sufficient to close any live integration gate.

No services, ports, databases, UI, APK, runtime code, deployment or live integration were changed or started.
