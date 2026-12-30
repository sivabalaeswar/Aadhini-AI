# WRK-05E — Gateway Reliability Evidence & Test Matrix

**Date:** 31 December 2026 (Asia/Kolkata)  
**Work branch:** `engineering/wrk-05e-reliability-evidence`  
**Source baseline audited:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`  
**Policy authority:** `WRK-05E_FINAL_RELIABILITY_CONTRACT_v1.0.md` on `main`  
**Disposition:** Documentation/evidence work only. Runtime implementation remains NOT AUTHORIZED by the WRK-05 canonical baseline and WRK-05A addendum; do not treat this checkpoint as implementation approval.

## 1. Scope and evidence method

Read the canonical handoff, registry, WRK-05E final reliability contract, WRK-05A final API reconciliation, WRK-05 canonical contract baseline, WRK-06 security transport design and latest WebViewAssetLoader checkpoint on `main`.

Inspected the following files on `engineering/aadhini-gateway-v1`:
- `gateway_server.py` — blob SHA `2e220a1b65921be3eb53150af184a251e579e054`
- `gateway_contract.py` — blob SHA `b47e8d9357fbeb0c69ed45a1d1262f9982dcb853`
- `tests/test_gateway_server.py` — blob SHA `4262b04855b4089927e89f641cbe8232243e8dd0`

This was source inspection only. No Termux service, socket, port, production database, private memory, key, secret or live request was accessed. No runtime tests were run in this work item.

## 2. Verified Gateway findings

| Contract area | Observed in inspected G1 source | Required target / gap |
|---|---|---|
| Request ID generation | `validate_request` generates UUID when missing, but only after JSON/schema validation succeeds. | Extract a valid supplied ID before full validation where possible; diagnostic ID on every error; preserve valid ID exactly. |
| Request ID forwarding | `/v1/chat` uses request ID in response serialization, but Core calls contain only message or mode. | Forward unchanged ID and conversation identity to a source-backed Core operation. Current Core route/schema is not evidenced here. |
| Idempotency ownership | No durable idempotency store or request claim in Gateway source. | Core must own durable idempotency; Gateway remains stateless. Current Core implementation cannot be confirmed from this repo source snapshot. |
| Replay/conflict | No same-ID replay or same-ID/different-payload conflict handling in inspected Gateway path. | Same ID + same canonical operation/principal/target/payload replays prior result; any conflicting reuse returns 409 `idempotency_conflict`. Core implementation and persistence proof are absent. |
| Concurrent in-flight duplicate | No in-flight claim/coalescing in inspected path. | Core must atomically claim request and prevent second side effect; duplicate waits/coalesces within remaining deadline or returns truthful pending/timeout. |
| Retry policy | No explicit bounded retry loop or transient-failure classification. | Up to two retry attempts after initial attempt, only for classified transient network failures, same request ID, within shared deadline. Mutation retries prohibited until Core durable idempotency is implemented and tested. |
| Deadline | `_TIMEOUT=25` seconds is passed independently to each `urlopen`; `_mode_lock` wait and sequential mode/chat hops are not budgeted by a shared deadline. | One 60-second end-to-end deadline across lock wait and all hops; pass remaining budget. |
| Connection refusal vs timeout | `_transport` catches `URLError`, `TimeoutError`, and `OSError` together and raises `UpstreamFailure(504)`. | Distinguish connection refusal/unavailable as 503 `core_unavailable`; actual timeout/deadline as 504 `upstream_timeout`. |
| Error envelope | `safe_error` emits `request_id`, `status: failed`, and `error`; it does not emit canonical `ok: false` or `retryable`. | Canonical `/v1/*` envelope must include `ok:false`, request_id, stable error code/message and retryable boolean. |
| Error mapping | Error code is selected primarily by HTTP status; 404 falls through to generic internal error. Existing 413/422/502 categories remain. | Canonical status/code table in WRK-05E: 400 invalid_request; 401 authentication_failed; 403 permission_denied; 404 resource_not_found; 409 idempotency_conflict; 429 rate_limited; 500 internal_error; 503 core_unavailable; 504 upstream_timeout. |
| Pre-validation correlation | `request_id` local variable remains None until validation succeeds; handler body-size errors call `_error(413)` without correlation. | Every error must contain a valid original request ID when safely extractable, otherwise temporary diagnostic correlation ID (not promoted to idempotency key). |
| Atomic mode + chat | Gateway sends `/mode/switch`, then `/chat` as separate Core calls under a process-local lock. A later chat failure can leave the mode change committed. | Core must expose one atomic logical operation with durable idempotency. Gateway cannot compensate or roll back Core state. Exact Core API is not evidenced and must not be invented. |
| Legacy routes | `/chat` is byte passthrough to Core; `/discuss`, `/schedule`, `/approve`, `/scheduled` are forwarded to Bridge without route-specific schema validation in the dispatcher. | Capture actual caller fixtures; keep compatibility while ensuring Bridge is not authoritative; no automatic retries for unclassified legacy mutations. |

## 3. Required error and retry matrix

| Condition | HTTP / code | Retryable | Notes |
|---|---|---:|---|
| Invalid JSON/schema/required fields | 400 / `invalid_request` | false | Include diagnostic or safely extracted request ID. |
| Authentication failure | 401 / `authentication_failed` | false | Authentication boundary is WRK-06 gated. |
| Permission denied | 403 / `permission_denied` | false | Never retry. |
| Missing resource / unknown route | 404 / `resource_not_found` | false | Do not map to internal_error. |
| Same ID bound to different operation/principal/target/payload | 409 / `idempotency_conflict` | false | Core authoritative decision. |
| Rate limited | 429 / `rate_limited` | false | No automatic retry under the current WRK-05E policy. |
| Unexpected failure | 500 / `internal_error` | false | Redact exception details. |
| Core connection refusal/unavailable before acceptance | 503 / `core_unavailable` | true only where classified transient and safe | Do not fabricate success. |
| Actual upstream timeout/shared deadline exhausted | 504 / `upstream_timeout` | Depends on operation classification | If commit may have happened, outcome is unknown; recover with same ID. |
| Unclassified legacy mutation | Honest safe error | false | Zero retries. |

Retry budget: 60 seconds total, including Gateway queue/lock wait and all upstream hops; at most two retry attempts after the initial attempt (three total attempts maximum). Backoff must be bounded and fit within remaining time. Never retry an authoritative mutation until Core idempotency is implemented and tested.

## 4. Core idempotency contract to verify

Core, not Gateway, must atomically persist the request claim and authoritative mutation result. The key namespace binds request ID to operation, authenticated principal, target resource and canonical payload hash. Same-ID/same-payload replay returns the previous outcome without repeating side effects. Same-ID/different-operation/principal/target/payload returns 409. An in-flight duplicate cannot begin a second mutation. Completed records remain for 30 days; pending operations are protected until terminal state, then retain their result for 30 days.

The inspected repository snapshot does not contain hash-identified current Core v3 source bytes or a durable request ledger implementation. Therefore these are target requirements, not implemented findings. No claim of exactly-once external side effects is made.

## 5. Focused test plan (not run)

1. Sequential same-ID/same-payload replay returns the stored result and increments side-effect counter once.
2. Concurrent same-ID/same-payload requests produce one durable claim/side effect; other callers coalesce or receive truthful pending/timeout.
3. Same ID with different payload, operation, target resource or principal returns 409 without second side effect.
4. Simulated response loss after Core commit followed by same-ID retry returns the stored result.
5. Pending task/approval survives cleanup; terminal record retained for 30 days.
6. Malformed JSON, invalid schema and oversized body return a correlation ID; diagnostic ID is not reused as an authoritative mutation key.
7. Connection refusal maps to 503; a real elapsed timeout maps to 504.
8. Every canonical error row asserts exact HTTP status, code, message safety and retryable value.
9. A controllable clock verifies 60-second deadline includes lock wait and sequential hops; second hop receives only remaining budget.
10. Retry tests assert at most two retries, same request ID, bounded backoff and zero retry for non-transient errors/unclassified mutations.
11. Android source audit verifies HTTP read timeout >=65 seconds before transport integration.
12. Mode+chat provider failure leaves no persisted mode/message partial state; same-ID replay returns original atomic result.
13. Legacy captured fixtures preserve compatibility; Bridge is not authoritative; legacy mutations are not blindly retried.

Recommended execution order: pure unit tests with fake Core/idempotency repository; ephemeral loopback HTTP/concurrency tests; disposable fixture tests; separately approved physical-device pilot only after WRK-06 and source gates. Do not start Termux services or use production data for these tests.

## 6. Blocking gates and explicit non-authorization

- WRK-05 canonical baseline v1.0 explicitly says policy baseline is **not implementation authorization**.
- WRK-05A final addendum is documentation-only and states no runtime implementation authorization.
- Current Core v3 / Bridge v02 exact source hashes and route contracts are not present in the inspected repository baseline.
- WRK-06 authenticated IPC, actual Android client transport, Origin/Host, TLS/pinning and security integration remain incomplete; production security sign-off is not granted.
- Therefore no Gateway runtime edits, Core idempotency implementation, DB schema/migration, live HTTP tests, service starts, port changes, APK build, merge or deployment were performed or authorized here.

## 7. Evidence classification

| Item | Classification |
|---|---|
| G1 Gateway source observations | Source-inspected at the exact file blob SHAs listed above |
| Canonical reliability values | Approved policy in WRK-05E final contract |
| Core durable idempotency | Target only; implementation not verified |
| Gateway runtime implementation | Not changed |
| Tests in this work item | Not run |
| Device/live integration | Not run |
| Production readiness | Not established; NO-GO |

**Next gate:** obtain exact hash-identified Core/Bridge source evidence and the separate implementation authorization after WRK-05A/WRK-06 gates. Then implement Core durable idempotency and atomic operations first, followed by a stateless Gateway adapter and the test matrix above.
