# WRK-05B Implementation Review & Acceptance Gate
**Date:** 31 December 2026 (Asia/Kolkata)
**Candidate:** `feat/wrk-05b-mode-isolation` @ `dbd5e7195d16ff346bd8b02a848536fd8e1bcf11`
**Base:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`
**Canonical references:** WRK-05B Final Mode Isolation Reconciliation v1.0; WRK-05 Canonical Contract Baseline v1.0; WRK-05F Final Integration & Regression Verification Plan v1.0.

## 1. Disposition
**Implementation review: NOT ACCEPTED — CORRECTIONS REQUIRED.**
**Merge: NO-GO. Live integration / production rollout / APK rollout: NO-GO.**

The candidate branch is verified on origin and compares one commit ahead, zero behind its declared base; seven files changed. AG reports 37 passing local tests (36 Tier-1 tests and one Tier-2 loopback/concurrency test). No GitHub Actions push run was returned for this exact commit, so this remains agent-reported local evidence, not independently CI-verified. No physical-device evidence was supplied.

## 2. Findings

### F-01 — Custom Intimacy cipher and ephemeral key (P0)
The new _VaultCipher is a custom HMAC-SHA256-derived keystream plus encrypt-then-MAC construction, not an approved independently reviewed AEAD primitive. The migration and store constructors silently generate random keys when no key is supplied; such keys are not durable across process restarts. This does not satisfy WRK-06 key custody.
**Required:** No production use or user-data migration with this cipher. Use WRK-06-approved AEAD and durable Android Keystore-bound key custody. Until available, mark this as disposable POC only and fail closed when the required key is unavailable. Add tamper, wrong-key, restart and key-loss tests.

### F-02 — Session reset overwrites persistent global default (P1)
CoreModeStore.reset_session() writes global_default_mode = normal. WRK-05B requires app cold-start to begin in Normal, but the persistent global default remains the user's stored preference. A reset must not silently erase a saved Guardian/Work/etc. default.
**Required:** Separate ephemeral app-launch active-session state from persistent global default. Reset should invalidate prior Intimacy grants and establish Normal for the new app session without changing global_default_mode or deleting history. Add regression coverage for non-Normal global default, overrides and NULL-override inheritance across reset.

### F-03 — Migration is not demonstrated safe, durable or replay-safe (P1)
migrate_legacy_core_tables() generates a random key if intimacy_key is omitted. It writes encrypted rows to the separate Intimacy DB and deletes source rows from the legacy DB; the two databases are not shown to share an atomic transaction. A crash or missing key can leave duplicates or inaccessible/lost Intimacy content. Existing evidence does not show crash injection, cross-DB rollback, stable key persistence, repeat-run safety or content-hash parity.
**Required:** Dry-run first, disposable verified backup copies only, mandatory externally provisioned stable key handle, staged/checkpointed migration, stable source IDs, deterministic deduplication, source/destination row-count and content-hash parity, crash recovery, repeat-run safety and rollback. Do not delete source rows until destination verification and durable key availability are proven. No live DB migration is authorized.

### F-04 — CI and Tier-3 evidence absent (P1)
No workflow run was returned for the exact candidate commit. The 37 tests are local-only as reported. Tier-3 fixture parity and disposable-copy migration verification required by WRK-05F are not evidenced.
**Required:** Obtain successful CI tied to the corrected exact head SHA with raw logs. Re-run Tier 1 and Tier 2; add Tier-3 sanitized fixture/disposable-copy migration parity, failure-injection, rollback and crash-recovery tests. Keep tier labels separate.

### F-05 — Android and WRK-06 integration remain pending (P1 dependency)
The evidence report confirms no Android/WebView Gateway wiring and no device Keystore integration. This is correctly disclosed and remains a downstream dependency, not permission to modify live services.
**Required:** Keep Android wiring, authenticated IPC, Origin/Host controls, transport security and Tier-4 physical-device pilot as separately gated work. Do not start Termux services, change ports, migrate production DBs or roll out an APK under this review.

### F-06 — Standard-mode one-turn hint semantics are correct (positive finding)
Inspected CoreModeStore.chat() selects mode_hint for the current standard-mode turn and appends the turn without changing the stored mode_override. This matches the locked one-turn-hint contract. Retain and strengthen the test to assert both existing override and global default remain unchanged.

## 3. Acceptance checklist
- [ ] Remove custom cipher from production paths; use WRK-06-approved AEAD and durable Keystore-bound key custody, or clearly constrain to disposable POC.
- [ ] Fix session reset so active session starts Normal while persistent global default remains unchanged.
- [ ] Add reset regression tests for non-Normal global default, conversation overrides and NULL inheritance.
- [ ] Make migration stable-key-required, dry-run-first, staged, idempotent, crash-recoverable and rollback-tested on disposable copies.
- [ ] Prove source/destination row-count and content-hash parity before source deletion; preserve backup.
- [ ] Add Tier-3 fixtures and failure-injection tests.
- [ ] Obtain successful CI for exact corrected head SHA and preserve logs.
- [ ] Re-run Tier 1 and Tier 2 and classify all evidence tiers accurately.
- [ ] Keep Android/WRK-06 and Tier-4 pilot separately gated.
- [ ] Re-review corrected commit; do not merge until applicable checks pass.

## 4. Safety record
This review used GitHub source/docs and repository metadata only. No secrets, .env files, keys, private memory, database/WAL/SHM files, Termux services, production ports, APKs or physical devices were accessed. The candidate branch was not modified. No migration, deployment, service start, port change, APK build/rollout or live integration was performed.

## 5. Final decision
**WRK-05B: IN REVIEW / CORRECTIONS REQUIRED. Candidate commit preserved; do not merge. Production security is NOT APPROVED. Live integration and physical-device pilot remain NO-GO.** Re-review is required after F-01 through F-04 are addressed and exact-commit CI plus Tier-3 evidence are supplied.