# Aadhini OS / NiRa — Work Checkpoint
**Date:** 2026-12-28  
**Scope:** Current Aadhini security and Android client-key feasibility work (WRK-05 / WRK-06).  
**Purpose:** Resume from this exact point; preserve existing architecture and implementation. Do not restart or redesign.

## 1. Architecture and guardrails
- Existing direction: Android Frontend → Aadhini Gateway → Aadhini Core → Memory / AI Providers → Gateway → Android Frontend.
- Aadhini OS is the master OS/platform; NiRa is its AI companion/personal intelligence layer.
- Existing NiRa UI is frozen. Do not redesign or modify it for this work.
- Use a separate disposable Android test app for native security POCs.
- Do not access or modify live NiRa databases, secrets, or production data during POCs.
- Routine, low-risk, reversible implementation/testing is pre-approved. Materially consequential actions still require explicit confirmation.
- GitHub remains the durable source of truth; preserve existing branches and reports.

## 2. Completed work and evidence

### WRK-05 — Security baseline / contract
The security baseline requires:
- Authenticated Android-to-Gateway client access.
- Android Keystore-backed device identity/signing; Core verifies client identity and authorization.
- Approval identity, expiry, one-time consumption, and replay protection are verified by Core.
- Sensitive Core storage encrypted at rest; key protection must use Android Keystore or an appropriate secure key-management mechanism.
- API keys must not be hardcoded in Android APKs.
- Logs must exclude conversation text and secrets.
- No plaintext fallback; fail closed when keys are unavailable. Do not silently create an empty replacement DB.
- Encryption and key-management support must be verified on the actual target device before production readiness is claimed.

