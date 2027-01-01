# WRK-05E — Gateway Reliability Implementation Candidate

**Date:** 1 January 2027  
**Status:** Partial isolated implementation candidate; not accepted  
**Base:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`

## Scope implemented in this candidate

- Added safe pre-validation request-ID extraction for valid JSON objects. Malformed/invalid requests receive a generated diagnostic correlation ID.
- Added the WRK-05E canonical error envelope: `ok:false`, `request_id`, stable error code/message and `retryable`.
- Added canonical mappings for 400, 401, 403, 404, 409, 429, 500, 503 and 504. Legacy 413/422 validation categories normalize to 400; unknown upstream status categories are normalized rather than exposed as internal detail.
- Distinguished a connection refusal (503 / `core_unavailable`) from an actual timeout (504 / `upstream_timeout`).
- Added one configurable 60-second request deadline, passed as the remaining timeout to each upstream hop and including wait for the existing mode lock. Deadline exhaustion after an upstream call is rejected.
- Added focused unit/mock tests for error mappings, diagnostic IDs, supplied-ID preservation, connection refusal, timeout and shared multi-hop budget.
- Enabled the Gateway test workflow to run on this isolated feature branch.

## Current CI evidence

- Initial branch push commit: `38ce04584afae6ad3411a88c74ce6bbd8a8c55f5`.
- GitHub Actions run [53114161378](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53114161378) completed **SUCCESS** on that initial push snapshot.
- The candidate received subsequent reliability fixes after that run. **The latest branch head has not yet been verified by an exact-head CI run**; do not treat the earlier green run as validation of the current head.

## Deliberately not implemented / blocking gates

- No automatic retries are implemented. Mutation retries remain prohibited until Core durable idempotency is implemented and proven. The 503 retryable flag is set only for a connection refusal known to occur before acceptance.
- Request ID and conversation ID are not forwarded to Core because the inspected Core v3 route does not establish a verified request contract for those fields. Do not invent a route/schema.
- Core durable request claims, payload/principal/operation binding, replay, 409 conflict, in-flight coalescing and 30-day retention are not implemented.
- Mode switch and chat remain two Core calls. This Gateway branch cannot make them atomic or compensate for a partial Core commit.
- Android read timeout >=65 seconds has not been source-verified.
- WRK-06 authenticated transport / Core-side request authentication and production security gates remain open.
- Full live Core source/worktree identity is not proven by the single-file SHA match. No Termux runtime or production source was accessed.

## Safety and disposition

- Isolated feature branch only. No live Termux service, listener, port, database, key, secret, Android device, APK or deployment was changed.
- Gateway remains stateless; no local durable idempotency store was added.
- This candidate is suitable for code review and further isolated tests only. It does not complete WRK-05E and does not authorize live integration or production rollout.


## Exact-head CI verification refresh — 1 January 2027

- Latest source-bearing commit tested: `c0091a1009f7a8c24bfce49a59558c45babedbea`.
- GitHub Actions run [53114241186](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53114241186) completed **SUCCESS** on that exact commit.
- Python 3.12.16; `py_compile` PASS; `unittest discover -s tests -v`: **32 tests, 0 failures, 0 errors**.
- Passing coverage includes canonical error catalogue, request-ID extraction and preservation, connection-refusal 503, timeout 504, remaining-budget propagation across two hops, legacy route passthrough, and existing Gateway contract checks.
- The exact-head test is mocked/unit-level only. It does not prove Core durable idempotency, retry safety, request-ID forwarding, atomic mode/chat, Android timeout configuration, authenticated transport or live integration.
