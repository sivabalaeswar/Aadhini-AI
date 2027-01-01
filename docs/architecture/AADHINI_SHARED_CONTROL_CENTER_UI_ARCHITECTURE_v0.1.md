# Aadhini Shared Control Center UI Architecture v0.1

**Status:** Product-owner direction confirmed; architecture proposal under PR #31.  
**Date:** 1 January 2027  
**Decision:** One shared responsive Control Center UI for laptop, mobile and tablet.

## 1. Product decision

Aadhini will use **one shared Control Center interface**, not separate laptop and mobile product UIs.

The same UI codebase and interaction model must adapt to:
- Laptop/desktop browsers.
- Mobile browsers and installable PWA.
- Android WebView hosted by the Aadhini-OS master app.
- Tablet browsers / Android WebView.

This is a responsive product surface, not a claim that browser JavaScript can perform privileged device operations.

## 2. Component boundaries

- **Shared Control Center UI:** navigation, dashboard, task views, device views, settings, status and user interaction. Responsive layouts are selected from available viewport space, not a user-operated simulated-device toggle.
- **Web runtime adapter:** browser-safe capabilities, PWA install/update lifecycle, browser notifications only when granted, and graceful unavailable states.
- **Android runtime adapter:** narrow Kotlin-owned bridge for Android permissions and explicitly allowed native capabilities. Web content cannot bypass this boundary.
- **Gateway client:** typed/versioned API adapter. The UI never calls Core databases or AI-provider APIs directly.
- **Aadhini Gateway:** authenticated, stateless boundary.
- **Aadhini Core:** canonical authority for identity, policy, memory, tasks, schedules, approvals, device registry and authoritative outcomes.
- **Device Agents:** execute permitted operations locally on each device and return durable evidence/results.
- **NiRa:** remains a separate companion app with its own avatar/voice experience. It may share the same authenticated Gateway/Core and canonical memory; this decision does not merge NiRa into the Control Center.

## 3. Runtime presentation

The same UI source may be hosted in different shells:
1. Browser first for laptop/desktop and mobile web.
2. PWA for installable cross-device access where supported.
3. Existing Aadhini-OS Android WebView/native shell for Android-specific capabilities.

The shell is an adapter, not a second UI implementation. Avoid maintaining separate desktop and mobile page trees unless a future accessibility or platform constraint proves it necessary.

## 4. Responsive behavior

- Small screens: compact header, touch-sized controls, single-column content where appropriate, bottom navigation.
- Medium screens: adaptive cards and two-column content where it improves scanning.
- Large screens: wider content canvas, persistent side navigation where useful, multi-column dashboard and desktop-appropriate density.
- Preserve the same feature names, navigation destinations, permissions and task semantics across viewports.
- Do not scale a phone frame to fill a desktop. Reflow the actual interface.
- Respect keyboard navigation, focus visibility, reduced motion and accessible labels.

## 5. Capability and security rules

- A browser-only session must clearly show native/device capabilities as unavailable unless a supported and authorized Agent route exists.
- UI state, local preferences and unsent drafts are not canonical memory or authoritative task records.
- Device actions require authenticated identity, policy/approval checks and target-Agent capability validation.
- No arbitrary remote shell or unrestricted device control.
- No provider keys, Core secrets or private memory in browser storage, HTML assets or logs.
- Android OS permissions remain Android-owned; Core retains app-level approval authority.
- No global cleartext exception, guessed port, direct Core connection or production integration shortcut.

## 6. Relationship to current implementation

The current Aadhini-OS source is a Kotlin Activity + WebView + HTML/JavaScript shell. Its HTML already contains a manual mobile/wide preview toggle and a few responsive grids, but it is still explicitly marked as a simulated demo and contains simulated data/actions. This is a useful visual starting point, not a production-ready Control Center.

Implementation must inspect and preserve the current native bridge and security hardening work. Do not treat demo UI actions as real device functionality. The UI Studio is a developer tool only and is not itself the Control Center.

## 7. Delivery sequence

1. Baseline and inventory the current shared HTML, navigation, state, native bridge and security constraints.
2. Create a responsive layout shell and real browser-safe runtime adapter without changing backend authority.
3. Verify desktop, tablet and mobile viewport behavior and preserve Android WebView interaction parity.
4. Add a typed Gateway client only after WRK-06 authenticated transport and WRK-05 API contracts are accepted.
5. Connect one vertical slice at a time; start with read-only health/device capability status, then tasks/chat under their canonical Core contracts.
6. Add PWA packaging/install lifecycle after the browser experience is stable.
7. Keep production APK rollout and live service integration behind their separate approval and evidence gates.

## 8. Acceptance criteria for the shared UI foundation

- One maintained UI source is rendered by browser and Android WebView.
- Layout adapts to mobile, tablet and desktop without a manual viewport simulator.
- Navigation and basic interactions remain consistent across viewport sizes.
- Browser-only mode never falsely reports native capabilities as available.
- No new direct database/provider access or duplicated canonical state.
- No weakening of CSP, WebView origin/navigation restrictions, native bridge allowlist or permission boundaries.
- Automated viewport smoke checks and Android WebView regression evidence are recorded.
- Demo/simulated values are visibly distinguished from verified live values.

## 9. Non-goals

This decision does not:
- Approve merging PR #31 or any existing PR.
- Declare Core/Gateway production-ready.
- Authorize service, port, firewall, database, key or APK changes.
- Merge the NiRa companion app into Aadhini-OS.
- Grant unrestricted remote control of any device.
