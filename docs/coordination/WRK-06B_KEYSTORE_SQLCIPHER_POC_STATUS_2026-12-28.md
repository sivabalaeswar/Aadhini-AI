# WRK-06B — Keystore & SQLCipher Proof-of-Compatibility Status

**Date:** 2026-12-28  
**Status:** BLOCKED — target-device and Termux runtime tests required  
**Parent:** WRK-06 #12  
**Audit prerequisite:** WRK-06A #13 (completed)

## 1. Executive decision

WRK-06B cannot honestly be marked complete from the currently available execution environment. Its acceptance criteria explicitly require tests on the user's actual Android device and actual Termux ARM64 + Python 3.13.13 runtime. This session has GitHub repository access but no ADB/device-control, Termux shell, Android Keystore execution, Android build runner connected to the user's device, or access to the Termux Python package environment.

No runtime tests are reported as passed. No compatibility is inferred from documentation alone.

**Current outcome:** Architecture direction is narrowed, but the security feasibility gate remains open. No production storage migration, shared DB decision, or implementation approval is granted by this report.

## 2. Verified platform facts (documentation only)

### Android Keystore
- Android Keystore supports non-exportable key material and app-scoped cryptographic operations.
- For apps targeting API 29+, the app can inspect `KeyInfo.getSecurityLevel()`; `TRUSTED_ENVIRONMENT` and `STRONGBOX` identify hardware-backed security levels. Software-backed keys must not be described as hardware-backed.
- Android's Keystore app domain is bound to caller UID. Android documentation explains that app aliases are disambiguated by caller UID, preventing one app from accessing another app's keys.
- StrongBox is optional, not universal. Availability must be queried and runtime errors handled; no StrongBox assumption is safe.

### SQLCipher
- SQLCipher for Android is an available native Android library and documents supported Android/API/ABI configurations. This is not proof that the actual Aadhini app builds or works with it.
- Python SQLCipher wrappers exist, but package availability on ordinary CPython/Linux is not evidence of a working Termux Android ARM64 wheel/build for Python 3.13.13.
- Sharing one encrypted DB between Android native SQLCipher and Termux Python requires exact compatibility tests for SQLCipher version, KDF parameters, page size, cipher settings, WAL, locking, backup and integrity checking.

## 3. Proof matrix

| Test | Required environment | Result | Evidence status |
|---|---|---|---|
| Generate ECDSA P-256 Keystore signing key | Actual Android app/device | NOT RUN | No device execution channel |
| Verify sign/verify and inspect KeyInfo security level | Actual Android app/device | NOT RUN | Device/hardware security level unknown |
| Generate AES wrapping key; wrap/unwrap disposable DB key | Actual Android app/device | NOT RUN | No key generated |
| Key invalidation / reinstall / backup-restore fail-closed | Actual Android app/device | NOT RUN | No lifecycle test |
| Android SQLCipher dependency/build | Actual app Gradle/Android toolchain | NOT RUN | No app implementation branch or build runner available |
| Android encrypted DB create/reopen/integrity/WAL | Actual Android runtime | NOT RUN | No disposable device DB created |
| Termux SQLCipher package/import | Termux ARM64, Python 3.13.13 | NOT RUN | No Termux shell execution channel |
| Termux encrypted DB round-trip and ordinary SQLite rejection | Termux ARM64 | NOT RUN | No test DB created |
| Cross-runtime DB open/round-trip | Android + Termux | NOT RUN | Both runtimes unavailable |
| Keystore cross-app UID isolation | Aadhini APK + Termux app | NOT RUN | No device instrumentation |
| Authenticated IPC broker / replay / unauthorized caller | Actual Android + Termux | NOT RUN | No IPC implementation or device test |
| Wrong key / interrupted write / WAL recovery | Both candidate runtimes | NOT RUN | No runtime test |

## 4. Architecture recommendation pending proof

