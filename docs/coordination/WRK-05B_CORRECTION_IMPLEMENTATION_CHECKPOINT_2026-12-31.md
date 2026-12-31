# WRK-05B Correction Implementation Checkpoint
**Date:** 31 December 2026 (Asia/Kolkata)  
**Correction branch:** `fix/wrk-05b-security-reset-migration-v2`  
**Parent candidate:** `feat/wrk-05b-mode-isolation` @ `dbd5e7195d16ff346bd8b02a848536fd8e1bcf11`  
**Scope:** F-01 custom vault crypto/key fallback; F-02 session reset; F-03 unsafe legacy Intimacy migration; F-04 exact-commit automated verification.

## 1. Changes made
- Replaced the custom HMAC-derived stream construction with the vetted AES-256-GCM primitive from the pinned `cryptography==46.0.4` dependency. AES-GCM uses a 96-bit nonce and authenticated ciphertext; no custom cipher construction remains in the correction.
- Persistent `CoreModeStore` initialization now fails closed before opening/creating DB files if an externally provisioned 32-byte key is absent. An ephemeral key is allowed only for in-memory test stores and is explicitly marked `_test_only_ephemeral_key`; it is not durable key custody or production approval.
- Migration now requires an externally provisioned stable 32-byte key and no longer generates a fallback key.
- Migration refuses to proceed before mutation if any legacy Intimacy message or memory rows are detected. This is deliberate: the previous cross-database copy/delete sequence did not prove atomicity, durable key custody, replay safety, rollback or content parity. No Intimacy rows are deleted by the new refusal path.
- Session reset now advances the session epoch and clears ephemeral Intimacy unlocks without overwriting the persistent global default mode. The reset response reports the retained saved default while the new active session starts in Normal.
- Added regression coverage for persistent-default preservation, missing-key fail-closed behaviour, and refusal of unsafe Intimacy migration while verifying source rows remain present.
- Added a pinned dependency file and dedicated GitHub Actions workflow for Python compilation and the complete unittest suite.

## 2. Evidence status
- Source changes are committed on an isolated correction branch; the original Antigravity candidate branch is unchanged.
- Exact-head GitHub Actions run 52886999994 on commit `22f47591566c653d6f6e5e24ab053e51a0b69e66` completed SUCCESS: Python compilation PASS; full unittest discovery **38 tests, OK** (Python 3.13.18, cryptography 46.0.4). This is isolated CI evidence only; no physical-device or production evidence.
- Tier-3 migration parity/crash-recovery is intentionally NOT claimed. The current correction blocks unsafe Intimacy migration rather than pretending the cross-database migration is safe.
- Android Keystore key provisioning is NOT integrated into Python Core. The externally provisioned key parameter is a boundary only; durable Android Keystore custody, authenticated IPC and runtime integration remain WRK-06 dependencies.
- Physical-device evidence is not supplied for this correction branch.

## 3. Remaining acceptance gates
1. Exact-head CI must pass, including compilation and complete unittest discovery.
2. Review the AES-GCM dependency/version and ciphertext/tag storage compatibility; no legacy custom-cipher ciphertext migration is provided.
3. Implement a separate staged, idempotent, crash-recoverable Intimacy migration with stable source IDs, source/destination row-count and content-hash parity, rollback/failure-injection tests, and source deletion only after verified commit.
4. Prove Android Keystore-backed key provisioning and lifecycle through WRK-06; no persistent Core vault may use an ephemeral key.
5. Re-review the exact corrected commit and run required Tier 1–3 evidence before acceptance.

## 4. Safety / disposition
No live Termux service, production DB/WAL/SHM, secrets, key material, APK, physical device, production port, deployment or runtime integration was accessed or changed. The only files changed are the isolated branch source, tests, dependency/CI files and this evidence report.

**Disposition: F-01/F-02 are addressed in source and the correction suite passed CI on the cited exact commit. F-03 is safely blocked pending a proper staged migration implementation; it is not complete. Independent review and WRK-06 key-custody evidence remain pending. WRK-05B remains NOT ACCEPTED / CORRECTIONS IN PROGRESS. No merge or production integration is authorized.**
