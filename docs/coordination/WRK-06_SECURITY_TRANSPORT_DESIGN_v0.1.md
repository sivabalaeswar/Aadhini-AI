# WRK-06 — Security, Authentication & Android Transport Design v0.1

**Status:** Organizer security design baseline; selected Keystore and disposable SQLCipher feasibility gates have owner-reported physical-device PASS evidence on Motorola Edge 60 Pro / Android 17 / API 37. Authenticated IPC, remaining lifecycle cases, integrated negative tests and production security sign-off remain pending.  
**Parent contract:** WRK-05 final reconciliation pack.  
**Tracking issue:** [WRK-06 #12](https://github.com/sivabalaeswar/Aadhini-AI/issues/12).  
**Source evidence prerequisite:** [WRK-05.1 #11](https://github.com/sivabalaeswar/Aadhini-AI/issues/11).

## 1. Security objectives

Protect Aadhini's local Gateway/Core from other local applications, hostile browser/WebView origins, replay, approval forgery, secret extraction, database theft and cross-scope Intimacy leakage.

Security properties:
1. Only paired, authenticated Aadhini clients may invoke protected Gateway/Core operations.
2. Core—not UI, Gateway or Bridge—authorizes approvals and sensitive mutations.
3. Sensitive persisted data is encrypted at rest; Intimacy uses a separate store and separate key.
4. Sensitive operations are replay-resistant and bound to exact request/action parameters.
5. Logs and errors disclose metadata only.
6. If authentication, key custody or encryption cannot be verified, fail closed. Never silently downgrade to unauthenticated or plaintext storage.

## 2. Threat model

| Threat | Primary control | Authority |
|---|---|---|
| Another local app calls loopback Gateway | Device-bound signed client requests; strict Host/Origin; loopback-only bind | Core verifies client; Gateway enforces transport |
| Browser/WebView CSRF or cross-origin request | Exact Origin allowlist, Host validation, JSON-only mutation requests, restricted OPTIONS/CORS | Gateway |
| Replayed signed request | Timestamp + one-time nonce + request_id idempotency | Core |
| Forged/replayed approval | Authenticated actor, exact operation hash, expiry, atomic one-time consumption | Core |
| Malicious or compromised Bridge | Bridge advisory-only; no authoritative records or execution | Core |
| Database file copied from device | SQLCipher or verified equivalent; separate vault key; Keystore-protected key material | Core/storage |
| Intimacy content leaks to standard modes | Separate encrypted store/key; scope-checked retrieval; no raw cross-vault promotion | Core |
| API key leaked from APK/WebView/log | Server-side secret storage, no APK/localStorage secrets, metadata-only logs | Core/Android |
| Gateway/Core unavailable | Honest 503/504; no fake success; same-ID recovery | Gateway/Core |

Threat model assumes an unrooted supported Android device and a locally running, manually started Termux/Core process. Root compromise or full device compromise is outside the protection guarantee; the system must document this limitation.

## 3. Local client authentication — selected target

### 3.1 Device-bound signing identity

- Android app creates an ECDSA NIST P-256 key pair using Android Keystore.
- Private key is non-exportable and used only for SHA-256 signing.
- Public key is registered with Core during an explicit one-time pairing flow. Core binds it to a stable `client_id` and owner account/device record.
- Revocation is authoritative in Core. A revoked/unknown client is denied.
- Gateway validates header structure and forwards the signed envelope; Core verifies signature against the registered public key before authorizing the request.
- Pairing must use a one-time, short-lived owner-controlled code/challenge; no hardcoded shared secret or API key is embedded in the APK.

Android's official `KeyGenParameterSpec` reference provides a NIST P-256 ECDSA signing example and supports restricting key purposes/digests. See [Android KeyGenParameterSpec](https://developer.android.com/reference/android/security/keystore/KeyGenParameterSpec) and [Android Keystore system](https://developer.android.com/privacy-and-security/keystore).

#**Device-scoped signature-format evidence (30-Dec-2026):** On the owner's Motorola Edge 60 Pro / Android 17, the disposable POC generated an Android Keystore ECDSA P-256 / SHA256withECDSA DER signature and exported only the public key, fixed message and signature. The owner-reported Termux Python verifier returned `ANDROID_DER_SIGNATURE_VERIFY=PASS` and `TAMPERED_MESSAGE_REJECTED=PASS`; private key was not exported and production data was not touched. This establishes DER/P-256 signature interoperability for the exact POC vector and tested device/runtime only. It does not verify signing of the canonical IPC request envelope, pairing, request freshness/replay, actual Origin, TLS/pinning or live Gateway/Core integration. See [Aadhini-OS PR #3](https://github.com/sivabalaeswar/Aadhini-OS/pull/3), head `3f0fb5b8b33c495b436bd4b051a74ac8e533aad2`, [Actions run 52696416671](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52696416671).

## 3.2 Signed request envelope

Each protected request carries:
- `client_id`
- `timestamp`
- `nonce` (cryptographically random, single-use)
- `request_id`
- HTTP method
- canonical path + query
- SHA-256 hash of exact request body
- ECDSA signature over the canonical envelope

An isolated implementation-contract proposal is recorded in WRK-06 POC PR #18; it is a reviewable protocol candidate, not production approval. The proposed headers are:
- `X-Aadhini-Client-ID`
- `X-Aadhini-Timestamp` (Unix seconds, decimal)
- `X-Aadhini-Nonce` (base64url without padding; at least 128 bits of entropy)
- `X-Aadhini-Request-ID`
- `X-Aadhini-Body-SHA256` (lowercase SHA-256 hex of the exact raw body bytes)
- `X-Aadhini-Signature` (standard Base64 of DER ECDSA P-256 signature)

The server derives the uppercase HTTP method and exact raw origin-form path + query; it must not trust client-supplied method/path fields. The signed bytes are ASCII: prefix `AADHINI-IPC-V1\\n`, followed by client_id, timestamp, nonce, request_id, method, exact path + query, and body_sha256 in that order, each followed by LF. The request-target is retained as received rather than silently normalized; reject non-origin-form targets, fragments, backslashes, dot segments and malformed/lowercase percent escapes. Android KeyStore SHA256withECDSA uses the DER ECDSA signature representation expected by the verifier. Pairing POC default is a one-time 180-second token, with 300 seconds as its maximum lifetime; Core stores only its hash.

This candidate contract must be reconciled with the actual Android client and HTTP stack before live use. The POC does not implement an Android client, prove Termux dependency availability, supply TLS/pinning or authorize a runtime change. Signature verification remains mandatory for every protected mutation and sensitive read.

### 3.3 Freshness and replay

- Timestamp acceptance window: ±60 seconds.
- Nonce is single-use and retained by Core for at least 5 minutes (or until after the maximum accepted timestamp/replay window).
- A retry creates a fresh timestamp/nonce/signature but retains the same logical `request_id`.
- Core idempotency prevents repeated side effects when the same signed logical request is retried.
- Invalid signature, stale timestamp, unknown client or reused nonce is rejected before capability execution.
- Client key revocation is checked at authorization time; cached trust must not outlive the revocation policy.

## 4. Gateway and WebView transport

### 4.1 Listener and Host protections

- Gateway binds only to `127.0.0.1` / loopback. Never bind to `0.0.0.0` or LAN interfaces for the initial local deployment.
- Validate Host against the exact configured loopback host/port; reject userinfo, unexpected hostnames, forwarded-host tricks and non-loopback values.
- Parse upstream URLs structurally; reject userinfo URLs such as `http://127.0.0.1:8766@evil.example`.
- Do not trust client-supplied IP, package name or `client` string as authentication.

### 4.2 Origin, CSRF, Content-Type and CORS

- Mutating routes require `Content-Type: application/json` and a valid signed request.
- Accept only the exact app/WebView Origin(s) discovered from the selected Android client source. No wildcard `*` CORS.
- Reject absent/disallowed Origin for browser/WebView mutation traffic unless the verified native-client transport uses a separately authenticated path.
- OPTIONS preflight returns only the minimal allowlisted methods/headers for an approved Origin. Preflight never performs a mutation and never grants authentication.
- Reject unsupported methods and unexpected content types consistently.
- Legacy routes must not bypass signed-client validation or Core authority.

### 4.3 Local channel confidentiality and integrity

- Preferred target is HTTPS on loopback with a per-install Gateway certificate pinned during pairing. Android trusts only the pinned certificate; no trust-all certificate handler.
- If HTTPS pinning cannot be established for the actual Termux deployment, a temporary loopback HTTP fallback may be used only for isolated development tests, never as a production security claim. Signed requests remain mandatory but do not by themselves protect response confidentiality/integrity.
- Android cleartext exceptions, if any, must be narrowly scoped to loopback and documented in Network Security Config. No global `usesCleartextTraffic=true`.
- Verify the actual Android HTTP client/WebView path, base URL, CORS requirements and timeout from source before configuring transport.
- Gateway overall deadline remains 60 seconds; target Android read timeout is at least 65 seconds.

## 5. Approval authority and execution protection

Core validates all of the following before dispatch:
1. Authenticated client and owner/approver identity.
2. Approval ID exists and is pending.
3. Approval is within its 10-minute default expiry.
4. Exact task/schedule occurrence, action type, canonical parameter hash and request identity match.
5. Decision has not been rejected, revoked or consumed.
6. Approval is atomically consumed once at dispatch.
7. Current Core policy still permits execution.
8. Android adapter independently checks OS runtime permission immediately before the protected operation.

A repeated same-ID approval decision returns the stored result without repeating dispatch. A changed action/parameter set requires a new approval. Core records success only after a correlated adapter result.

## 6. Encryption and key custody

### 6.1 Storage boundary

- Main Core database: Global Personal Memory, standard conversations, five standard-mode partitions, approved Character Identity, tasks, schedules, approvals and metadata-only audit.
- Separate Intimacy vault: Intimacy conversations and memories only, with a different encryption key.
- No raw Intimacy transcript or key is exposed to a standard-mode process/context.
- Sensitive persistent data is encrypted at rest. SQLCipher is the preferred SQLite implementation, subject to runtime compatibility testing.
- No plaintext production fallback. If key retrieval or encryption fails, writes fail closed; an existing encrypted vault is never recreated as empty merely because a key is temporarily unavailable.

### 6.2 Key handling

- Android Keystore protects wrapping keys or signing private keys; app code never exports Keystore private signing material.
- Database encryption keys are generated randomly, versioned and wrapped/protected by an appropriate Keystore-backed mechanism.
- Main DB and Intimacy vault use separate keys; Intimacy key is released only after explicit authenticated Intimacy unlock.
- Key rotation is versioned and tested with encrypted backups before migration.
- No keys in source code, APK assets, Git, logs, shared preferences, WebView localStorage or plain `.env` committed files.
- Termux Python Core's ability to use Android Keystore remains **unproven**. A disposable Android ↔ Termux SQLCipher file-format/read-write round-trip has passed for the exact tested public POC passphrase/configuration, but this does not prove production key custody or that Termux can directly use the Android app's Keystore key. A proof must establish whether secure key operations can be brokered safely to Termux or whether sensitive DB ownership must move behind a native Android storage component.
- If Python/Termux cannot satisfy the key custody requirement, do not weaken the policy; change the storage integration design before production use.

The current SQLCipher Android library documentation states support for Android API 23+ and arm64-v8a, among other ABIs. This is evidence for Android-native compatibility only, not proof that the existing Python/Termux Core runtime has a working SQLCipher binding. See [SQLCipher for Android](https://github.com/sqlcipher/sqlcipher-android). Android Keystore key material management remains an application integration responsibility; see [Android Keystore](https://developer.android.com/privacy-and-security/keystore).

## 7. API/provider secrets

- Provider API keys are held only by the server/Core-side secure credential provider.
- Android client sends no provider API key in chat requests.
- Remove any key from APK constants, build config, assets, WebView storage, logs and crash reports.
- Secret retrieval is scoped to the operation and never returned to Gateway clients.
- Rotation/revocation is supported without publishing a new APK where feasible.
- Existing secret exposure, if discovered during later audit, triggers separate key rotation and incident handling; do not print the value in reports.

## 8. Logging, errors and privacy

Allowed audit metadata:
- opaque `request_id`, `client_id`, `task_id`, `approval_id`, `execution_id`;
- event type, timestamp, component, prior/new state, safe result code and policy version.

Forbidden in logs:
- chat text, raw memory, Intimacy content, secrets, API keys, passwords, full task parameters, approval payloads, database paths or raw SQL/provider exceptions.

Use the canonical WRK-05 error envelope; all errors include a correlation ID. Redact upstream exceptions. Health endpoints reveal service status only—not private conversation IDs, Intimacy active state, credentials or key material.

## 9. Implementation work packages

1. **SEC-01 Client identity & pairing:** Android Keystore signing key, owner-controlled one-time pairing, Core registry/revocation, signature validation.
2. **SEC-02 Gateway transport hardening:** loopback-only binding, Host validation, Origin/CSRF, Content-Type, OPTIONS/CORS, TLS/pinning or explicitly limited development fallback.
3. **SEC-03 Approval hardening:** actor authentication, exact action hash, expiry, one-time consumption, replay/concurrency tests.
4. **SEC-04 Storage encryption proof:** SQLCipher support on native Android and Python/Termux, separate vault keys, Keystore integration, backup/key-loss/rotation behavior.
5. **SEC-05 Secret handling & audit:** remove APK/WebView keys, configure secure provider credentials, metadata-only logging and redaction.
6. **SEC-06 Device and integration verification:** actual Android client path, timeout, cleartext/CORS configuration, negative security tests and separately approved live pilot.

## 10. Required acceptance tests

- Unpaired, unknown, revoked, invalid-signature, stale-timestamp and replayed-nonce clients are denied.
- Re-signing a retry with a fresh nonce but same request ID cannot duplicate a mutation.
- Disallowed Host/Origin, userinfo URL, malformed JSON, non-JSON mutation and unapproved OPTIONS origin are rejected.
- No wildcard CORS, no global cleartext trust, no LAN listener.
- Approval by wrong actor, expired approval, modified parameter hash, replayed or consumed approval cannot execute.
- Permission denial/revocation on Android blocks platform action even when Core approval exists.
- SQLCipher encrypted DB opens only with the correct key; wrong/missing key fails closed and does not recreate empty data.
- Main DB and Intimacy vault keys are distinct; standard-mode query cannot access Intimacy DB or content.
- Key rotation and backup restore work on disposable copies; no live user DB is used in tests.
- Synthetic canary secrets and raw Intimacy text are absent from APK, WebView storage, logs, health, errors and standard DB.
- Android read timeout supports the 60-second Gateway deadline.
- Mocked, local HTTP, fixture and physical-device evidence are reported as separate tiers.

## 11.1 Current authenticated IPC topology gate — 30 December 2026

The owner has confirmed that Termux is installed only on the Motorola Edge 60 Pro phone currently used for this conversation. Same-device topology is therefore confirmed and loopback-only is the candidate transport; cross-device LAN is not required for this setup. The latest read-only review still found no verified authenticated GatewayClient in Aadhini-OS develop, and the inspected Gateway G1 source is localhost-only but not proven deployed.

Implementation remains **BLOCKED pending fresh on-device evidence**: capture current Core/Gateway source hashes, worktree branch/HEAD, Android build/version and listener ownership on the Edge 60 Pro. Do not expose a LAN listener, change ports or start services. This update does not invalidate the separate disposable SQLCipher feasibility PASS results.

## 11. Non-authorization and next gate

This document is a security design baseline, not approval to change runtime code, databases, keys, ports, APK or production settings. WRK-05.1 source identity capture and read-only schema evidence come first. Then run an isolated feasibility proof for Android Keystore + SQLCipher with the actual selected Core runtime. Only after that should SEC-01–SEC-05 implementation branches be opened.

Existing UI stays frozen. Termux services are never 24/7; start only for a named approved test and stop immediately afterwards.


## 8. Latest implementation checkpoint (30-Dec-2026)

- Aadhini-AI authenticated IPC verifier POC: [PR #18](https://github.com/sivabalaeswar/Aadhini-AI/pull/18), branch `security/wrk-06-authenticated-ipc-poc`, latest head `5258e09003e4c398e6a9253137be4dbcaf4241f9`, OPEN + DRAFT. 23/23 local tests PASS, GitHub Actions run [52694995614](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/52694995614) SUCCESS, owner-reported Termux 23/23 PASS using Python 3.13.13 / cryptography 48.0.1. POC remains isolated and is not wired to live Core/Gateway or Android apps.
- Android Keystore disposable POC: [Aadhini-OS PR #3](https://github.com/sivabalaeswar/Aadhini-OS/pull/3), branch `security/wrk-06-android-keystore-poc`, latest head `3f0fb5b8b33c495b436bd4b051a74ac8e533aad2`, OPEN + DRAFT. Actions run [52696416671](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52696416671) SUCCESS; artifact ID `18218216637`. Owner-reported physical Android Keystore DER ECDSA P-256 signature verification and tamper rejection in Termux PASS. Owner reports that the dedicated disposable POC test key and exported JSON vector were deleted after verification.
- Neither PR is merged. Parent WRK-06 #12 and child WRK-06B #14 remain OPEN. Production security sign-off remains NOT GRANTED.
- Next gate: implement Android Keystore signing of the canonical IPC request envelope and native client on an isolated disposable branch. Resolve exact Origin and loopback TLS/certificate pinning before protected-route integration. Then implement Core verification + Gateway forwarding and integrated negative tests in isolation.
- Owner standing authorization: routine, low-risk, reversible project work, isolated implementation/testing, documentation and GitHub checkpointing may proceed without repeated approval. This does not override platform/tool restrictions or explicit confirmation gates for materially consequential/irreversible actions.


## 3.3 Android canonical request signing POC — 30 December 2026

A separate disposable extension in Aadhini-OS PR #3 now creates a dedicated Android Keystore ECDSA P-256 signing alias and signs the v0.1 canonical envelope bytes in this exact order: protocol prefix, client_id, Unix timestamp, base64url nonce, request_id, uppercase HTTP method, exact origin-form path/query and lowercase SHA-256 of the exact raw body, each LF-terminated. It uses Android `SHA256withECDSA`, producing DER signature bytes. The vector is exported through Android's Storage Access Framework and includes the public X.509 DER key, body bytes, metadata and signature only; private key export is not implemented. A dedicated key-deletion control is provided.

- Android POC code commit: `8124dd120c99a39acb41cb558c1361c985efa56e`.
- Android build run: [52758339720](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52758339720), pending at the time of this checkpoint; refresh before claiming build success.
- Aadhini-AI PR #18 adds `verify_android_ipc_vector.py` and four tests that validate canonical bytes, P-256 public key, DER signature and body-tamper rejection. [Actions run 52758377245](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/52758377245) succeeded with 27 tests, OK.
- Physical Motorola export + Termux verification of the Android-generated canonical vector remains pending.

**Scope boundary:** this is an offline signature interoperability POC, not an HTTP client or pairing UI. It does not select the real Origin, implement TLS/certificate pinning, protect responses, register a production client, wire Gateway/Core routes, or authorize production use. Keep both PRs OPEN/DRAFT until their scoped reviews and physical evidence are complete. Production security sign-off remains NOT GRANTED.


## 30-Dec-2026 — Android canonical IPC vector physical verification PASS

Owner-reported physical Motorola Edge 60 Pro / Termux run of `verify_android_ipc_vector.py` against `wrk06_canonical_ipc_vector.json` returned:

- `ANDROID_CANONICAL_REQUEST_SIGNATURE_VERIFY=PASS`
- `TAMPERED_BODY_REJECTED=PASS`
- `PUBLIC_KEY_CURVE=P-256`
- `SIGNATURE_ENCODING=DER`
- `PRIVATE_KEY_EXPORTED=NO`
- `PRODUCTION_DATA_TOUCHED=NO`
- `OVERALL=PASS`

Accept this as physical-device verification of Android Keystore P-256 canonical-envelope signing interoperability with the isolated Python verifier, including body-tamper rejection, for this exact device/runtime and disposable vector. It does not establish live HTTP IPC, pairing, Origin, TLS/certificate pinning, response protection, Core/Gateway integration, or production readiness. Keep PRs OPEN/DRAFT and production security sign-off NOT GRANTED.


## 30-Dec-2026 — Android WebView request-path source audit

Read-only Aadhini-OS `develop` source review at `c67c1e4bad7ab4983d170c826421a74e9f650cf8` identifies the current UI path as `file:///android_asset/aadhini_os.html` → existing `AadhiniNative` JavaScript interface → Kotlin `MainActivity.AndroidBridge`. The bridge currently exposes device/cellular telemetry, permission request and Android settings intents; no Gateway HTTP client is present. The HTML contains no `fetch(`, XMLHttpRequest, WebSocket, localhost, port 8768 or Origin handling; it references external Tailwind, Google Fonts and Lucide resources. The manifest has INTERNET permission and `usesCleartextTraffic=false`.

**Disposition:** source mapping is complete, but no actual Gateway request exists from which to verify runtime Origin/Host. Do not assume the Python POC's appassets Origin is the current app Origin. Do not add privileged IPC to the current file-origin WebView or enable global cleartext. Next gate is an isolated WebViewAssetLoader/appassets-origin hardening prototype, with strict navigation/bridge/resource allowlists and a disposable endpoint to measure actual Origin/Host and negative cases; only then decide loopback TLS/pinning and implement the authenticated native client. Full evidence: `docs/coordination/WRK-06_ANDROID_WEBVIEW_REQUEST_PATH_AUDIT_2026-12-30.md`.

No device, Termux process, live service, port, production DB, key, secret or APK was touched. Production security sign-off remains NOT GRANTED.


## 30-Dec-2026 — WebViewAssetLoader prototype checkpoint

Aadhini-OS isolated branch `security/wrk06-webview-assetloader-hardening` @ `21dc6079e3185f3e3dc4b84aa3991835f3cb6084`, draft [PR #4](https://github.com/sivabalaeswar/Aadhini-OS/pull/4): AndroidX WebKit 1.14.0; local asset served from `https://appassets.androidplatform.net/assets/aadhini_os.html`; file/content access disabled; exact appassets top-level navigation allowlist; external HTTPS top-level navigation requires a user gesture and opens outside the WebView. Global cleartext remains disabled.

This is a prototype only. Remote CDN scripts/styles remain and the legacy `addJavascriptInterface` is not approved for privileged IPC. No strict resource allowlist/CSP, origin-scoped bridge, runtime Origin/Host measurement, disposable endpoint, negative instrumentation matrix, TLS/pinning, authenticated client or Core/Gateway integration is complete. CI was not yet visible at the first lookup; physical-device validation was not performed. See `WRK-06_WEBVIEW_ASSETLOADER_HARDENING_CHECKPOINT_2026-12-30.md`. Keep PR #4 OPEN/DRAFT and production security sign-off NOT GRANTED.


## 30-Dec-2026 — origin-scoped Android WebMessage bridge update

The same isolated Aadhini-OS PR #4 now removes `addJavascriptInterface` / `@JavascriptInterface` and uses AndroidX `WebViewCompat.addWebMessageListener` restricted to the exact `https://appassets.androidplatform.net` origin. Kotlin rejects messages not from the exact origin or not from the main frame, dispatches only six fixed native UI actions, and returns correlated JSON replies. The HTML caller now uses an asynchronous request/reply wrapper with a five-second timeout; the previous synchronous bridge calls were removed from the inspected call path.

Static source checks confirm: no legacy JavaScript interface remains; exact-origin + main-frame checks exist; the action dispatcher has a fixed allowlist; HTML bridge requests use `postMessage`. This is source inspection only, not runtime proof. Remote Tailwind, Google Fonts and Lucide CDN assets remain in the document. Since remote scripts execute in the same trusted document, the message bridge must not be treated as safe for privileged IPC until third-party runtime assets are removed or otherwise fully controlled and the resource policy is enforced. No instrumentation/Origin capture tests or physical-device tests were run. CI lookup still returned no workflow run. PR #4 remains OPEN/DRAFT; production security sign-off NOT GRANTED.
