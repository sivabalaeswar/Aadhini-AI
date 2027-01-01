# WRK-05E Gateway Reliability Implementation Evidence

**Date:** 1 January 2027  
**Repository:** `sivabalaeswar/Aadhini-AI`  
**Branch:** `feat/wrk05e-safe-retries-deadline`  
**Pull request:** [#35 — WRK-05B + WRK-05E integrated candidate](https://github.com/sivabalaeswar/Aadhini-AI/pull/35)  
**Source commit verified:** `724392d98b888f0737f616d055194d90c88c6cfa`

## 1. Implemented scope

The candidate branch contains the WRK-05B staged mode-isolation correction and the WRK-05E Core idempotency-retention + Gateway reliability work. The Gateway remains stateless; durable request identity and replay records remain Core-owned.

Gateway changes in this follow-up:

- Apply a 60-second upstream request deadline.
- Bound automatic retries to a maximum of two retries after the initial attempt.
- Enable retry only for canonical Core-owned `/v1` mutations whose request identity is durably recorded by the Core candidate: `POST /v1/chat`, `PUT /v1/mode/default`, `PUT /v1/conversations/{conversation_id}/mode`, and `POST /v1/session/reset`.
- Reuse the exact serialized request body and the same `request_id` on every retry.
- Retry only explicit connection refusal (HTTP-mapped 503), which establishes that the Core did not accept the request.
- Treat socket timeout, reset and other ambiguous transport outcomes as 504 and do not automatically retry them. This avoids a second concurrent side effect while durable in-flight coalescing/recovery is not yet implemented.
- Do not retry ordinary HTTP error responses, legacy `/chat`, or Bridge mutation routes.
- Preserve redacted canonical error envelopes.

## 2. Exact-head verification

Gateway reliability tests:
- [Actions run #53145834983](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53145834983) on source commit `fbb25dc8c1cc8a8801e07013045343bff2da81e9`: Python compile PASS; **53 tests, OK**.
- [Actions run #53145977235](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53145977235) on source commit `9ffc6fbe60d1ec508a59b633be71b7664d08f3b4`: Python compile PASS; **55 tests, OK**.
- [Actions run #53146148359](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53146148359) on source commit `fb74b8d022bf00d9ac1a6d1ace5a22aad2e361a2`: Python compile PASS; **57 tests, OK**.
- Tier 2 local-loopback HTTP coverage verifies concurrent same-ID/same-payload requests produce one provider call and one durable result; concurrent same-ID/different-payload requests produce one success and one HTTP 409 conflict.
- A response-loss-after-Core-commit simulation returns 504 without an unsafe automatic retry; a later same-ID recovery request replays the committed result and does not call the provider twice.
- [Actions run #53146261389](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53146261389) on source commit `bed6019e4ea2adb2134a36a012d4419284142f76`: Gateway compile and **57 tests, OK**.
- [Actions run #53146261140](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53146261140) on the same source commit: WRK-05B full compile/test workflow and **57 tests, OK**.
- Tier 3 fixture-level migration checks simulate interruption after staging, receipt reuse on resume, source mutation and destination metadata tampering. The latest assertions include SQLite `PRAGMA integrity_check=ok` on both disposable source and vault fixtures and encrypted-memory plaintext-canary absence.
- [Actions run #53146395533](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53146395533) and [#53146395624](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53146395624) on source commit `724392d98b888f0737f616d055194d90c88c6cfa`: both workflows compile and run **59 tests, OK**.
- Added migration failure injection immediately before source-delete commit (transaction rolls back; source remains; rerun reuses staged receipts) and immediately after source-delete commit (source deletion is already durable; rerun is idempotent and does not duplicate destination rows).
- These are synthetic temporary-database/process-boundary fixtures, not a hardware/filesystem power-loss test against a verified backup copy of user data; full Tier 3 sign-off is not claimed.
- Gateway unit and mocked integration suite: PASS. Retry coverage includes same-ID/body identity for chat, default-mode, conversation-mode and session-reset; initial + two retry ceiling; legacy route exclusion; no retry for HTTP error responses or ambiguous timeout; and deadline-bounded backoff.

This is exact-head hosted CI evidence for the isolated branch. It is not Tier 2 local HTTP/concurrency, Tier 3 crash/power-loss or physical-device evidence.

## 3. Dependency and unresolved gates

The candidate still does not establish:

1. Authenticated principal binding in the Core idempotency namespace.
2. Durable in-flight request claims, concurrent duplicate coalescing, or crash recovery while an operation is pending.
3. Android Gateway client configuration with read timeout of at least 65 seconds; current inspected Aadhini-OS source has no verified Gateway HTTP client.
4. Full Tier 2/3 WRK-05F verification, including concurrency and response-loss-after-commit cases.
5. WRK-06 authenticated Android transport, Origin/Host validation, loopback TLS/certificate pinning and production key lifecycle.
6. Integration with the live Termux Core/Bridge/Gateway, production DB migration or physical APK rollout.

PR #33 remains a separate Gateway candidate based on an older source line. It must be reconciled with this branch before any merge; do not merge the overlapping PRs independently.

## 4. Safety disposition

All work was performed on isolated GitHub branches and disposable/mock test fixtures. No live Termux service, production database/WAL/SHM, key, secret, port, APK, physical device or production deployment was accessed or changed.

**Disposition:** Gateway retry/deadline implementation is CI-verified at Tier 1 on this candidate. WRK-05E is not fully accepted; WRK-05B remains subject to independent review; WRK-05F Tier 2/3 and WRK-06 gates remain open. Keep PR #35 draft/open and do not merge or deploy.