### WRK-06A — Android client / Keystore source audit
- Branch: `coordination/wrk-06a-android-keystore-audit`
- Commit: `6e6d3f10f2da557bbd5a0c4e00bcd68211d2963f`
- Report: [WRK-06A Android Client Keystore / SQLCipher Audit](https://github.com/sivabalaeswar/Aadhini-AI/blob/coordination/wrk-06a-android-keystore-audit/docs/coordination/WRK-06A_ANDROID_CLIENT_KEYSTORE_SQLCIPHER_AUDIT_2026-12-28.md)
- Audit is source-only; it is not a runtime security test.
- Newavatar source is a WebView wrapper and currently has security gaps:
  - Android manifest globally enables cleartext traffic.
  - MainActivity permits WebView mixed content and unconditional WebView debugging.
  - index.html stores a Gemini API key in WebView localStorage and sends direct Gemini requests with the key in the URL query.
  - Requests to local bridge send only `{message, mode}`; no client authentication/signature, request_id, or conversation_id.
- Legacy Aadhini-AI Kotlin prototype embeds a Gemini key in BuildConfig and calls Gemini directly.
- Aadhini-OS main branch currently contains only README; no current Android implementation source was found there.
- SQLCipher dependency was absent from inspected Android projects.

### WRK-06B — SQLCipher feasibility POC
- Branch: `coordination/wrk-06b-feasibility-results`
- Commit: `b1fb2701ecae49ff83d3ee93b683c2d5c2748794`
- Report: [WRK-06B Keystore / SQLCipher POC Status](https://github.com/sivabalaeswar/Aadhini-AI/blob/coordination/wrk-06b-feasibility-results/docs/coordination/WRK-06B_KEYSTORE_SQLCIPHER_POC_STATUS_2026-12-28.md)
- Parent security issue: [#12](https://github.com/sivabalaeswar/Aadhini-AI/issues/12) (OPEN).
- WRK-06B tracking issue: [#14](https://github.com/sivabalaeswar/Aadhini-AI/issues/14) (OPEN; do not close yet).
- Physical-device test was run in Termux on Motorola Edge 60 Pro (ARM64), Python 3.13.13.
- Installed native SQLCipher 4.16.0; library `libsqlcipher.so.3.53.1`.
- Native CLI disposable encrypted DB round-trip succeeded; correct key reopened DB and wrong key was rejected.
- Python package `sqlcipher3-binary` was not available for this Termux ARM64 / Python 3.13 environment.
- Python ctypes POC against native SQLCipher library completed:
  - CREATE + WRITE: PASS
  - CORRECT KEY REOPEN + QUERY: PASS
  - WRONG KEY REJECTION: PASS
  - PYTHON CTYPES POC: COMPLETE
- Evidence comment was added to issue #14 (comment ID 8158250654).
- Important limitation: this is a native C-library ctypes POC, not a Python SQLCipher DB-API binding. It does not prove Android Keystore integration, cross-runtime DB compatibility, full integrity/WAL/backup behaviour, or production readiness. Query execution passed; the callback did not print/validate returned row contents.
- Test databases were disposable under `~/wrk06b_poc`; no live NiRa DB was touched.

## 3. Current conclusion
- SQLCipher native library availability and basic encrypted database operations are demonstrated on the target Motorola device through Termux.
- Android Keystore cannot be genuinely tested from a Termux shell alone. Termux and an APK run under different Android UIDs; do not assume Termux can access an Aadhini APK's Keystore identity.
- A real Android Keystore runtime POC must run inside an Android app process, using a separate disposable Kotlin test APK. The user's existing NiRa UI and production data remain untouched.
- WRK-06 security work is NOT complete and there is no production security sign-off.

## 4. Pending work — next sequence

### P0 — Android Keystore native POC (next action)
Build a separate minimal Kotlin test APK / Android test app on the Lenovo laptop, without changing the existing NiRa UI or app:
1. Create an ECDSA P-256 signing key in Android Keystore.
2. Verify sign/verify round-trip.
3. Verify private key is non-exportable (only public key can be exported).
4. Create an AES wrapping key and test wrap/unwrap of a dummy database key, if supported by the chosen Android Keystore API/device.
5. Test key invalidation / unavailable-key handling and ensure fail-closed behaviour.
6. Record Android version, device model, security level / hardware backing reported by Android, API results, and limitations.
7. Do not claim StrongBox or TEE backing unless the device reports it and evidence is captured.

### P1 — Choose and validate the Android ↔ Core key boundary
Evaluate these options before implementation:
- A narrow native Android Keystore broker exposed to Core through authenticated IPC, without exporting master keys.
- An Android-owned storage/crypto component that performs encrypted DB operations while Core retains policy/data authority through an API.
- A separately provisioned Termux-owned Keystore identity with an explicit cross-process trust protocol; do not treat it as equivalent to the Aadhini app identity by default.
Document the selected trust boundary and threat model.

### P2 — SQLCipher integration validation
- Select a supported Android SQLCipher integration for the eventual Core runtime.
- Test create/write/reopen/wrong-key rejection in the actual intended runtime, not only Termux ctypes.
- Validate integrity checks, WAL behaviour, backup/restore, key rotation/recovery, and unavailable-key handling.
- Confirm no plaintext fallback and no empty-database recreation on key failure.

### P3 — Gateway and client authentication implementation
- Implement the WRK-05 request envelope: client_id, timestamp, nonce, request_id, method, canonical path/query, body hash, signature.
- Enforce timestamp ±60 seconds; one-use nonce with 5-minute retention; retries reuse request_id but use fresh nonce/signature.
- Gateway loopback-only; exact Host and Origin allowlist; JSON-only mutating routes; minimal OPTIONS/CORS; no wildcard.
- Prefer HTTPS loopback + certificate pinning; HTTP only as isolated development fallback.
- Core must verify approval identity, exact task/parameters hash, default 10-minute expiry, one-time atomic consumption, and current policy.
- Remove embedded API keys and direct provider calls from Android/WebView client; keep provider secrets server-side.
- Redact conversation text and secrets from logs.

### P4 — Integration / release gates
- Review source changes and tests on dedicated branches.
- Run end-to-end tests across Android client, Gateway, Core, and encrypted storage.
- Test replay, expired approval, revoked client, tampered body/path, unavailable key, wrong key, and process restart scenarios.
- Keep issue #12 and issue #14 open until evidence supports closure.
- No production-readiness claim until device-backed key properties and end-to-end security tests are verified.

## 5. Resume instruction
**Resume at P0: Android Keystore Native POC.** First confirm the Lenovo laptop is available, then create/build a minimal disposable Kotlin test app and run it on the Motorola Edge 60 Pro. Do not start by changing Newavatar, the frozen NiRa UI, Aadhini Core production data, or the existing databases. Keep all evidence and changes on a dedicated coordination branch and update issue #14 only with observed test results.
