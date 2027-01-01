# WRK-05B Staged Intimacy Migration — Implementation Checkpoint
**Date:** 31 December 2026  
**Branch:** `fix/wrk-05b-staged-intimacy-migration`  
**Base correction commit:** `411d0c87690e0c872dc2e534fe7c411e46e51a14`

## Implementation
Added `migrate_legacy_intimacy_rows_staged` for fixture/disposable-copy migration:
1. Reads legacy Intimacy messages and memory rows by stable source table + primary-key ID.
2. Computes canonical source-row SHA-256.
3. Encrypts each payload using the externally provisioned AES-256-GCM key.
4. Commits destination row and unique migration receipt together in the vault database.
5. Re-reads receipt and decrypts persisted destination content to verify parity.
6. Re-verifies every source row and destination before beginning deletion.
7. Deletes the source Intimacy rows together in one legacy-database transaction only after the complete candidate set passes.

## Recovery behaviour
- Crash after a destination receipt commit but before source deletion: source remains; rerun reuses the receipt and verifies destination rather than duplicating.
- Source row changed after staging: hash mismatch fails closed and retains the source row.
- Missing receipt, missing destination or decrypt/parity mismatch: source deletion is blocked.
- Main DB and vault DB are separate SQLite databases. The workflow is therefore a recoverable staged saga, not a cross-database ACID transaction. Source deletion is the final transaction after vault commits and full parity verification.

## Tests added
- Simulated interruption after first encrypted destination commit; verify source intact and receipt present; rerun resumes, verifies both rows and deletes source only after parity.
- Verify staged ciphertext does not contain plaintext canary.
- Verify changed source after receipt is rejected and source remains.
- Existing missing-key fail-closed and session-reset regression tests retained.

## Limits / acceptance gates
- Latest staged migration code/test head `158e96ce4337bdc9b6c4f7f2f99e05e49bbb4669`: Actions push run 52888051338 SUCCESS — compile PASS; **43 tests, OK**. Pull-request run 52888059077 SUCCESS — **43 tests, OK**. Gateway workflow run 52888059071 SUCCESS — Gateway unit/mocked integration tests PASS. Earlier 40-test checkpoint runs 52887736312 / 52887742422 also passed. The suite includes final locked source re-read/set equality, metadata parity, interrupted-copy resume, changed-source detection, destination metadata tamper, same-path rejection and full migration entrypoint coverage.
- These are disposable fixture tests only. No user DB, WAL/SHM, production data, Android device, Keystore, live Termux service, port, APK or production runtime touched.
- Production SQLCipher / encryption-at-rest, Android Keystore key broker, backups, key rotation, schema-version compatibility and actual Core integration are not proven here.
- Source deletion happens only after all source candidates are verified, but cross-database power-loss behavior must still be tested on supported storage/filesystem and SQLCipher configuration before production.
- No production migration is authorized. The migration function must be invoked only against backed-up disposable copies until WRK-06 and WRK-05F gates pass.

**Disposition:** staged recovery implementation added; latest code/test head passed 43/43 in push and PR CI; Gateway workflow passed. Legacy request_id and memory source metadata are preserved and parity-checked. Independent review, broader Tier-3 power-loss/storage failure-injection, SQLCipher/runtime compatibility, Android Keystore key custody and device gates remain pending. WRK-05B remains NOT ACCEPTED; do not merge or run against user data.