1. Keep Android Keystore keys owned by the native Aadhini Android app identity.
2. Do not give Termux direct access to Aadhini app's Keystore alias; Android Keystore keys in the APP domain are caller-UID scoped.
3. Prefer Core policy ownership with a narrowly scoped native crypto/storage broker if Termux must remain the Core runtime. The broker should expose operations, not raw master keys.
4. If the broker becomes too complex or broad, move encrypted storage ownership into the Android-native boundary and let Core request scoped memory operations through authenticated IPC/API. Do not silently change Core's authority over memory policy.
5. Do not choose shared SQLite DB interoperability until a disposable cross-runtime test proves it. Separate encrypted stores with an explicit Core API boundary are the safer default if compatibility cannot be proven.
6. Never fall back to plaintext SQLite when Keystore/SQLCipher is unavailable. Fail closed and preserve encrypted data.
7. Do not migrate or rewrite current Aadhini/NiRa databases until the exact source schemas, encryption state, backup and rollback strategy are separately audited.

## 5. Minimum test execution needed to unblock

### A. Physical Android device
A temporary debug-only POC APK must:
- create disposable aliases with unique test names;
- generate ECDSA P-256 signing and AES wrapping keys;
- sign/verify a challenge;
- query and record the key security level;
- wrap/unwrap a random disposable DB key without printing it;
- demonstrate wrong-key, missing-key and invalidated-key fail-closed behaviour;
- report StrongBox availability separately from TEE availability.

No production key aliases or databases may be touched.

### B. Termux
In a newly created disposable directory only:
- record `uname -m`, Python version, Termux package/repository and SQLCipher library version;
- inspect package candidates and build/import a supported binding if one exists;
- create an encrypted test DB, insert a dummy row, close/reopen, verify integrity and query;
- prove standard `sqlite3` cannot read encrypted content;
- test WAL, backup/restore and wrong-key behaviour;
- record exact package versions, ABI, compiler/toolchain and hashes.

Do not start Aadhini services. This test needs only a local Python process and disposable DB; close Termux when finished.

### C. Cross-runtime / IPC
Only after A and B pass:
- test Android-created disposable DB in Termux and vice versa;
- compare cipher versions and all required PRAGMA settings;
- verify locks/WAL/backup semantics;
- verify Termux cannot directly use Aadhini's Keystore alias;
- exercise a native broker using signed, nonce-protected requests and dummy payloads;
- verify raw keys are never returned, persisted, or logged.

If any cross-runtime test fails, reject shared DB interoperability and use the broker/API boundary with one database owner.

## 6. Blockers and decisions

- **B-01:** No device/ADB execution channel in this session.
- **B-02:** No Termux shell execution channel in this session.
- **B-03:** No current Aadhini-OS Android app implementation branch to host the actual native POC.
- **B-04:** Newavatar is a WebView wrapper; it is not an appropriate place to implement native Keystore key management in JavaScript.
- **B-05:** Cross-runtime DB interoperability and IPC security cannot be inferred from platform documentation.

These are evidence/access blockers, not requests to expose credentials or inspect private databases.

## 7. Safety record

- No existing Aadhini/NiRa DB, WAL/SHM, chat, memory or secrets accessed.
- No Keystore keys generated, exported or deleted.
- No Termux package installed/removed.
- No Termux service started.
- No app source, UI, Gradle config, DB, APK or port changed.
- No production migration or rollout.

## 8. Official references

- Android Keystore: https://developer.android.com/privacy-and-security/keystore
- Android KeyGenParameterSpec: https://developer.android.com/reference/android/security/keystore/KeyGenParameterSpec
- Android Keystore app/UID isolation and hardware-backed security: https://source.android.com/docs/security/features/keystore
- Android key attestation: https://developer.android.com/privacy-and-security/security-key-attestation
- SQLCipher Android: https://github.com/sqlcipher/sqlcipher-android
- Python SQLCipher wrapper package: https://pypi.org/project/rotki-pysqlcipher3/
