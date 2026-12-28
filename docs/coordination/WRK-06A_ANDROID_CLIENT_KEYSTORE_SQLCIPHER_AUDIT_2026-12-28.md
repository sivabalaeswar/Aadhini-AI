# WRK-06A — Android Client, Keystore & SQLCipher Feasibility Audit

**Date:** 2026-12-28  
**Status:** Source audit complete; runtime/device feasibility remains unverified  
**Mode:** Read-only repository and source inspection  
**Parent:** WRK-06 issue #12  
**Work item:** WRK-06A issue #13

## 1. Executive result

The source audit identifies several security gaps in the current NiRa Android WebView wrapper and in the older Aadhini-AI Android prototype. The current Aadhini-OS repository itself contains only its project charter; its intended Android application source is not yet present on the inspected `main` branch.

The highest-priority findings are:

1. Newavatar enables cleartext traffic application-wide and permits all WebView mixed content while its page calls a local HTTP backend.
2. Newavatar stores the Gemini API key in WebView `localStorage`, and WebView JavaScript calls Gemini directly with the key in the URL query string.
3. WebView debugging is enabled unconditionally in the Newavatar Android activity.
4. The older Aadhini-AI Android prototype embeds an environment-supplied Gemini key in generated `BuildConfig` and calls Gemini directly.
5. The Newavatar request targets `http://127.0.0.1:8765/chat` with only `message` and `mode`; it has no visible authenticated client identity, `request_id`, or `conversation_id` contract.
6. The Newavatar Gradle project has no SQLCipher dependency. The accessible Termux source evidence consists of file identities/hashes, not source contents or dependency manifests, so Python/Termux SQLCipher compatibility cannot honestly be marked verified.

**Recommendation:** Do not deploy the current Newavatar transport/key-storage path as the production Aadhini security boundary. Keep the UI unchanged; move credentials and authenticated transport into a native/Core-owned path, then prove the encrypted-storage/key bridge with an isolated proof of concept before any data migration.

## 2. Audited source baseline

All repository inspection was read-only. No source files, databases, keys, APKs, ports, Termux services or device state were modified.

| Repository | Inspected ref | Evidence |
|---|---|---|
| `sivabalaeswar/Aadhini-OS` | `main`, tree `83c62f04232ce28d01720f0721c831f1b5939ba5` | Tree contains one file: `README.md`. No Android manifest, Gradle app module, Kotlin source or app transport implementation exists on this branch. |
| `sivabalaeswar/Newavatar` | `main`, tree `fb4f89eb49a7e3ba24d19da0ad6d5c1b6c7c4fc3` | Contains the NiRa WebView wrapper and its HTML/JS avatar page. |
| `sivabalaeswar/Aadhini-AI` | `main`, tree `b5929794c7c06621c68aa930d81859b07ed9f3ac` | Contains an older Kotlin Android prototype with an in-process Kotlin Core and Gemini provider. Treat it as a legacy/prototype baseline, not proof of the current Aadhini-OS app runtime. |

### Exact inspected file identities

- Newavatar manifest: `NiraAvatar/app/src/main/AndroidManifest.xml` — blob `3aac31c670a30a86e6774e25666cb5f00b50f863`
- Newavatar activity: `NiraAvatar/app/src/main/java/ai/nira/avatar/MainActivity.kt` — blob `44f3ede628ffd06f05e9054de3b5b79fb2d3a2b3`
- Newavatar app Gradle: `NiraAvatar/app/build.gradle.kts` — blob `4ae16e8946e44879cb6e38be87aba0830bd96d87`
- Newavatar web page: `NiraAvatar/app/src/main/assets/index.html` — blob `aa4ed45165a709bfb455cd403d978ad6b71c72fe`
- Aadhini-AI manifest: `aadhini-android/src/main/AndroidManifest.xml` — blob `66cdf55ef01bf4d94b0a60f2763aa821833e65a2`
- Aadhini-AI app Gradle: `aadhini-android/build.gradle.kts` — blob `83ee9576d296ab44c02e448dae1a080f80be8dd4`
- Aadhini-AI activity: `aadhini-android/src/main/kotlin/ai/aadhini/android/ui/MainActivity.kt` — blob `66028fd0024cc48789ff3e1781cba7c9e85ce6e4`
- Aadhini-AI Gemini provider: `aadhini-android/src/main/kotlin/ai/aadhini/android/ai/GeminiProvider.kt` — blob `ef6c30314eda913e135bca814355cb81902ccd06`

## 3. Findings

### F-01 — Broad cleartext and mixed-content allowance in Newavatar

**Severity: P1**

