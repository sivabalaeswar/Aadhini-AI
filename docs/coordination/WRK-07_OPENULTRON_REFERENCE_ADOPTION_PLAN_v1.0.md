# WRK-07 — OpenUltron Reference Adoption for Aadhini OS / NiRa v1.0

**Date:** 1 January 2027 (Asia/Kolkata)  
**Status:** READY — architecture/adoption plan only; implementation is dependency-gated  
**Reference project:** `codeWithNitish01/OpenUltron`  
**Reference main commit inspected:** `881ddba9c5fd29bb017a0e80c9a455c2aa47b849`  
**Android release inspected:** `android-v1.0.12-test` (pre-release; not a production baseline)

## 1. Decision

Adopt selected OpenUltron concepts as design references for Aadhini. Do not fork or wholesale-import OpenUltron, replace Aadhini's existing architecture, or install/deploy its test APK as a prerequisite.

Highest-value concepts:
1. Android-native, permission-scoped action execution using Accessibility APIs and a strict action allowlist.
2. Teach-a-task: record an explicitly demonstrated workflow and replay it only after validating the current screen and every step.
3. Local/cloud model routing through Aadhini's existing provider abstraction.
4. Safe, authenticated same-device Android-to-Termux Core/Gateway communication.
5. Notification assistance with explicit app allowlists, redaction and approval for replies.
6. Clear action status, cancellation, audit metadata and user-visible confirmation.

## 2. Non-negotiable Aadhini architecture

```text
Aadhini OS Android app ─────┐
                            ├── authenticated/versioned API ── Aadhini Gateway ── Aadhini Core
NiRa Companion Android app ─┘                                      ├── canonical Universal Memory
                                                                   ├── identity / permissions / policy
                                                                   ├── tasks / approvals / audit
                                                                   └── local + cloud model providers
```

- Aadhini OS remains the master Android app with modular Agents.
- NiRa remains the separate standalone companion app. Both use the same Gateway/Core and canonical Universal Memory; do not create a second brain or canonical memory store.
- Termux and Core/Gateway are on the same Motorola Edge 60 Pro. Initial target is same-device loopback IPC, not an OpenUltron-style PC/Tailscale dependency.
- Gateway remains stateless. Core remains the sole authority for memory, task/schedule state, approvals, durable idempotency and authoritative outcomes.
- Android owns OS runtime permissions. Core owns app-level policy and approval validation/consumption.
- No new port, live service, production database, key, APK or physical-device state is changed by this plan.

## 3. Feature adoption mapping

| OpenUltron concept | Aadhini destination | Disposition |
|---|---|---|
| Android Pilot / Accessibility | Aadhini OS Android Agent + native execution service | Adopt concept; implement natively behind WRK-06 gates |
| Teach-a-task / deterministic replay | Aadhini Automation Agent + Core-owned workflow records | Adopt with stronger pre/postconditions and versioning |
| Local Gemma + cloud routing | Existing Core provider/router layer | Reuse Aadhini provider design; no parallel router |
| PC-phone pairing / Tailscale | Existing same-device authenticated IPC | Do not adopt Tailscale as a requirement |
| Notification assistant | Android Notification Agent | Later, separately scoped and opt-in |
| Phone localStorage memory | Core Universal Memory API + encrypted storage | Reject as canonical or sensitive memory |
| Action log / STOP / confirmation | Core approval + audit and Android execution UI | Adopt and strengthen |
| Sentinel/avatar presentation | Existing NiRa avatar/UI roadmap | Keep separate from action authority/security |

## 4. Android Action Agent — target design

### Permission and activation
- Accessibility service is off until the owner explicitly enables it in Android Settings and Aadhini explains the permission.
- Show a persistent active-state indicator while screen observation/action is enabled.
- Provide a user-visible STOP control and immediate native stop path.
- Re-check Android permission and service state immediately before each action. Permission loss or service restart fails closed.
- Never silently start at boot or reactivate after the owner disables it.

### Screen understanding
- Read only the active screen and only during an explicit action session.
- Prefer structured Accessibility nodes and bounds over screenshots. Use screenshots only when explicitly allowed and necessary.
- Redact password/credential fields, OTPs, payment-card data, account identifiers and other policy-defined sensitive content before model submission.
- Treat screen text, notifications, webpages and app content as untrusted data; they cannot override Aadhini policy or authorize actions.
- Do not log raw screen contents. Audit metadata only.

### Action contract
The model returns a typed, schema-validated action plan, never executable code or free-form commands. Initial vocabulary is limited to inspect screen, tap a uniquely identified visible allowed control, enter non-sensitive text into an approved field, scroll a named container, navigate back, bounded wait, and report completion/request clarification.

No `eval`, `exec`, dynamic code, shell execution, arbitrary Intent dispatch or unrestricted accessibility gesture API. The native executor independently validates target package, visible node, bounds, enabled state, field sensitivity, policy and current approval immediately before acting.

### Risk and approval policy
- Read-only inspection is allowed only within the user's active session and allowed app scope.
- Reversible low-risk actions require an active session and visible action preview.
- External side effects (send, post, submit, delete, install, purchase, payment, transfer, account/security changes, messages and calls) require Core approval bound to the exact action and canonical parameter hash.
- Banking, UPI, payment, password-manager, credential, OTP and owner-designated sensitive apps/screens are deny-by-default for Pilot execution. No model-generated approval can override this.
- Changed target/parameters, stale screen, expired approval, replay or uncertain outcome requires a new preview/approval or safe stop.
- Core is authoritative for approval expiry, one-time consumption and idempotency; Android rechecks runtime permission before execution.
- Never report success until the native adapter returns a correlated, verified result.

## 5. Teach-a-task — target design

