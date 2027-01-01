# WRK-06 — 1 January 2027 Recovery Checkpoint

**Checkpoint date:** 2027-01-01 (Asia/Kolkata)  
**Status:** IN_PROGRESS — isolated security remediation only; production sign-off NOT GRANTED.

## Exact stop point

The immediate active implementation point is Aadhini-OS draft PR #11:
- PR: https://github.com/sivabalaeswar/Aadhini-OS/pull/11
- Branch: `security/wrk06-externalize-inline-script`
- Head: `b0e6a62cce96718d59fa47b785db99959470f1d8`
- Base: PR #4 head `73018d8a443d8ed78c52c2463ee539d453c1615b`
- State: OPEN / DRAFT / unmerged.

## Verified PR #11 source state

- Inline application JS and CSS moved to same-origin local assets.
- Inline script blocks: 0; inline style blocks: 0.
- CSP `style-src 'self'` is in place.
- CSP still contains `script-src 'self' 'unsafe-inline'` because 36 inline event attributes remain (33 onclick, 1 onpointerdown, 2 onsubmit).
- The delegated event-handler migration has NOT been implemented or committed.
- No merge, deployment, production APK rollout, live service/port, production DB/key, or physical device change occurred.

## Exact-head CI result

PR workflow run 53142069861 on the above head is **FAILURE**. Job 164561865052 shows:
- local WebView script/CSP source check: PASS;
- Gradle debug APK build: PASS;
- Android emulator instrumentation: FAIL because `emulator-5554` was not found and the runner timed out waiting for emulator boot;
- artifact upload: skipped after instrumentation failure.

This is an emulator infrastructure failure, not an Android compile failure. It is not a passing instrumentation result.

## Related WRK-06 evidence — still separate POCs

- Aadhini-OS PR #4: OPEN, not draft, head `73018d8a443d8ed78c52c2463ee539d453c1615b`. WebViewAssetLoader/local resource isolation source is in place. Owner-supplied Motorola Edge 60 Pro / Android 17 instrumentation evidence: 2 tests, 0 failures, 0 errors, 0 skipped, covering resource isolation/navigation only. Latest hosted emulator run failed to boot emulator; do not describe hosted instrumentation as PASS.
- Aadhini-OS PR #3: OPEN / DRAFT, isolated Android Keystore POC; canonical request signing vector/device evidence is POC-only.
- Aadhini-AI PR #18: OPEN / DRAFT, isolated authenticated IPC verifier/boundary POC. Its PR description records exact-head Actions success with 28 tests; no live Android client or Core/Gateway wiring.
- Parent WRK-06 #12 and child #14 remain open.
- None of these POCs constitutes live IPC integration or production security approval.

## Next action — resume here

1. Refresh PR #11 head and source files before editing.
2. Migrate all 36 inline HTML event attributes to explicit delegated action handlers. Preserve event propagation, form preventDefault, pointerdown drag semantics and dynamic template values. No eval/Function/string execution.
3. Add CI assertions for `script-src 'self';` and absence of inline event attributes; add interaction-parity tests.
4. Re-run exact-head build/instrumentation. Diagnose or adjust emulator runner only in isolated CI changes; do not claim instrumentation success if emulator does not boot.
5. Remove `script-src 'unsafe-inline'` only after handler migration and tests pass.
6. Keep PR #11 open/draft until review and acceptance. Do not merge PRs or run production integration without the applicable gate.

## Resume discipline

Before switching to another WRK, reread latest `CURRENT_STATUS.md`, `WRK_REGISTRY_v0.1.json` and applicable WRK-06 design/rules on Aadhini-AI main. Update this checkpoint plus the existing handoff and registry after each completed job. Continue the existing Aadhini OS / NiRa architecture; do not restart or redesign.
