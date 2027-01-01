# WRK-05E — Core idempotency retention checkpoint

**Date:** 1 January 2027  
**Status:** Partial Core-side reliability enhancement; not accepted  
**Base:** WRK-05B staged correction branch `fix/wrk-05b-staged-intimacy-migration` @ `8500516ffd05ea2403a7c4bfe090246118696b1f`

## Implemented

- Existing Core `idempotency_records` already bind request ID to operation and canonical payload hash and replay the stored completed response for matching IDs.
- Existing Core tests cover same-ID/same-payload replay, no duplicate conversation turns, and same-ID/different-payload HTTP 409 for atomic mode-switch + first chat.
- Added a 30-day retention constant and expiry cleanup in Core idempotency lookup. Only completed responses are stored in this table; expired records are deleted before lookup.
- Added regression coverage: expired ID can be treated as a new logical request after 30 days; fresh ID remains replay-safe within the window.
- No Gateway retry or duplicate state was introduced; Core remains the durable idempotency owner.

## Explicit limits

- The inspected Core implementation has idempotency for chat, global default-mode changes, conversation-mode changes and session reset; task/schedule/approval operations are not implemented in this isolated module.
- Authenticated-principal binding is not yet possible in this code path because WRK-06 authenticated caller identity is not integrated. The current hash binds operation and request payload/conversation target, but does not prove principal isolation.
- Durable in-flight request claims/coalescing are not represented as a separate pending state; the current in-process lock serializes these CoreModeStore operations. Cross-process/multi-worker concurrency and process-crash recovery for pending requests remain unproven.
- No automatic retries are enabled. Gateway retry remains blocked until durable idempotency and transport authentication are integrated and tested end-to-end.
- Shared 60-second deadline across the current WRK-05B Gateway routes and Android read timeout >=65 seconds remain open.
- The 30-day expiry policy is implemented only for the current Core idempotency table; retention is not yet unified across future task/approval operation records.

## Safety

- Isolated branch based on PR #26; no merge.
- No live Termux service, listener, port, production database, key, secret, Android device, APK or deployment changed.
- No production idempotency data was read or modified.
- Fixture/unit/CI validation only; no live integration or production readiness claim.
