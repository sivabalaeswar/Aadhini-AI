# WRK-05 — Canonical Contract Baseline v1.0

**Status:** Product Owner decisions approved; canonical policy baseline established. Engineering freeze is conditional on evidence gates in Section 7. **Not implementation authorization.**
**Date:** 28 December 2026
**Coordinator:** Aadhini Organizer (ChatGPT)
**Repository:** `sivabalaeswar/Aadhini-AI`
**Coordination branch:** `coordination/wrk-05-contract-remediation`
**Supersedes:** `WRK-05_CANONICAL_CONTRACT_FREEZE_DRAFT_v0.2.md` as the decision baseline. v0.2 is retained as historical reconciliation evidence.

## 1. Purpose and authority

This document records the WRK-05 Product Owner decisions approved during the contract-clarification session and consolidates them into one canonical policy baseline. It continues the existing Aadhini OS architecture; it does not restart or redesign the project.

- **Android frontend:** UI, client request ID generation, runtime permissions and presentation of Core outcomes.
- **Gateway:** stateless validation, compatibility translation, correlation and routing. It does not own authoritative business policy, persistent memory, task records, approval decisions or SQLite state.
- **Aadhini Core:** sole authority for conversation mode resolution, memory policy/persistence, task and schedule records/lifecycle, approval verification, durable idempotency for authoritative mutations and authoritative operation outcomes.
- **AI providers:** model inference under Core orchestration.
- **Android/cloud adapters:** supported wake-up, notification and execution mechanisms under Core policy; Android runtime permission checks remain on Android.
- **AI Bridge:** advisory/legacy compatibility only; never authoritative storage, approval, scheduler or execution authority.

WRK-03 D-01–D-04 remain binding.

## 2. Canonical modes and conversation isolation

### 2.1 Canonical mode tokens

Exactly six canonical mode tokens are permitted in new APIs and database records:

| Display name | Canonical token |
|---|---|
| Normal | `normal` |
| Work | `work` |
| Task | `task` |
| Emotional | `emotional` |
| Guardian | `guardian` |
| Intimacy | `intimacy` |

Legacy compatibility mapping:
- `companion` maps to `normal` at the Gateway compatibility boundary.
- `bike`, `tv_kids`, `tv_entertainment`, `tv_work`, and `avita_work` are environment/context metadata, not modes.
- New APIs and database records use only the six canonical tokens. Gateway alone handles legacy client mapping.

### 2.2 Global default and sticky conversation override

- A global default exists and is initially `normal`.
- Each conversation may have its own independent sticky mode override.
- An unset conversation inherits the current global default.
- Explicitly selecting a mode through the mode-switch action updates that conversation's override and persists until explicitly changed.
- An ordinary chat request containing a `mode` field must not by itself modify the stored conversation override.
- Changing one conversation override never changes another conversation or the global default.
- Changing the global default affects only conversations without an override.

### 2.3 Intimacy activation and lifecycle

- `intimacy` cannot be selected as the global default.
- Intimacy activation requires an explicit user-initiated in-app action.
- Scheduler, background task, notification, boot flow, non-interactive trigger or AI auto-classifier must not activate Intimacy.
- Fully closing and reopening the Android app resets the active mode to `normal`; Intimacy must not auto-resume.
- A Core-process restart reset is **not** a requirement unless separately approved; do not infer it from the app lifecycle rule.
- Do not silently switch a conversation between Intimacy and non-Intimacy history. Scope/vault rules apply.

## 3. Memory, identity and migration

### 3.1 Ownership and logical scopes

Memory flow is **Android UI → Gateway → Core → encrypted storage**. Core alone reads/writes memory and enforces scope, retention, promotion, encryption and deletion.

Logical scopes:
1. Global Personal Memory.
2. Conversation Context and permanent chat history.
3. Mode-scoped memory partitions.
4. NiRa Character Identity containing distilled, approved traits only.

### 3.2 Retention and cleanup

- General/Normal temporary memory expires after 7 days and is excluded from retrieval after expiry.
- Expiry does not automatically delete data.
- Chat history remains permanent by default. Temporary-memory expiry/deletion must not delete or alter its source conversation history.
- Intimacy history and memory are permanent, isolated and encrypted.
- Low-storage cleanup is user-controlled: show grouped candidates, let the user select, preview exact targets/counts/estimated reclaimable bytes, then require explicit confirmation. Never auto-delete.
- Intimacy vault content is excluded from ordinary cleanup.
- Deleting Intimacy vault data requires a separate explicit user confirmation.
- Cross-scope promotion requires explicit approval before writing into the target scope.