Evidence:
- `NiraAvatar/app/src/main/AndroidManifest.xml:7` sets `android:usesCleartextTraffic="true"`.
- `NiraAvatar/app/build.gradle.kts:8-13` sets `minSdk = 24` and `targetSdk = 34`.
- `NiraAvatar/app/src/main/java/ai/nira/avatar/MainActivity.kt:37` sets `MIXED_CONTENT_ALWAYS_ALLOW`.
- `NiraAvatar/app/src/main/assets/index.html:123,357-365` configures and calls `http://127.0.0.1:8765/chat`.

The manifest opts the app into cleartext HTTP. Android's default for apps targeting API 28+ is to disallow cleartext, but this app explicitly opts in. The WebView additionally allows mixed content from its HTTPS app-assets origin. This is broader than a narrowly scoped development exception.

**Required remediation:** remove the broad cleartext opt-in; disallow mixed content; use an approved authenticated native transport or a verified HTTPS/pinned transport. A development-only localhost exception, if retained, must be isolated from release builds and must not carry production credentials or private data.

### F-02 — Gemini key stored in WebView localStorage and used directly by page JavaScript

**Severity: P1**

Evidence:
- `index.html:368-375` reads `nira_gemini_key` from `localStorage` and sends the key in the Gemini URL query string.
- `index.html:411-413` prompts for the Gemini key and persists it with `localStorage.setItem`.
- `MainActivity.kt:34-35` enables JavaScript and DOM storage.

The key is available to page JavaScript. The same page imports executable third-party scripts from jsDelivr (`index.html:7-9`) and references a remote Draco decoder (`index.html:201-202`). Third-party script execution in the page context increases the exposure of the same-origin localStorage value. Sending the API key in the URL also increases the chance of exposure in diagnostic/request metadata.

**Required remediation:** remove provider-key entry and provider calls from the WebView. Keep the UI as-is, but route requests through the Core/provider layer. Store any device-held credential using native Android Keystore-backed protection; do not expose secret bytes to JavaScript, localStorage, APK resources or logs. Prefer a server/Core-side provider credential store where the selected deployment model supports it.

### F-03 — WebView remote debugging is enabled unconditionally

**Severity: P1**

Evidence:
- `MainActivity.kt:30` calls `WebView.setWebContentsDebuggingEnabled(true)` without a build-type guard.

This is not restricted to a debug build in the inspected source. Remote inspection may expose page state and the stored localStorage key when a debugging session is available.

**Required remediation:** enable WebView debugging only for debuggable builds. Verify release APK runtime behaviour, not only source configuration.

### F-04 — Newavatar client does not implement the frozen Gateway request identity contract

**Severity: P1**

Evidence:
- `index.html:123` hardcodes `/chat` on port `8765`.
- `index.html:357-361` sends only `{ message, mode }`.
- No request authentication/signature, `request_id`, `conversation_id` or client identity field is present in that request body.

The current client call does not satisfy the WRK-05 contract requirements for caller identity, request correlation/idempotency and conversation isolation. No authenticated transport handshake is visible in the inspected client.

**Required remediation:** update the native transport adapter to construct the frozen request envelope and authenticate the client. Keep authoritative identity, mode, memory and idempotency checks in Core. Do not move those authorities into JavaScript.

### F-05 — Legacy Aadhini-AI prototype embeds Gemini key into BuildConfig

**Severity: P1**

Evidence:
- `aadhini-android/build.gradle.kts:17-20` creates `BuildConfig.GEMINI_API_KEY` from the `GEMINI_API_KEY` build environment variable.
- `GeminiProvider.kt:14-15,42-43` reads that field and puts the key in the Gemini request URL.
- `MainActivity.kt:26,179` constructs `AadhiniCore()` and calls `core.process(input)` directly.

If the environment variable is set at build time, the value is compiled into the APK's generated BuildConfig class. This legacy Android prototype calls its in-process Kotlin Core; the inspected activity does not call the Aadhini Gateway.

**Required remediation:** do not ship provider secrets in the APK. Remove direct provider access from the client app and use the approved Core credential boundary. Treat this source as a legacy prototype that must be reconciled before any code is reused.

### F-06 — Aadhini-OS main branch is not yet auditable as an Android transport client

**Severity: P1 — integration blocker, not a runtime vulnerability finding**

Evidence:
- The inspected `Aadhini-OS/main` Git tree has only `README.md`.
- The README itself states that Android implementation is staged.

No current Aadhini-OS manifest, Gradle config, MainActivity, API client, network-security config or target-SDK declaration was available to inspect. Therefore the intended master app's final transport path and timeout settings remain unknown. The old Aadhini-AI Kotlin app must not be silently treated as the new master app.

**Required remediation:** run the same transport/security review against the first actual Aadhini-OS Android implementation before merging a Gateway client.

### F-07 — Legacy Newavatar port configuration needs reconciliation

**Severity: P1 — configuration conflict**

