# WRK-05D — Final Core-Owned Task, Schedule & Approval Contract v1.0

**Authority:** Organizer final decisions under Product Owner authorization.
**Status:** Ownership, target API, lifecycle and approval semantics finalized; current Core route/schema and adapter implementation remain evidence-gated.
**Baseline:** [WRK-05 Canonical Contract Baseline v1.0](WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md)
**Source design reviewed:** Codex WRK-05D specification at `wrk-05a-contract-reconciliation`, documentation-only.

## 1. Ownership — binding

- Core owns task records, task lifecycle, schedule definitions, scheduling decisions, approval requests/decisions/verification, durable idempotency and authoritative results.
- Gateway validates/translates/routes only; no task DB, no approval decisions and no capability execution.
- Bridge is advisory/legacy compatibility only; it cannot create authoritative task/schedule/approval state, verify approval, dispatch a capability or report execution success.
- Android owns OS runtime permission prompts/checks and implements only allowlisted platform adapters under Core policy.
- A model plan, queued state, notification, wake-up, approval-ready state or dispatch acknowledgement is never `succeeded`.

## 2. Target API surface

The following are adopted as target Gateway/Core routes. They are **not claims of existing Core implementation**; current Core v3 routes and schemas must be captured/hash-verified first.

| Method | Target path | Purpose |
|---|---|---|
| POST | `/v1/tasks` | Create a Core-owned task |
| GET | `/v1/tasks/{task_id}` | Read authoritative task state |
| PATCH | `/v1/tasks/{task_id}` | Update permitted task metadata/parameters before execution |
| POST | `/v1/tasks/{task_id}/cancel` | Request cancellation |
| POST | `/v1/schedules` | Create a schedule definition |
| GET | `/v1/schedules/{schedule_id}` | Read schedule state |
| PATCH | `/v1/schedules/{schedule_id}` | Update permitted schedule details |
| POST | `/v1/schedules/{schedule_id}/cancel` | Cancel schedule |
| GET | `/v1/approvals` | List approvals awaiting the authenticated owner |
| POST | `/v1/approvals/{approval_id}/decision` | Approve or reject exact pending operation |

No public route exposes arbitrary shell execution. Core→Android adapter dispatch/results use a separately authenticated internal adapter interface, not the user-facing task API.

## 3. Task lifecycle

Canonical task state model:

`created → pending_approval → approved → queued → executing → succeeded`

Allowed terminal/alternative outcomes:
- `rejected`
- `cancelled`
- `expired`
- `failed`
- `permission_denied`
- `unknown_outcome` (when execution outcome cannot be confirmed)

Rules:
- Core validates the task and classifies risk/policy before dispatch.
- If approval is required, Core stores `pending_approval`; no dispatch occurs yet.
- Approval may move the task to `approved`; that is not execution success.
- Core dispatches only after current policy, approval validity and adapter eligibility are rechecked.
- Core marks `succeeded` only after a correlated Android adapter result confirms completion.
- If a timeout occurs after dispatch with no authoritative result, report `unknown_outcome`, never success. Query/retry with the same request ID and execution ID to recover.
- Cancellation is accepted only while the task is in a cancellable state; Core serializes cancellation against dispatch to avoid races.

## 4. Schedule lifecycle and time semantics

- Core owns schedule definition, timezone, due-time evaluation, next-run calculation, cancellation, recurrence and generated task instances.
- Schedule creation requires an explicit IANA timezone identifier; do not infer timezone from device locale.
- Android/cloud may deliver a wake-up or notification. A wake-up is merely a prompt for Core to reevaluate; Core rechecks due state and current policy before dispatch.
- On each due occurrence, Core creates/loads a distinct task instance and evaluates approval policy at the due boundary.
- If approval is required, Core requests approval at due time; scheduled work does not execute until the current occurrence is explicitly approved.
- An approval for one occurrence cannot authorize a later recurring occurrence.
- Timezone/clock changes cause Core to recalculate future occurrences under the saved IANA timezone; already completed instances remain unchanged.

## 5. Approval protocol