### 3.3 Intimacy identity boundary

- Raw Intimacy history is stored in a separate encrypted vault and is not accessible to other modes.
- NiRa may propose only abstracted, non-verbatim personality/behaviour traits for main character identity.
- A proposed trait enters main character identity memory only after explicit user approval.
- Normal memory cleanup must never touch the Intimacy vault.

### 3.4 Non-destructive migration

- Existing Aadhini Core, NiRa Core, SQLite databases and memory records must never be overwritten directly.
- First perform a read-only audit of database paths, schemas, row counts, integrity and encryption status.
- Verified backups with SHA-256 hashes are mandatory before migration.
- Migration must be deterministic and tested on disposable backup copies.
- Legacy data must not be deleted immediately after migration. Cleanup requires successful migration verification and separate explicit Product Owner acceptance.
- Physical database layout, SQLCipher use, key derivation, Android Keystore integration and exact migration mapping remain subject to source/device evidence and WRK-06 security validation. The policy requires an isolated encrypted Intimacy vault; it does not claim that the current implementation already provides one.

## 4. Request identity, idempotency and reliability

### 4.1 Request ID rules

- Android generates a unique `request_id` for each logical request before sending it.
- The same ID is reused for every retry of that logical request.
- For authoritative mutation requests, `request_id` serves as both correlation ID and idempotency key.
- Gateway forwards the supplied ID unchanged and does not maintain authoritative idempotency storage.
- Gateway attempts to extract the ID before body validation/parsing where possible. If no usable ID is available, Gateway generates a temporary diagnostic correlation ID.
- Every error response includes a correlation ID. A temporary diagnostic ID is not an authoritative mutation idempotency key unless safely associated with a valid logical request.

### 4.2 Core idempotency rules

- Core owns durable idempotency records for authoritative mutations, including task creation, schedule changes, approvals and memory writes.
- Ordinary chat/read requests use request ID for correlation only unless the operation has a side effect.
- Same ID + same canonical payload: return the previous outcome without repeating the side effect.
- Same ID + different payload: reject as an idempotency conflict.
- Completed mutation idempotency records are retained for **30 days**.
- Pending task/approval operations must not expire while still pending. Cleanup must not affect active operations.
- Exact key namespace, payload canonicalization and internal record schema must be documented from implementation before coding; they must preserve the behaviours above.

### 4.3 Retry and deadline policy

- Automatic retry is allowed only for explicitly classified transient network/connection failures.
- Validation, authentication and permission failures are not retried.
- Mutation retries must reuse the same request ID.
- Overall end-to-end deadline: **60 seconds** for the logical request, covering lock wait and all upstream calls.
- Maximum automatic network retry attempts: **2** (no more than two retry attempts; the implementation must state clearly whether it counts total attempts separately).
- The remaining deadline budget is passed across upstream hops; it must not reset for each hop.
- Core unavailability returns an honest error, never a fabricated success.
- For unknown outcomes, recover status/result using the same request ID.
- Do not retry a mutation until Core idempotency protection is implemented and tested.

## 5. HTTP error contract

### 5.1 Standard error envelope

All versioned API errors use this standard envelope, with the actual request/correlation ID:

```json
{
  "ok": false,
  "request_id": "same-request-id",
  "error": {
    "code": "core_unavailable",
    "message": "Aadhini Core is temporarily unavailable.",
    "retryable": true
  }
}
```

### 5.2 Approved baseline HTTP status mapping

| HTTP status | Stable error code | Meaning |
|---:|---|---|
| 400 | `invalid_request` | Invalid request or schema |
| 401 | `authentication_failed` | Authentication failed |
| 403 | `permission_denied` | Caller lacks permission |
| 404 | `resource_not_found` | Requested resource does not exist |
| 409 | `idempotency_conflict` | Same request ID reused with a different payload |
| 429 | `rate_limited` | Rate limit exceeded |
| 500 | `internal_error` | Unexpected internal error |
| 503 | `core_unavailable` | Core unavailable |
| 504 | `upstream_timeout` | Upstream request timed out |

These are the approved baseline values and must not be silently renamed. The full catalogue, additional codes and precise mapping for every upstream/legacy edge case remain open for evidence-based clarification. Connection refusal/unavailability must be distinguished from an actual timeout where the transport permits it. `retryable` must reflect the approved retry policy, not merely the HTTP status.

## 6. Atomic mode switch and chat; legacy routes

### 6.1 Atomic mode-aware chat