Evidence:
- Newavatar uses `127.0.0.1:8765` in `index.html:123`.
- Previously captured device source identities show NiRa Core and Bridge v02 both configured for port `8765`, while Aadhini Core v3 is configured for `8766`.

This is a configuration-level port ownership conflict in the inspected architecture. No listener was running during the prior device audit, so this report does **not** claim a live port collision or live service failure.

**Required remediation:** freeze one authoritative port/transport map as part of WRK-06/WRK-05 integration. The Android client must not hardcode an undocumented legacy port.

### F-08 — SQLCipher is not present in the inspected Android dependency sets; Termux feasibility is unproven

**Severity: P1 — security acceptance blocker**

Evidence:
- Newavatar `app/build.gradle.kts:1-26` includes Activity KTX and WebKit only; no SQLCipher or encrypted-database dependency is declared.
- Aadhini-AI `aadhini-android/build.gradle.kts:45-72` declares OkHttp and UI/runtime libraries; no SQLCipher dependency is declared.
- The Aadhini-OS repository has no Android Gradle project on the inspected `main` branch.
- The six Termux Core/Bridge source files have captured file identity/hash evidence in the WRK-05.1 manifest, but their source contents and Python dependency manifests are not present in the accessible GitHub repository snapshot used for this audit.

The official SQLCipher Android library documents Android API 23+ support, including arm64-v8a. This makes the native Android integration technically plausible for the inspected minSdk 24/26 projects, but does not prove build, ABI, or device compatibility for our exact app.

Termux Python is a separate case. The Python `pysqlcipher3` package requires a system `libsqlcipher`; alternative `sqlcipher3` packages may ship platform wheels or require native compilation, but Android/Termux compatibility with the installed Python 3.13.13 and Termux toolchain has not been demonstrated. Do not mark Python/Termux SQLCipher as supported until a clean ARM64 proof-of-concept passes.

**Required remediation:** prove both candidate paths using disposable test databases only. Do not access, migrate, encrypt-in-place, or rewrite any current user database during feasibility testing.

## 4. Client and transport matrix

| Client | Current request/path | Auth / IDs | Timeout evidence | Credential handling |
|---|---|---|---|---|
| Newavatar WebView | `http://127.0.0.1:8765/chat` | No auth/signature; body only `message, mode`; no request/conversation ID | No explicit fetch timeout/deadline visible | Gemini key in WebView localStorage; key in URL query |
| Aadhini-AI legacy Kotlin app | In-process `AadhiniCore.process()`; direct Gemini HTTPS provider when selected | No Gateway client in inspected MainActivity | `OkHttpClient()` defaults; no explicit timeout/deadline configured in source | BuildConfig field from environment; Gemini key in URL query |
| Aadhini-OS master app | No implementation source on inspected main branch | Unknown | Unknown | Unknown |
| Termux Core v3 / Bridge v02 | Previously captured local source identity; no current service running | Current full request/auth implementation not re-read from source in this audit | Unknown from captured metadata | Python source/dependencies unavailable in Git snapshot |

## 5. Android Keystore feasibility

### Feasible on Android native side

Android Keystore is a viable native Android primitive for:
- a device-bound signing key for Gateway request authentication;
- a non-exportable wrapping key to protect random database encryption keys;
- separate wrapping keys for the main Core database and the Intimacy vault;
- requiring specified user/device authentication conditions where appropriate.

Android documentation confirms that Keystore key material can remain non-exportable and cryptographic operations are performed by the system. Hardware backing depends on device/hardware support and must be queried/tested; it must not be assumed for every key.

### Cross-process constraint

Android Keystore access is associated with the calling app identity/UID. The Termux app is a separate Android application identity from a future Aadhini APK. A key created in the Aadhini app's Keystore must not be assumed directly accessible from the Termux Python process.

Therefore, the selected architecture needs one of these verified boundaries:
1. a narrow native Android Keystore broker exposed to the Core through authenticated IPC, with no master-key export; or
2. an Android-owned storage/crypto component that handles encrypted DB operations while Core retains policy and data authority through its API; or
3. a separately provisioned Termux-owned Keystore identity, with a formally specified cross-process trust protocol.

Option 3 is not automatically equivalent to one Aadhini app identity and must not be silently substituted. Any IPC bridge must authenticate the caller, restrict operations, prevent replay and avoid returning raw wrapping keys.

## 6. SQLCipher feasibility matrix

| Runtime | Evidence-based status | Decision |
|---|---|---|
| Android native Kotlin | Official SQLCipher Android library documents API 23+ and arm64-v8a support. No dependency is currently declared in inspected app projects. | **Plausible; POC required.** |
| Termux Python 3.13.13 / ARM64 | Actual requirements/imports unavailable; no successful Termux wheel/build/import or encrypted DB test captured. | **Unverified; no production decision.** |
| Shared database between Android SQLCipher and Python SQLCipher | Not tested. Requires compatible SQLCipher format/version, key derivation parameters, page size, KDF settings, WAL behaviour and locking semantics. | **Do not assume interoperability. POC required.** |