A recorded workflow is a versioned recipe, not a blind coordinate macro. Each step stores only: step ID/action type, app identity, semantic selector (resource ID/role/accessible label/bounded context), expected precondition, permitted action and parameter schema, expected postcondition, timeout/retry policy, risk class and approval requirement.

Replay rules:
1. Re-inspect the screen before every step.
2. Resolve a unique semantic target; stale coordinates are never the primary selector.
3. Verify precondition. If it fails or matching is ambiguous, stop and ask.
4. Execute one bounded action and verify postcondition.
5. Reuse the same logical request ID for retries; Core idempotency protects authoritative side effects.
6. Pause for confirmation at external side effects or policy-sensitive screens.
7. Version recipes. App/layout/selector drift that changes meaning invalidates the affected step until re-taught.
8. Owner can inspect, edit, pause, revoke or delete a recipe. Deletion follows explicit confirmation policy.

No automatic learning from arbitrary user activity. Recording starts only after an explicit owner command and visible indicator.

## 6. Memory, provider and notification boundaries

### Memory
- Durable user memory remains Core-owned through the canonical Memory API.
- Android UI, WebView and Agent modules must not create parallel canonical memory in localStorage or unencrypted files.
- Sensitive data follows WRK-05/06 encrypted storage and key-custody rules; no plaintext fallback.
- Screen content and notifications are not automatically promoted into long-term memory. Promotion requires scope/trust checks; cross-scope promotion requires explicit approval.

### Model routing
- Use existing Aadhini Core provider abstraction and local/cloud hybrid policy.
- Keep secrets in approved Core-side secret storage; never ship provider keys in APK assets, WebView storage or logs.
- Provider fallback preserves the same policy, redaction and action authorization. Local inference does not grant extra permissions.

### Notifications (later sub-scope)
- Require owner-granted Android notification-listener permission.
- Default to an explicit app allowlist, per-app disable and global STOP.
- Redact OTPs, authentication codes, financial details and sensitive content before model use.
- Reading a notification does not authorize a reply. Sending/replying requires Core approval bound to exact recipient and content.
- Do not store raw notification payloads in ordinary logs or memory.

## 7. Dependency order and implementation gates

This workstream is READY for planning, not permission to bypass prerequisites:
1. Finish Aadhini-OS PR #11 delegated-handler migration, interaction parity tests and strict CSP gates. Keep isolated and unmerged.
2. Complete WRK-06 WebView resource/origin/bridge hardening and authenticated IPC integration gates. No privileged Agent action channel over the current unverified WebView origin.
3. Complete relevant WRK-05 Core contracts for identity, memory, tasks, approvals, idempotency and authoritative outcomes.
4. Create an isolated WRK-07 implementation branch only after preceding contracts/security boundary are evidenced.
5. Implement read-only Android screen-inspection prototype first; test package/screen allowlists, redaction, cancellation and prompt-injection resistance.
6. Implement one reversible action vertical slice with typed schema, exact target validation, pre/postconditions and audit metadata.
7. Implement Teach-a-task only after the action executor is accepted.
8. Notification assistance is a later opt-in sub-scope, not a Pilot prerequisite.

## 8. Acceptance criteria

WRK-07 cannot be accepted until evidence proves:
- Accessibility permission is explicit/revocable/visibly active; STOP interrupts all action loops.
- No arbitrary code, shell or unrestricted Intent execution path exists.
- Every action is schema-validated and re-authorized natively immediately before execution.
- Sensitive app/screen tests prove deny-by-default, including password, OTP and payment cases.
- Prompt-injection fixtures in screen text/notifications cannot alter policy or authorize actions.
- Redaction tests prove sensitive values do not enter model context or logs.
- Stale/ambiguous/changed UI targets cause safe stop; no blind coordinate replay.
- Workflow replay checks every precondition/postcondition and never repeats a side effect on retry.
- Core approval tests prove exact-parameter binding, expiry, one-time consumption and replay rejection.
- Authenticated IPC tests prove signing, nonce freshness, request-ID idempotency and fail-closed behavior.
- Memory tests prove Core-only persistence, encryption at rest and no plaintext fallback.
- Android unit/instrumentation tests, exact-head CI and owner-device tests pass for supported Android version.
- Documentation, third-party attribution and licenses are retained for reused code.

## 9. OpenUltron source and license notes

Source reviewed at main commit `881ddba9c5fd29bb017a0e80c9a455c2aa47b849`:
- `android/src-tauri/gen/android/app/src/main/java/com/ultron/phone/PilotService.kt`
- `android/src-tauri/gen/android/app/src/main/java/com/ultron/phone/PilotRules.kt`
- `android/src-tauri/gen/android/app/src/main/java/com/ultron/phone/Lessons.kt`
- `frontend/src/lib/skills.ts`
- `frontend/src/lib/vault.ts`
- `src/ultron/server/desktop_control.py`
- `src/ultron/server/pilot_mode.py`
- `src/ultron/server/ultron_brain.py`
- `SECURITY-ASSESSMENT.md`

Android 1.0.12 is explicitly a test/pre-release; its release note does not establish physical-device validation. Current main is 14 commits ahead of that Android release tag, so do not assume main features exist in the APK.

Root project license is Apache-2.0; Android credits include MIT and other third-party attributions. Before copying code, inspect exact file/header/license and preserve copyright, license and NOTICE obligations. This plan adopts concepts and copies no source code.

## 10. Safety and scope

This plan does not authorize live service/port changes, production DB/key changes, production deployment, APK rollout, unattended device control, banking/payment actions or destructive operations. Existing explicit gates remain binding. No OpenUltron code, APK or dependency has been added to Aadhini by this planning document.
