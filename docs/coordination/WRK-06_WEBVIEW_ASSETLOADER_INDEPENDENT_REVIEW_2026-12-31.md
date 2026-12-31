# WRK-06 — WebViewAssetLoader independent review checkpoint

**Date:** 31 December 2026 (Asia/Kolkata)  
**Aadhini-OS PR:** [#4](https://github.com/sivabalaeswar/Aadhini-OS/pull/4)  
**Reviewed branch:** `security/wrk06-webview-assetloader-hardening`  
**Reviewed head:** `80f01e3868f11a8fe0b18b915c732b0a4f391d68`  

## Scope

Read-only review of the current Aadhini-OS PR #4 source, its Android manifest, WebView activity, HTML/CSP, asset build configuration, instrumentation test source, PR metadata and Actions run 52768165599. No app source was modified.

## Positive findings

- WebViewAssetLoader is used for the appassets HTTPS-style origin.
- File/content access and mixed content are disabled; global `usesCleartextTraffic=false` is preserved.
- The message bridge is registered before first load, restricted to the exact appassets origin and main frame, and dispatches a fixed set of six existing device/settings actions.
- External CDN references were removed from the reviewed HTML; Tailwind/Lucide are packaged locally.
- The reviewed document CSP denies network connections, frames, objects, base URI and form submissions.
- Top-level external navigation requires an HTTPS URL and a user gesture, and is opened outside the WebView.

## Findings / disposition

1. **CI is not green.** Contrary to the current PR body and older status notes, Actions run [52768165599](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52768165599) exists for the PR merge ref. `assembleDebug` succeeded, but the API 35 emulator instrumentation step failed because the emulator never booted (`Timeout waiting for emulator to boot`; repeated `adb: device 'emulator-5554' not found`). This is an infrastructure/emulator startup failure, not evidence that the instrumentation assertions passed or failed.
2. **CSP remains transitional.** `script-src` and `style-src` include `'unsafe-inline'`. The current legacy HTML has inline scripts, event handlers and dynamic styles. Privileged IPC must remain blocked until these are refactored and CSP can remove unsafe-inline, or an independently reviewed equivalent strict policy is demonstrated.
3. **Dependency reproducibility is incomplete.** `scripts/build-web-assets.sh` runs `npm install --package-lock=false`; package versions are direct-pinned but transitive dependencies are not lockfile-pinned.
4. **Coverage gap.** Current instrumentation source checks the document origin, local assets, bridge/Lucide presence and CSP-blocked remote fetch. It does not yet prove iframe isolation, hostile top-level navigation denial, unexpected subresource-origin rejection, or request Origin/Host at a disposable endpoint.
5. **Runtime evidence absent.** No physical Motorola test or visual-parity evidence is present. No actual Gateway HTTP request exists in the current app source, so appassets Origin is not yet observed on a real Gateway request.
6. **Transport/security integration absent.** No TLS/pinning, Android Gateway client, pairing, signed HTTP request, Core verification or Gateway forwarding is implemented.

## Required next steps

- Fix or replace the emulator runner environment and obtain a successful exact-head build + instrumentation run.
- Add and commit a reproducible npm lockfile; use deterministic install.
- Add iframe, hostile navigation, unexpected subresource and disposable Origin/Host tests.
- Verify local assets and UI parity on the Motorola device.
- Remove `unsafe-inline` before any privileged IPC is considered.
- Only then decide loopback TLS/pinning and implement a native authenticated Gateway client on a separate isolated branch.

## Safety / decision

This is a source and CI evidence review only. No live service, port, DB/WAL/SHM, secret, key, device, APK install/rollout or production source was touched. PR #4 remains OPEN/DRAFT. **WebView hardening is NOT ACCEPTED yet; authenticated IPC integration remains blocked. Production security sign-off remains NOT GRANTED.**


## Follow-up execution — CI trigger unblock attempt

Aadhini-OS base branch `develop` workflow was inspected and confirmed to trigger pull requests only for `main`. A separate workflow-only draft PR [Aadhini-OS #5](https://github.com/sivabalaeswar/Aadhini-OS/pull/5) was created on branch `ci/wrk06-webview-develop-pr-trigger` at `f81e61a62a27a1a34a1064024c403c581993948b`. It changes only `pull_request.branches` to include `develop`. This is intentionally not merged; owner review/merge is required before PR #4 can receive the new base-workflow trigger.

Aadhini-OS PR #4 description and issue discussion were updated with the exact CI result and the PR #5 dependency. No fresh CI run can be triggered for PR #4 until PR #5 is merged by the repository owner. This checkpoint therefore remains blocked on that owner-controlled merge and a subsequent exact-head CI run.
