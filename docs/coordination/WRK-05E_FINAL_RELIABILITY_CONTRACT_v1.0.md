# WRK-05E — Final Gateway Reliability Contract v1.0

**Authority:** Organizer final reconciliation under Product Owner authorization.
**Status:** Reliability policy finalized; implementation and evidence tests pending.
**Baseline:** [WRK-05 Canonical Contract Baseline v1.0](WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md)
**API matrix:** [WRK-05A Final API Contract Reconciliation v1.0](WRK-05A_FINAL_API_CONTRACT_RECONCILIATION_v1.0.md)
**Independent review:** Codex `WRK-05E Independent Gateway Reliability Review` (seven preliminary findings: six verified, one partially verified; no tests/services run).

## 1. Existing G1 defects accepted as verified

1. Connection refusal and timeout are both converted to 504 in the current transport helper.
2. Error-code selection relies mainly on HTTP status; a 404 can retain HTTP 404 but incorrectly emit `internal_error`.
3. Request IDs are assigned after successful validation, absent on earlier errors and not forwarded to Core.
4. Legacy dispatcher routes lack route-specific JSON/schema validation; HTTP handler still enforces a global body-size cap.
5. No durable duplicate-request record, replay or payload-conflict protection exists.
6. Timeout is per upstream `urlopen` call (25 seconds in audited G1), not a shared deadline covering lock wait and sequential hops.
7. Mode switch followed by chat can leave partial state if Core commits the switch and chat subsequently fails.

These are observations at Gateway baseline commit `c8180219c06ac41158e17f4b9d681e45fd4ec25d`, not claims about the current unhash-verified Termux Core.

## 2. Request ID and idempotency — final

- Android generates a cryptographically random unique `request_id` before each logical request.
- ID is reused unchanged for all retries of that logical request.
- For authoritative mutations it is both correlation ID and idempotency key.
- Core owns durable idempotency records. Gateway forwards ID unchanged and holds no authoritative dedupe state.
- Idempotency namespace is global to the Core installation: a request ID is bound to the operation name/route, authenticated principal, target resource and canonical payload hash. Reuse for another operation or principal is a conflict, not a new operation.
- Canonical payload comparison uses a deterministic canonical JSON representation (UTF-8, sorted object keys, normalized JSON numbers, and distinct treatment of omitted versus explicit null fields); hash includes HTTP method, canonical operation, authenticated principal and payload.
- Same ID + same payload: return the prior result without repeating side effects. If the original operation remains in-flight, coalesce/wait within the remaining deadline; if still unresolved, return an honest timeout/pending outcome and permit recovery with the same ID.
- Same ID + different operation/principal/payload: HTTP 409, `idempotency_conflict`.
- Persist request state and authoritative mutation result atomically.
- Completed records retained 30 days. Pending tasks/approvals/operations do not expire while pending; after terminal state, keep the final idempotency result for 30 days.
- Do not store secret values in the idempotency log; payload hash and safe replay result metadata are sufficient where possible.

## 3. Correlation on invalid requests

- Extract a valid `request_id` from headers/body before full JSON/schema validation where possible.
- Preserve valid supplied IDs exactly; do not rewrite them.
- If none can be safely extracted (malformed JSON, wrong type, missing ID), Gateway creates a temporary diagnostic correlation ID.
- Every error response includes `request_id`.
- A diagnostic ID generated before a valid mutation identity is established is correlation only, never silently promoted to an idempotency key.
- Legacy compatibility may preserve its body shape, but must still return correlation through its agreed compatibility envelope/header; the exact legacy fixture rule is recorded per caller before changing the route.

## 4. HTTP error contract — final baseline

All canonical `/v1/*` error responses:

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

| HTTP | Code | Final mapping |
|---:|---|---|
| 400 | `invalid_request` | Malformed JSON, invalid schema/types, missing required fields, unsupported canonical mode, invalid content |
| 401 | `authentication_failed` | Missing/invalid caller authentication |
| 403 | `permission_denied` | Authenticated caller lacks permission / activation is prohibited |
| 404 | `resource_not_found` | Unknown route or missing resource |
| 409 | `idempotency_conflict` | Same request ID reused with different operation/principal/payload |
| 429 | `rate_limited` | Rate limit exceeded |
| 500 | `internal_error` | Unexpected internal failure |
| 503 | `core_unavailable` | Core connection refusal/unavailable before the request is accepted |
| 504 | `upstream_timeout` | Shared request deadline exhausted or upstream timeout |