- Core creates and stores the authoritative approval record.
- The approval is bound to one authenticated actor, task/schedule occurrence, operation type, canonical parameter hash, conversation/mode context where relevant, and one request ID.
- Default approval validity is **10 minutes** from issuance. Core may use a shorter policy-defined expiry for sensitive actions; it must never extend an expired approval silently.
- Approve/reject action requires authenticated owner identity. A caller-supplied actor string is not proof of identity.
- Decision is single-use. On dispatch, Core atomically marks the approval consumed; another operation cannot reuse it.
- Expired, rejected, mismatched, modified, replayed or already-consumed approvals cannot authorize execution.
- Changing any action parameter after approval invalidates the approval and requires a new approval record.
- Repeated same-`request_id` same-payload decision returns its prior result without repeating execution; same ID different payload returns 409 `idempotency_conflict`.
- The approval expiry and consumption checks are enforced by Core at the actual dispatch boundary, not only when the user taps Approve.

## 6. Android execution adapter contract

- Core dispatches a scoped, allowlisted operation with `request_id`, `task_id`, `execution_id`, operation identifier, expiry/deadline and only the parameters needed by the adapter.
- Android rechecks current OS runtime permissions immediately before the protected action.
- Android returns a correlated result: `request_id`, `task_id`, `execution_id`, adapter identity/version, outcome, safe result code and timestamp.
- Core verifies correlation and records the authoritative result.
- Duplicate dispatch with the same execution identity must not repeat an irreversible action; adapter-level dedupe is required where supported.
- Core retains the final say on success/failure. An Android UI toast, model answer or Bridge response is not authoritative proof.
- Android permission granted does not replace Core approval; Core approval does not grant OS permission.

## 7. Request identity, retry and storage

- Android generates one high-entropy `request_id` per logical mutation and reuses it on retry.
- Core stores durable idempotency records: same ID + same canonical payload returns prior outcome; same ID + different payload is 409 conflict.
- Completed mutation records are retained 30 days. Pending approval/task records remain until a terminal state; retention begins after terminal completion.
- Mutating task, schedule and approval operations are not blindly retried. Retry only with same request ID after Core idempotency is implemented and verified.
- Persisted task/schedule/approval data is encrypted at rest; audit logs contain metadata only.
- Idempotency, operation state and approval consumption must be committed transactionally so retries cannot duplicate dispatch.

## 8. Legacy Bridge compatibility

- Existing `/discuss`, `/schedule`, `/scheduled`, and `/approve` route identities may temporarily remain as compatibility shims.
- Their authoritative data/decisions must be created/read/resolved by Core.
- Bridge may supply a plan or advisory summary only; its `awaiting_approval` or `approved_ready` state is not Core approval and cannot trigger execution.
- If a legacy request cannot be safely delegated to Core while preserving its caller contract, reject it truthfully; do not continue an authoritative Bridge-only path.
- Remove legacy routes only through a separate deprecation decision.

## 9. Metadata-only audit minimum

Core audit metadata may include opaque task/schedule/approval/request/execution IDs, event type, timestamp, authenticated actor identifier/category, component/adapter identifier, prior/new state, safe result code and policy version. It must not include message text, secrets, full action parameters, private memory or approval content.

## 10. Required tests

1. Task creation, update, cancellation and idempotency replay/conflict.
2. Approval required/not required; approval pending not dispatched.
3. Wrong actor, expired, mismatched parameter hash, rejected, replayed and consumed approval denied.
4. Same approval cannot authorize changed task parameters or next recurring occurrence.
5. Approval consumed atomically at dispatch; concurrent duplicate decisions do not double execute.
6. Schedule due/not-due, timezone and recurrence, duplicate/missed wake-up, cancellation before due.
7. Android permission granted/denied/revoked independently from Core approval.
8. Adapter duplicate dispatch, success/failure/timeout and unknown-outcome recovery.
9. No success before correlated executor result.
10. Bridge compatibility cannot mutate Core state or claim success.
11. Metadata-only audit and encrypted persistence.
12. Same request ID + payload replay is stable; same ID + different payload returns 409.

## 11. Final disposition

**WRK-05D target policy/API/lifecycle: COMPLETE at design level.** The target routes and 10-minute default approval lifetime are Organizer decisions under the user's broad authorization. Current Core v3 route availability, source revision, schema, authenticated actor proof, adapter wiring, key lifecycle and security tests remain evidence-gated.

No runtime code, database, service, port or live execution was changed or run.