The Python `pysqlcipher3` package documentation requires `libsqlcipher` to already be installed and its project README notes that it is no longer actively maintained. That is not a sufficient basis to adopt it in the Android/Termux runtime.

## 7. Recommended minimal remediation order (no source changes made)

1. **Credential boundary:** remove Gemini key storage/use from WebView JavaScript; remove BuildConfig/API key packaging from client APKs. Provider calls should be mediated by the approved Core credential boundary.
2. **Transport boundary:** native client → authenticated Gateway → Core. Use the frozen request ID, conversation ID, client identity and mode semantics. Do not allow JavaScript to call arbitrary local HTTP endpoints.
3. **Release WebView hardening:** debug-only WebView inspection, disallow mixed content, narrow navigation/resource origins, and bundle audited third-party assets locally or pin them with integrity controls.
4. **Host/Origin/CSRF controls:** strict loopback Host validation, approved Origin allowlist, JSON-only mutating routes, bounded request sizes, preflight policy, replay-resistant request authentication and clear rejection responses.
5. **Keystore bridge proof:** verify device-bound request signing and separate wrapped database keys through a narrowly scoped IPC design.
6. **Storage POC:** test Android SQLCipher and Termux Python SQLCipher independently on disposable databases; then test cross-runtime interoperability only if it is still required by the chosen architecture.
7. **Approval & audit:** Core verifies approval identity, expiry, parameter binding and one-time consumption; logs remain metadata-only.
8. **Build/device regression:** build and inspect release APK; verify no API secrets in APK, resources, assets, logs or WebView storage; run negative auth/Origin/replay tests.

No UI redesign is required for these remediations.

## 8. Required proof-of-concept tests

### Android-native Keystore
- Generate an ECDSA P-256 signing key and confirm sign/verify using the public key.
- Query key security level/hardware backing rather than assuming StrongBox/TEE.
- Generate a wrapping key and wrap/unlock a random DB key.
- Confirm app reinstall, backup/restore, key invalidation and unavailable Keystore behaviour fail closed.
- Confirm private key material is never exported or written to files/logs.

### Termux Python SQLCipher
- Use a disposable database in a new temporary directory only.
- Determine whether a compatible SQLCipher native library and Python binding can be built/imported on the actual Termux ARM64 + Python 3.13.13 environment.
- Record exact package version, compiler/toolchain, ABI, SQLCipher version and hashes.
- Create, encrypt, close, reopen and integrity-check a test DB; confirm ordinary sqlite3 cannot read plaintext tables.
- Test WAL, restart and backup/restore behaviour.
- Do not point tests at existing Aadhini/NiRa databases.

### Cross-process trust
- Verify the Termux process cannot directly open an Aadhini-owned Android Keystore key.
- Test the approved IPC broker using dummy messages and disposable key material.
- Confirm unauthorized app/client, bad signature, stale timestamp, repeated nonce and mismatched request ID are rejected.
- Verify no raw master key or DB key is returned through IPC or logged.

### Gateway / WebView
- Verify release builds have debugging disabled and mixed content disallowed.
- Verify invalid Host/Origin, missing/invalid signature, malformed JSON, replay and oversized requests fail closed.
- Verify requests contain stable request ID and conversation ID.
- Verify WebView JavaScript has no access to provider keys and cannot call an arbitrary backend.

## 9. Evidence limitations and explicit non-claims

- This audit did not access the Motorola device, Termux file contents, installed Python packages, Android Keystore state, SQLCipher runtime, databases, secrets or APK bytes.
- The WRK-05.1 source manifest proves file identity/hash for the captured Termux source files, not their source contents or dependency compatibility.
- No Termux service was started. This respects the manual-start/manual-stop project rule.
- No listener was running during the prior device audit; this report does not claim a live port conflict.
- No APK was built or installed, and no emulator/device tests were run.
- No runtime behaviour is labelled device-verified.
- No code, UI, database, key, build configuration, port or deployment setting was changed.
- The source audit is complete as a repository review. Keystore/SQLCipher runtime feasibility remains a proof-of-concept gate before production security approval.

## 10. External technical references

- Android Keystore system: https://developer.android.com/privacy-and-security/keystore
- Android network security configuration / cleartext policy: https://developer.android.com/privacy-and-security/security-config
- Android WebView security and JavaScript interface guidance: https://developer.android.com/develop/ui/views/layout/webapps/webview
- Android WebView debugging: https://developer.android.com/develop/ui/views/layout/webapps/debugging
- SQLCipher for Android official project and documented API/ABI support: https://github.com/sqlcipher/sqlcipher-android
- Python `pysqlcipher3` package requirements: https://pypi.org/project/pysqlcipher3/