- Explicit mode switch plus its associated chat is one logical atomic operation.
- Both succeed or the logical operation fails.
- If chat fails, the mode update is rolled back; no partial mode change remains.
- The same request ID covers the logical operation and its retries.
- Core owns transaction/atomicity and idempotency. Gateway must not implement database rollback.
- Retry must not duplicate the mode change or message.
- The implementation must expose a Core-supported operation or a formally agreed equivalent; no route name is invented by this document.

### 6.2 Legacy route policy

- New Android app uses canonical `/v1/*` APIs only.
- Existing legacy routes may remain temporarily for backward compatibility: `/chat`, `/discuss`, `/schedule`, `/approve`, `/scheduled`.
- Legacy routes must not bypass Core authority, security, validation or idempotency rules.
- Legacy task/schedule/approval effects must not be authoritative in AI Bridge; Gateway must delegate to Core or clearly reject/disable unsupported operations.
- Removal requires a separate explicit deprecation decision.
- Actual legacy caller fixtures and exact compatibility schemas must be captured before implementation changes.

## 7. Security baseline and evidence gates

### 7.1 Approved security baseline

- Android-to-Gateway access must authenticate the local client; loopback binding alone is not sufficient proof of caller identity.
- Sensitive Core storage must be encrypted at rest. Keys must be protected using Android Keystore or an appropriate secure key-management mechanism supported by the target runtime.
- Core verifies approval identity, expiry, one-time consumption and replay protection.
- API keys must not be hardcoded in the Android APK.
- Logs must exclude conversation text, passwords, API keys and other sensitive content; audit logs are metadata-only.
- Do not claim production readiness until encryption, key lifecycle, client authentication and approval controls are verified on the target device/runtime.

### 7.2 Evidence gates before engineering freeze

The following are evidence gates, not new Product Owner decisions:
1. Capture exact current Core v3 and Bridge v02 source paths/revisions and SHA-256 hashes without exposing secrets, database contents or private memory.
2. Reconcile exact Gateway/Core route, method, request/response schema and status/error matrix from source and real caller fixtures. Do not invent current endpoints.
3. Verify Android actual Gateway/client path, base URL, request ID generation and timeout configuration from source.
4. Reconcile Intimacy vault and complete memory scope migration, including both conversation history and memory items.
5. Verify local client authentication, CSRF/Origin/Host protections as applicable, approval actor identity/expiry/consumption/replay, encrypted storage, key management and API-key handling under WRK-06.
6. Implement and test Core durable idempotency, atomic mode-aware chat, end-to-end deadline and error mapping.
7. Execute four distinct test tiers: mocked tests; local ephemeral loopback HTTP/concurrency tests; fixture/disposable-copy migration tests; separately approved physical-device live pilot.
8. Maintain Android UI freeze. Respect manual Termux service operation: start only the service required for a named approved test, then stop it immediately.

Mocked tests must never be represented as live integration. Existing historical G1 mocked 27-test pass does not establish live Core/Bridge/Android integration.

## 8. Workstream disposition and remaining technical work

- **05A API contract:** documentation review accepted; update final API matrix against this baseline and source fixtures.
- **05B mode isolation:** design accepted in principle; update to include approved sticky override, activation rules and lifecycle; ensure migration covers memory items as well as conversation messages.
- **05C unified memory:** design accepted in principle; confirm current Core source/schema, encrypted vault implementation and device key support.
- **05D tasks/schedules/approvals:** documentation review accepted; source-backed Core API/lifecycle and adapter protocol remain to be verified.
- **05E reliability:** audit accepted; implement and test the approved idempotency, retry/deadline, error and atomicity requirements.
- **05F integration verification:** strategy accepted in principle; execute tiered tests only after source and security gates.

## 9. Explicit non-authorization

This v1.0 baseline records approved policy decisions. It does **not** authorize runtime source changes, database migrations, data deletion, port allocation, Termux service start, APK build, UI changes, live integration, deployment, merge or production rollout. Those actions require their own scoped work packages and verification gates. No tests are claimed as newly run by this document.

## 10. Next stage

WRK-05 now moves from Product Owner decision capture to **contract reconciliation and evidence closure**:
1. Update WRK-05A final API matrix and route/error contracts against this baseline.
2. Correct WRK-05B/05F reports where they conflict with the newly approved decisions.
3. Capture hash-verified Core v3/Bridge v02 source contracts and actual Android client transport evidence.
4. Complete WRK-06 security validation and WRK-05F test readiness.
5. Present the implementation work package for a separate approval gate.

**Organizer status:** Product Owner decision set approved (13/13). Policy baseline v1.0 recorded. Engineering freeze remains conditional on the evidence gates above; implementation is not yet authorized.
