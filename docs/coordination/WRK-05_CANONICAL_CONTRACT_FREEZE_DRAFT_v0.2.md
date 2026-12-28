# WRK-05 — Canonical Contract Freeze Draft v0.2

**Status:** Organizer reconciliation draft — NOT FROZEN / NOT IMPLEMENTATION AUTHORIZATION  
**Date:** 28 December 2026  
**Coordinator:** Aadhini Organizer (ChatGPT)  
**Engineering baseline:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`  
**Coordination branch:** `coordination/wrk-05-contract-remediation`  
**Supersedes for review:** [Draft v0.1](WRK-05_CANONICAL_CONTRACT_FREEZE_DRAFT_v0.1.md)

## 1. Purpose and authority

This version reconciles the available WRK-05A–F design and audit evidence, including the Codex independent WRK-05E review. It preserves the existing Aadhini OS architecture and WRK-03 D-01–D-04. It does not restart or redesign the project.

Authority boundary remains unchanged:

- Android frontend presents UI and handles Android runtime permissions.
- Gateway is a stateless compatibility/translation adapter. It validates, correlates and routes requests; it does not own business policy, persistent memory, task records or SQLite.
- Aadhini Core owns conversation mode resolution, memory policy and persistence, task/schedule/approval records and lifecycle, approval verification, durable idempotency for authoritative mutations, and authoritative execution outcomes.
- AI providers generate model output under Core orchestration.
- Android/cloud adapters may provide wake-up, notification and supported execution mechanisms under Core policy.
- AI Bridge is advisory/compatibility only; it is not authoritative storage, approval authority, scheduler authority or execution authority.

## 2. Binding decisions carried forward

1. Gateway translates; Core owns authoritative state and policy.
2. Six modes: Normal, Work, Task, Emotional, Guardian and Intimacy. Global default plus independent per-conversation override; an unset conversation inherits the current global default. Changing one conversation must not affect another. App fully closed/reopened resets active mode to Normal/General Chat and must not auto-resume Intimacy.
3. Memory path: UI → Gateway → Core → Storage. Core owns memory. Logical scopes include Global Personal Memory and Conversation Context, with mode isolation and explicit cross-scope promotion. General/Normal temporary memory expires after 7 days; chat history remains permanent by default. Expiring temporary memory must not delete source chat history. Intimacy history is permanent, isolated/encrypted, excluded from ordinary cleanup by default, and may contribute only approved abstracted traits to NiRa character identity. Cleanup is user-selected, previewed and explicitly confirmed; never automatic.
4. Core owns task records, lifecycle, schedule definitions and approval policy/verification. Android provides runtime permission handling and supported wake-up/execution adapters. Bridge is advisory only.
5. Gateway reliability requires validation, request-ID tracking, controlled timeout/retry, a standard response/error format, duplicate protection, and honest upstream-unavailable errors. Never blindly retry non-idempotent task/approval writes without idempotency protection.
6. Full end-to-end verification is required. Mocked, local HTTP, fixture/migration and physical-device/live evidence must be reported as distinct tiers. Live pilot/deployment remains blocked until separate gates and owner approval.
7. **Product Owner decision recorded for v0.2:** one `request_id` serves both as the end-to-end correlation identifier and the idempotency key for authoritative mutations. Core owns durable idempotency records; Gateway forwards the same stable identifier and does not maintain authoritative idempotency state. This does not yet freeze caller-versus-Gateway ID generation, key scope, retention, payload canonicalization, replay response format, or conflict HTTP status.

WRK-03 D-01 through D-04 remain binding. D-04 requires Android runtime permission handling, Core approval verification authority, encrypted storage and metadata-only audit logging.

## 3. Consolidated target contract

### 3.1 Chat and conversation context

- Required user content: non-empty `message`.
- Request correlation/idempotency identity: `request_id`, subject to the constraints in Section 3.5.
- Conversation identity: `conversation_id`.
- Optional context metadata: requested mode, client and locale, subject to the final wire schema.
- Core resolves effective mode from the global default and the conversation's independent override. Gateway must not infer or authoritatively switch effective mode.
- Core must receive conversation identity and all context required by the frozen contract. Echoing an ID at Gateway alone is not conversation isolation.
- Core-reported effective mode is returned to the client. Exact field name and request/response schema remain pending final WRK-05A reconciliation.
- Legacy `POST /chat` compatibility must be retained during transition; exact fixture-level compatibility remains a test requirement.

### 3.2 Mode isolation

- Canonical mode set is exactly Normal, Work, Task, Emotional, Guardian and Intimacy. Exact lowercase wire tokens and legacy alias migration must be frozen in WRK-05A.
- Global default applies only to conversations without an override.
- Per-conversation override changes only that conversation.
- Antigravity proposes that Intimacy cannot be the global default and cannot be activated by background/non-interactive triggers or classifier heuristics. This remains a Product Owner decision, not a locked rule.
- Intimacy session lifecycle is reset on Android app fully closed/reopened. A Core-process restart reset is not a locked requirement and must not be added without Product Owner decision.
- Whether a mode supplied on a chat request is a one-turn hint or a sticky conversation override remains unresolved and must be frozen before implementation.
- Do not switch a conversation between isolated Intimacy and non-Intimacy history without an approved storage/scope policy.

### 3.3 Unified memory and storage

Logical scopes:

1. Global Personal Memory.
2. Conversation Context / permanent chat history.
3. Mode-scoped memory partitions.
4. NiRa Character Identity (distilled, approved traits only).

- Core alone reads/writes memory and enforces scope, expiry, promotion, encryption and deletion.
- General/Normal temporary memory has a 7-day expiry. Expired items are excluded from retrieval but are not automatically deleted.
- Chat history remains permanent by default and is not altered by temporary-memory expiry.
- Intimacy history/memory is permanent and isolated/encrypted. Raw Intimacy content is not exposed to other modes.
- Cross-scope promotion requires explicit user approval before writing to the target scope.
- Low-storage cleanup is user-controlled: grouped candidates, selection, preview of exact targets/counts/estimated reclaimable bytes, then explicit confirmation. No automatic deletion. Intimacy is excluded by default.
- WRK-05C proposes separate encrypted main and Intimacy databases and SQLCipher/key details. These are proposals, not verified current implementation or locked physical-storage architecture. Do not migrate/merge databases until a separately approved migration plan and WRK-06 encryption/key validation exist.
- WRK-05B's migration proposal must include conversation/scope treatment for both conversation history and memory items; its currently described `conversation_messages` migration alone is incomplete.
- Proposed memory/storage route names and schemas in WRK-05C are not frozen. WRK-05A must incorporate an approved API matrix without inventing existing Core endpoints.

### 3.4 Tasks, schedules and approvals

- Core is the single authority for task/schedule/approval records, lifecycle, policy and verification.
- A plan, queued item, wake-up, notification, approval-pending or approved-ready state is not execution success.
- Core dispatches only eligible operations to a supported adapter after current policy and approval checks.
- Android separately checks runtime permissions and reports correlated execution outcomes.
- Only a Core-recorded, correlated adapter result can support a `succeeded` outcome.
- Bridge legacy routes may remain only as a compatibility facade that delegates to Core or as clearly non-authoritative/disabled routes. Bridge-owned state must not be treated as authoritative.
- Exact Core route names, payloads, lifecycle enum strings, approval actor proof, expiry/consumption/replay protocol and adapter transport remain unresolved.

### 3.5 Gateway reliability, correlation and idempotency

**Locked decisions**

- Validate request shape, type, size and supported metadata before routing.
- Track and propagate request identity. The same `request_id` is the correlation identifier and idempotency key for authoritative mutations.
- Core owns durable idempotency state for authoritative mutations. Gateway passes through the stable ID and must not become a second authoritative idempotency store.
- Duplicate protection is required. A same-ID/same-payload replay must not repeat the mutation; a same-ID/different-payload reuse must not be accepted as the original operation.
- Do not automatically retry non-idempotent task, schedule, approval or mode mutations until Core idempotency protection is in place.
- Return a stable, safe error envelope for versioned routes and preserve documented legacy compatibility where required.
- Report upstream unavailability honestly; never fabricate a successful Core/adapter result.

**Evidence from WRK-05E Codex independent review**

The seven preliminary findings were checked against the G1 baseline: six were verified; legacy-route validation was partially verified because the HTTP handler applies a global body-size cap while the dispatcher does not apply route-specific JSON/schema validation. The review was read-only; no tests or services were run.

- Transport currently maps `URLError`, `TimeoutError` and `OSError` to 504, so connection refusal and timeout are not distinguished.
- `safe_error` selects body codes primarily by HTTP status; unknown 404 falls back to `internal_error` while HTTP 404 is retained.
- `request_id` is assigned only after successful validation, is absent on earlier validation errors, and is not forwarded to Core.
- Legacy POST routes forward raw bodies without endpoint-schema validation; the HTTP handler still enforces a global size limit.
- Request IDs are not stored or checked; each dispatcher operation makes one transport attempt and no retry loop exists.
- The 25-second timeout is per `urlopen` operation; no shared deadline covers lock wait and sequential mode/chat hops.
- Mode switch followed by chat can leave a partial effect if Core commits the switch and the later chat call fails; Gateway has no rollback.

**Proposed target behavior — not fully frozen**

- Propagate one stable request ID through Gateway and Core, and include it in responses/errors whenever it can be safely extracted. Malformed JSON or an invalid ID may have null correlation.
- Core stores a durable idempotency record bound to the operation and canonical payload. Same key + same payload returns the agreed prior outcome without repeating the side effect. Same key + different payload is rejected. Exact storage schema, key scope, canonicalization, retention and replay/conflict response remain unresolved.
- Distinguish connection refusal/unavailability from actual timeout using the existing 503/504 concepts. Exact mappings for all Core/Bridge statuses and body codes remain unresolved.
- Keep strict versioned validation. Define route-specific legacy compatibility checks from actual caller fixtures; do not silently impose a new schema on legacy callers.
- Establish one end-to-end deadline covering lock wait and every upstream hop; pass only remaining budget to subsequent hops. Numerical budgets are not established.
- Keep retries disabled for mutations until Core idempotency exists. Classify read-only operations individually; GET alone does not prove an upstream operation is side-effect free. Retry only explicitly approved safe operations within the remaining deadline.
- Replace mode-switch/chat's two-call partial-effect window with an atomic Core operation if supported, or a separately agreed truthful compensation/result strategy. Do not invent a route.
- Preserve caller-visible compatibility for `/chat`, `/schedule`, `/scheduled` and `/approve` while making task/schedule/approval effects Core-authoritative. Exact fixtures and delegation mapping remain unresolved.

### 3.6 Integration verification

Use four distinct tiers:

1. Mocked unit/contract tests with no sockets.
2. Local loopback HTTP/concurrency tests using ephemeral `127.0.0.1:0` and stub Core/Bridge/provider services.
3. Fixture and non-destructive migration tests against disposable backup copies.
4. Separately approved live loopback + physical Motorola Edge 60 Pro pilot after contract, source, security and regression gates.

Tests must cover chat, six modes and isolation, global inheritance, app close/reopen reset, memory scope/expiry/promotion/cleanup, Core-owned tasks/schedules/approvals, request ID propagation/idempotency/replay/conflict, deadlines/retry, error mapping, legacy fixtures, Android transport/permissions and security. Mocked tests must never be described as live integration. Respect the manual Termux service rule: start only a service required for a named approved test, then shut it down immediately.

## 4. Workstream review disposition

| Workstream | Evidence | Organizer disposition |
|---|---|---|
| WRK-05A — API contract | Codex docs-only contract and route/error matrix; branch `wrk-05a-contract-reconciliation`, latest verified commit `45b7212725ca3530d55cc2de1a81fba7ee2d665f`. | Documentation review accepted. Final field/route reconciliation still required. |
| WRK-05B — mode isolation | Antigravity design/audit report, branch `docs/wrk-05b-05f-final-reports` @ `aefe850f47d67e2b823e52cbdebbacf554847e21`. | Accepted in principle with corrections: Core restart reset not locked; include memory_items migration; reconcile Intimacy physical storage with WRK-05C/06; clarify one-turn hint vs sticky override. |
| WRK-05C — unified memory | Gemini updated final design-only specification reviewed in conversation. | Design accepted in principle. Core schema/source, encryption/key availability, mode enum and conversation_id support remain unverified blockers. |
| WRK-05D — tasks/schedules/approvals | Codex docs-only specification on WRK-05A branch. | Documentation review accepted. Exact Core APIs, approval proof/expiry/replay, adapter protocol and Bridge delegation remain unresolved. |
| WRK-05E — reliability | Codex independent read-only review uploaded as `Codex result.txt`; full report reviewed. | Audit accepted. Seven preliminary findings: six verified, one partially verified. Reliability target recorded above; nine Product Owner/technical decisions remain open. No tests/services run. |
| WRK-05F — integration verification | Antigravity strategy, same branch/commit as WRK-05B. | Accepted in principle with corrections: Core restart reset not locked; verify proposed Android read timeout against actual client source; mode tokens depend on WRK-05A freeze. |

## 5. Remaining Product Owner / evidence decisions

The following are still open and must not be guessed:

1. Whether Intimacy is prohibited as global default and from all non-interactive activation sources.
2. Whether a supplied mode is a one-turn hint or sticky per-conversation override; exact mode-change API semantics.
3. Exact canonical lowercase mode tokens and legacy alias mapping, including `companion` and device/environment tokens.
4. Idempotency key scope (global, per user/client, or per operation), caller-generated versus Gateway-generated ID for mutations, canonical payload hashing, retention, and replay/conflict response details.
5. Total deadline and per-hop budget values; which exact operations may retry and under which transient failures.
6. Complete HTTP status and stable body-code mapping, including 404, connection refusal, timeout, Core 4xx/5xx and Bridge failures.
7. Correlation behavior for recoverable IDs on validation errors and errors before parsing.
8. Atomic mode-aware chat support or an agreed compensation strategy.
9. Authoritative legacy `/chat`, `/schedule`, `/scheduled`, `/approve` fixtures and Core delegation mapping.
10. WRK-05B Intimacy lifecycle/storage reconciliation with WRK-05C and WRK-06; include complete memory_items scope migration.
11. Exact Core v3 and Bridge v02 source revisions/hashes and route schemas; those runtime source bytes are not present in the repository baseline.
12. Android actual Gateway/client path, base URL and timeout configuration; verify the proposed 30-second read timeout from source rather than assuming it.
13. WRK-06 authentication/authorization, CSRF/Origin/Host, approval actor identity, replay/expiry, SQLCipher/Keystore and key lifecycle.

## 6. Verification gates

1. **Contract gate:** all six workstreams reconciled; exact route/method/schema/status/error matrix; all conflicts resolved or explicitly left as Product Owner decisions.
2. **Source-evidence gate:** current Core/Bridge source paths and SHA-256 manifest; no secrets, DB contents or private memory inspected.
3. **Mocked tests:** validation, mode resolution, memory scope/expiry/promotion/cleanup, task lifecycle, idempotency/retries/errors.
4. **Local HTTP tests:** ephemeral loopback port and stubs; no fixed Termux ports or background services.
5. **Fixture/migration tests:** disposable copies only; no real database mutation.
6. **Security gate:** WRK-06 controls and encrypted storage/key handling validated.
7. **Live device pilot:** separately approved, manual Termux service start for a named test, then immediate shutdown; physical Android regression. Mocked tests must never be reported as live evidence.
8. **Product Owner acceptance:** explicit sign-off before merge/deploy or consequential changes.

## 7. Explicit non-authorization

This draft authorizes no runtime source changes, database migrations, deletion, port allocation, service start, APK build, UI changes, live integration, deployment or merge. It does not claim tests have passed. Existing UI remains frozen. Termux services remain manually started only for a specific approved test and shut down immediately after.

## 8. Next required inputs

- WRK-05A final API matrix update incorporating approved WRK-05B/C/D/E wire decisions.
- Corrected WRK-05B and WRK-05F reports addressing the review findings above.
- Hash-verified current Core v3 and Bridge v02 source-contract capture, without secrets or database/private memory inspection.
- Product Owner resolution of the remaining items in Section 5.
- Only after those inputs: publish a candidate v1.0 freeze for explicit Product Owner acceptance. Implementation remains a separate work package.

**Organizer recommendation:** retain v0.2 as a reconciliation draft. The approved request_id dual-use decision is recorded, but the contract is not frozen and no implementation is authorized.
