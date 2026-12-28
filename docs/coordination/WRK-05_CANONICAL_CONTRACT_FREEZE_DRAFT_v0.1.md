# WRK-05 — Canonical Gateway/Core Contract Freeze (Draft v0.1)

**Status:** Organizer consolidation draft — NOT FROZEN / NOT IMPLEMENTATION AUTHORIZATION  
**Date:** 28 December 2026  
**Coordinator:** Aadhini Organizer (ChatGPT)  
**Engineering baseline:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`  
**Coordination branch:** `coordination/wrk-05-contract-remediation`

## 1. Purpose and authority

This document consolidates the six WRK-05 workstreams into one review surface. It preserves the existing Aadhini OS architecture and WRK-03 D-01–D-04. It does not restart or redesign the project.

Authority boundary:

- Android frontend presents UI and handles Android runtime permissions.
- Gateway is a stateless compatibility/translation adapter. It validates, correlates and routes requests; it does not own business policy, persistent memory, task records or SQLite.
- Aadhini Core is the authority for conversation mode resolution, memory policy and persistence, task/schedule/approval records and lifecycle, and authoritative execution outcomes.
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

WRK-03 D-01 through D-04 remain binding. D-04 requires Android runtime permission handling, Core approval verification authority, encrypted storage and metadata-only audit logging.

## 3. Consolidated target contract

### 3.1 Chat and conversation context

- Required user content: non-empty `message`.
- Request correlation: `request_id`.
- Conversation identity: `conversation_id`.
- Optional context metadata: requested mode, client and locale, subject to the final wire schema.
- Core resolves the effective mode from the global default and the conversation's independent override. Gateway must not infer or authoritatively switch effective mode.
- Core must receive the conversation identity and all context required by the frozen contract. Echoing an ID at Gateway alone is not conversation isolation.
- Core-reported effective mode is returned to the client. Exact field name and request/response schema remain pending WRK-05A final reconciliation.
- Legacy `POST /chat` compatibility must be retained during transition; exact fixture-level compatibility remains a test requirement.

### 3.2 Mode isolation

- Canonical mode set is exactly Normal, Work, Task, Emotional, Guardian and Intimacy.
- Global default applies only to conversations without an override.
- Per-conversation override changes only that conversation.
- Intimacy is not a valid global default and must not be activated by background/non-interactive triggers or classifier heuristics. This restriction is an Antigravity proposal pending Product Owner confirmation; it is not yet treated as a locked decision.
- Intimacy session lifecycle is reset on Android app fully closed/reopened. A Core-process restart reset is not a locked requirement and must not be added without Product Owner decision.
- Whether an explicit mode supplied on a chat request is a one-turn hint or a sticky conversation override must be frozen before implementation.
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
- Cross-scope promotion requires an explicit user approval before writing to the target scope.
- Low-storage cleanup is user-controlled: grouped candidates, selection, preview of exact targets/counts/estimated reclaimable bytes, then explicit confirmation. No automatic deletion. Intimacy is excluded by default.
- Gemini's WRK-05C specification proposes separate encrypted main and Intimacy databases and SQLCipher/key details. These are proposals, not verified current implementation or locked physical-storage architecture. Do not migrate/merge databases until a separately approved migration plan and WRK-06 encryption/key validation exist.
- Proposed memory/storage route names and schemas in WRK-05C are not frozen yet. WRK-05A must incorporate the approved API matrix without inventing existing Core endpoints.

### 3.4 Tasks, schedules and approvals

- Core is the single authority for task/schedule/approval records, lifecycle, policy and verification.
- A plan, queued item, wake-up, notification, approval-pending or approved-ready state is not execution success.
- Core dispatches only eligible operations to a supported adapter after current policy and approval checks.
- Android separately checks runtime permissions and reports correlated execution outcomes.
- Only a Core-recorded, correlated adapter result can support a `succeeded` outcome.
- Bridge legacy routes may remain only as a compatibility facade that delegates to Core or as clearly non-authoritative/disabled routes. Bridge-owned state must not be treated as authoritative.
- Exact Core route names, payloads, lifecycle enum strings, approval actor proof, expiry/consumption/replay protocol and adapter transport remain unresolved until WRK-05A/05D/05E and WRK-06 reconciliation.

### 3.5 Gateway reliability and errors

- Validate request shape, type, size and supported metadata before routing.
- Track and propagate request identity according to the final contract.
- Apply bounded timeouts and retry only where the operation is demonstrably safe/idempotent.
- Protect mutations from duplicate effects; same ID with conflicting payload must have an explicit conflict outcome.
- Return a stable, safe error envelope for versioned routes and preserve documented legacy compatibility where required.
- Distinguish validation, Core unavailable, timeout, malformed upstream response and internal failure.
- Never fabricate a successful Core/adapter result.
- Exact timeout values, retry counts/backoff, idempotency retention/replay and conflict status are pending WRK-05E and must not be guessed.

## 4. Evidence baseline and workstream review

| Workstream | Current evidence | Organizer disposition |
|---|---|---|
| WRK-05A — API contract | Codex docs-only contract and route/error matrix on `wrk-05a-contract-reconciliation`; latest reported commit `45b7212725ca3530d55cc2de1a81fba7ee2d665f`. | Documentation review accepted. Final field/route reconciliation still required; no implementation approval. |
| WRK-05B — mode isolation | Antigravity design/audit report on `docs/wrk-05b-05f-final-reports` @ `aefe850f47d67e2b823e52cbdebbacf554847e21`. | Accepted in principle with corrections: do not elevate Core restart reset to locked rule; resolve missing memory_items migration scope; reconcile Intimacy physical storage with WRK-05C/WRK-06; clarify per-request mode hint versus sticky override. |
| WRK-05C — unified memory | Gemini updated final design-only specification reviewed in conversation. | Design accepted in principle. Current Core source/schema, encryption/key availability, mode enum and conversation_id support remain unverified blockers. |
| WRK-05D — tasks/schedules/approvals | Codex docs-only specification in the WRK-05A branch. | Documentation review accepted. Exact Core APIs, approval proof/expiry/replay, adapter protocol and Bridge delegation remain unresolved. |
| WRK-05E — reliability | Initial read-only audit comment received on issue #9 (2026-12-28); findings cover status mapping, request-ID propagation, legacy validation, missing deduplication/retry policy, per-hop timeout semantics and mode-switch partial effects. No source changes/tests/services. | Preliminary audit accepted as evidence only. Codex independent review and final reliability matrix are still required; no exact timeout/retry/idempotency/error contract may be frozen yet. |
| WRK-05F — integration verification | Antigravity strategy on `docs/wrk-05b-05f-final-reports` @ `aefe850f47d67e2b823e52cbdebbacf554847e21`. | Accepted in principle with corrections: Core restart reset is not locked; verify the proposed 30s Android read timeout against actual client config; mode-token tests depend on WRK-05A freeze. |

## 5. Cross-workstream conflicts and unresolved decisions

1. **Mode request semantics:** WRK-05B makes a supplied mode sticky; WRK-05A leaves field/alias policy unresolved. Decide whether mode is a persistent conversation override operation, a one-turn hint, or separate explicit operation(s).
2. **Intimacy activation and lifecycle:** confirm whether global Intimacy is prohibited and whether non-interactive activation is prohibited. Only app close/reopen reset is currently locked; Core restart reset is not.
3. **Intimacy storage boundary:** WRK-05C proposes a separate encrypted database; WRK-05B migration leaves legacy `nira.db` untouched. Need one migration/physical-boundary plan coordinated with WRK-06.
4. **Memory schema completeness:** WRK-05B migration describes conversation scoping for `conversation_messages` but does not fully specify corresponding `memory_items` scope migration. Reconcile with WRK-05C schema.
5. **Canonical mode tokens and legacy aliases:** current Gateway accepts ten legacy tokens and rejects Normal/Intimacy. Freeze exact lowercase wire tokens and migration behavior; do not silently infer alias mappings.
6. **Reliability:** WRK-05E has supplied a preliminary read-only audit, not a final contract. Exact error-code/status mapping, request-ID propagation, total deadline versus per-hop timeouts, retry classes/backoff, idempotency key ownership/retention, duplicate replay/conflict behaviour and legacy-route validation remain open. Codex independent review is still required.
7. **Current source evidence:** hash-verified Core v3 route/persistence source and Bridge task/scheduler/approval source snapshot are incomplete. Repository documents must distinguish audit-recorded findings from verified current source.
8. **Android integration:** current app client path, Gateway base URL and actual timeout configuration need source evidence before live integration.
9. **Security:** authentication/authorization, CSRF/Origin/Host, approval actor identity, replay/expiry, SQLCipher/Keystore and key lifecycle belong to WRK-06. No live pilot before those gates.

## 6. Verification gates

1. **Contract gate:** all six workstreams reconciled; exact route/method/schema/status/error matrix; all conflicts resolved or explicitly marked as Product Owner decisions.
2. **Source-evidence gate:** current Core/Bridge source paths and SHA-256 manifest; no secrets, DB contents or private memory inspected.
3. **Mocked tests:** request validation, mode resolution, memory scope/expiry/promotion/cleanup, task lifecycle, idempotency/retries/errors.
4. **Local HTTP tests:** ephemeral loopback port and stubs; no fixed Termux ports or background services.
5. **Fixture/migration tests:** disposable copies only; no real database mutation.
6. **Security gate:** WRK-06 controls and encrypted storage/key handling validated.
7. **Live device pilot:** separately approved, manual Termux service start for a named test, then immediate shutdown; physical Android regression. Mocked tests must never be reported as live integration.
8. **Product Owner acceptance:** explicit sign-off before merge/deploy or consequential changes.

## 7. Explicit non-authorization

This draft authorizes no runtime source changes, database migrations, deletion, port allocation, service start, APK build, UI changes, live integration, deployment or merge. It does not claim tests have passed. Existing UI remains frozen. Termux services remain manually started only for a specific approved test and shut down immediately after.

## 8. Next required inputs

- WRK-05E Codex independent review and final reliability reconciliation, including a request/error/retry/idempotency matrix.
- Corrected WRK-05B and WRK-05F reports addressing the review findings above.
- WRK-05A final API matrix update incorporating approved WRK-05B/C/D/E wire decisions.
- Hash-verified current Core v3 and Bridge v02 source-contract capture, without secrets or database/private memory inspection.

**Organizer recommendation:** keep this document as a consolidation draft until those inputs are reconciled. Then publish v1.0 for Product Owner review. Only after explicit acceptance should a separate implementation work package be opened.
