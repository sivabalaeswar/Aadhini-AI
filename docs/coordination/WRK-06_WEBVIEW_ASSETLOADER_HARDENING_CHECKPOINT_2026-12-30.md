# WRK-06 — WebViewAssetLoader hardening prototype checkpoint

**Date:** 30 December 2026  
**Aadhini-OS PR:** [#4](https://github.com/sivabalaeswar/Aadhini-OS/pull/4)  
**Branch:** `security/wrk06-webview-assetloader-hardening`  
**Base:** `develop` at `c67c1e4bad7ab4983d170c826421a74e9f650cf8`  
**Head:** `21dc6079e3185f3e3dc4b84aa3991835f3cb6084`

## Implemented in the isolated branch
- Added `androidx.webkit:webkit:1.14.0`.
- Replaced `file:///android_asset/aadhini_os.html` loading with `https://appassets.androidplatform.net/assets/aadhini_os.html` served through `WebViewAssetLoader`.
- Disabled WebView file and content access.
- Added exact appassets host/scheme/port/user-info validation for in-WebView navigation.
- External HTTPS top-level navigation requires a user gesture and is handed to an external activity.
- Kept the existing `AadhiniNative` JavaScript interface for current UI compatibility.

## Security limitations — not accepted as complete
- The HTML still loads remote Tailwind, Google Fonts and Lucide CDN resources. They execute in the app document context; therefore the legacy `addJavascriptInterface` is not approved for privileged IPC.
- Resource interception currently serves packaged app assets through the loader but does not yet enforce a complete local-only resource policy.
- No runtime instrumentation captured actual Origin/Host. No disposable HTTP endpoint or negative-origin/navigation test matrix exists yet.
- No TLS/certificate pinning, pairing, authenticated Gateway client, Core verifier integration or Gateway route integration was added.
- `usesCleartextTraffic=false` remains unchanged.
- No physical-device build/install test was performed in this work item.

## Verification status
- Source changes committed on isolated branch; PR #4 opened as DRAFT.
- CI run lookup immediately after PR creation returned no workflow runs. Build status is **PENDING / NOT VERIFIED**, not PASS.
- No live Core/Gateway process, port, database, key, secret or production APK was accessed or changed.

## Next required work
1. Vendor the required CSS/JS/font assets or remove external runtime dependencies; define a strict resource allowlist and content security policy.
2. Replace the legacy JavaScript interface with an origin-scoped message bridge (or otherwise prove a safe, narrowly scoped bridge design) before privileged operations.
3. Add instrumentation tests for appassets origin, same-origin requests, hostile top-level navigation, hostile subresources, iframes and bridge exposure.
4. Add a disposable endpoint to capture actual request Origin/Host and exercise negative cases; keep it isolated from live Gateway/Core.
5. Only after those checks, decide loopback HTTPS and certificate pinning. No production IPC integration before approval gates pass.

**Disposition:** WebViewAssetLoader migration prototype is implemented in source, but the security work package remains IN_PROGRESS. PR #4 stays OPEN/DRAFT. No production security sign-off.


## 30-Dec-2026 — origin-scoped Android WebMessage bridge update

The same isolated Aadhini-OS PR #4 now removes `addJavascriptInterface` / `@JavascriptInterface` and uses AndroidX `WebViewCompat.addWebMessageListener` restricted to the exact `https://appassets.androidplatform.net` origin. Kotlin rejects messages not from the exact origin or not from the main frame, dispatches only six fixed native UI actions, and returns correlated JSON replies. The HTML caller now uses an asynchronous request/reply wrapper with a five-second timeout; the previous synchronous bridge calls were removed from the inspected call path.

Static source checks confirm: no legacy JavaScript interface remains; exact-origin + main-frame checks exist; the action dispatcher has a fixed allowlist; HTML bridge requests use `postMessage`. This is source inspection only, not runtime proof. Remote Tailwind, Google Fonts and Lucide CDN assets remain in the document. Since remote scripts execute in the same trusted document, the message bridge must not be treated as safe for privileged IPC until third-party runtime assets are removed or otherwise fully controlled and the resource policy is enforced. No instrumentation/Origin capture tests or physical-device tests were run. CI lookup still returned no workflow run. PR #4 remains OPEN/DRAFT; production security sign-off NOT GRANTED.


## 30-Dec-2026 — WebView local-resource isolation implementation checkpoint

Aadhini-OS PR #4, branch `security/wrk06-webview-assetloader-hardening`, now contains an isolated local-resource implementation. The HTML no longer references Tailwind CDN, Google Fonts or Lucide CDN. Exact versions Tailwind CSS 3.4.17 and Lucide 0.474.0 are declared in `package.json`; a Gradle `preBuild` task invokes `scripts/build-web-assets.sh` to generate local `tailwind.css` and copy the Lucide UMD bundle into app assets. Node.js 22 is configured in the branch CI workflow. Generated dependencies are gitignored.

The document CSP now defaults to deny, limits scripts/styles to same-origin plus inline content required by the legacy HTML, restricts images/fonts to same-origin/data, and denies network connections, frames, objects, base URI and form submissions. WebView request interception returns HTTP 403 for non-appassets origins and unknown paths; only same-origin `/assets/` resources are eligible for AssetLoader. Top-level navigation is narrowed to the exact local HTML entry point; external HTTPS navigation still requires a user gesture and opens externally. Global `usesCleartextTraffic=false` remains unchanged.

An Android instrumentation test was added to assert removal of remote runtime references, presence of CSP/local asset references, appassets document origin, the main-frame message bridge and local Lucide runtime. Android CI workflow was updated to include `develop` PRs and an API 35 emulator test step. **No workflow run is currently returned for the latest PR head**; the workflow changes exist only on the draft PR branch, while the current base workflow still only triggers pull requests targeting `main`. Therefore build and instrumentation results are NOT VERIFIED. No physical Motorola device test was performed.

Known limitations: legacy inline scripts, event handlers and dynamic style attributes require CSP `'unsafe-inline'`; a nonce/hash refactor is still required before privileged IPC. The local build pins direct npm package versions but does not yet commit a lockfile, so transitive dependency reproducibility remains incomplete. Runtime-rendered Tailwind utility coverage and visual parity are unverified. PR #4 remains OPEN/DRAFT. No Gateway client, TLS/pinning, pairing, Core/Gateway integration, live service, port, DB, key, secret or production APK was touched. Production security sign-off remains NOT GRANTED.


## Latest source/test checkpoint — 30-Dec-2026

PR #4 head is now `80f01e3868f11a8fe0b18b915c732b0a4f391d68`. The Android source registers the origin-scoped WebMessageListener before loading the first document. The instrumentation test checks the appassets origin, bridge object, local Lucide runtime/icons, generated CSS/JS assets, absence of external CDN URLs, CSP presence and rejection of a remote fetch. The workflow file on the PR branch now targets `develop` pull requests and includes an API 35 emulator test step, but the base `develop` workflow still has the old `main`-only PR trigger. Latest commit workflow lookup returned no runs and combined status returned no statuses. CI and physical device results are NOT VERIFIED.


## Final branch checkpoint refresh — 30-Dec-2026

Aadhini-OS PR #4 latest head: `80f01e3868f11a8fe0b18b915c732b0a4f391d68`, OPEN/DRAFT, base `develop`. Added `THIRD_PARTY_NOTICES_WEBVIEW.md`. Current changed-file set includes local Tailwind/Lucide build tooling, CSP and request interception, instrumentation test source, and coordination documentation. Latest workflow run lookup and combined commit status both returned empty results. The base `develop` workflow still only triggers PRs targeting `main`, so the branch's revised workflow trigger cannot validate this PR before a base-workflow change. No CI or physical-device validation is claimed.