Additional conditions:
- The existing G1 413/422/502 categories are normalized to the approved canonical 400/503/504 mapping for versioned routes where they represent invalid input, Core unavailable or timeout. No silent code renaming.
- Connection refusal is not a timeout: use 503. Actual elapsed deadline/timeout is 504.
- Do not echo upstream exception text, file paths, SQL errors, stack traces, secrets or private memory.
- `retryable` is true only if the retry policy below permits retry with the same ID. HTTP status alone does not decide retryability.
- Additional codes for other upstream/legacy/operation-specific conflicts require a documented additive change; the baseline catalogue above remains stable.

## 5. Deadline and retry — final interpretation

- Overall end-to-end request deadline: **60 seconds**, including Gateway lock/queue wait, Core calls, provider round-trip and all upstream hops.
- Automatic retries: at most **2 retry attempts after the initial attempt** (maximum 3 total attempts), always within the same 60-second deadline.
- Backoff is bounded and deadline-aware; no retry may extend the 60-second budget.
- Retry only explicitly classified transient network/connection failures.
- Do not automatically retry validation, authentication, permission, not-found, conflict or rate-limit responses.
- Mutation retry is enabled only after Core durable idempotency is implemented and tested; retry reuses the same ID.
- If a timeout occurs after an operation may have committed, return an unknown/timeout outcome and recover via the same ID. Never claim failure if commit status is unknown, and never claim success without Core's authoritative result.
- For an unsafe/unclassified upstream operation, retry count is zero.

## 6. Atomic mode switch + chat

- Explicit mode switch plus its associated chat is one Core logical transaction.
- Core commits the conversation override and chat record(s) only after the request completes successfully.
- Provider failure, malformed upstream result, deadline expiry before commit or validation failure leaves no partial conversation mode/message update.
- Same request ID replays the original committed result; a conflicting payload returns 409.
- Gateway must not implement compensation or direct database rollback.

## 7. Android transport timeout

A 60-second Gateway deadline cannot be relied on if the Android caller abandons the connection after 30 seconds. Therefore the target Android HTTP read timeout is **at least 65 seconds** (60-second Gateway deadline plus 5 seconds response-delivery margin). This is a transport setting, not a UI change. Actual client configuration must be source-verified before changing it.

## 8. Legacy routes

- Strict versioned validation applies to `/v1/*`.
- Legacy route request schemas are validated against captured caller fixtures; do not blindly pass raw mutation bodies into Bridge.
- `/chat` legacy compatibility continues through Core; its conversation context is isolated to the legacy slot.
- `/discuss`, `/schedule`, `/scheduled`, `/approve` cannot make Bridge authoritative. They must delegate to Core or return a safe unsupported/unavailable result.
- Do not retry legacy mutations until their operation semantics and Core idempotency have been proven.
- Unknown route returns HTTP 404 with `resource_not_found`, not HTTP 404 with `internal_error`.

## 9. Test requirements

1. Same ID/same payload sequential and concurrent replay creates one side effect.
2. Same ID/different payload, operation, target resource or principal returns 409.
3. Response loss after Core commit followed by same-ID retry returns stored result, not duplicate execution.
4. In-flight duplicate coalesces or returns a truthful pending/timeout outcome without starting a second mutation.
5. Completed record retained 30 days; pending operations protected from cleanup.
6. Request ID is present in malformed JSON/validation errors through diagnostic correlation.
7. Connection refused maps 503; actual timeout maps 504.
8. Exact status/error envelope and `retryable` assertions for all canonical rows.
9. One 60-second deadline includes lock wait and all hops; second hop receives only remaining budget.
10. Max 2 retry attempts after initial attempt; no retries for non-transient failures or unclassified mutations.
11. Android timeout configuration is at least 65 seconds and source evidence is recorded.
12. Mode+chat failure leaves no partial state.
13. Legacy fixtures preserve caller compatibility without Bridge authority or unsafe retries.

## 10. Final disposition

**WRK-05E reliability policy: COMPLETE at contract level.** The previous open Product Owner questions on ID generation/ownership, 30-day retention, 409 conflict, 60-second deadline, two retry attempts, error mapping and diagnostic correlation are closed by this document.

Implementation gaps remain: no durable idempotency store, no shared deadline, no retry classification, no canonical error envelope or atomic mode-aware Core operation has been newly implemented or tested here.
