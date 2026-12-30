# Aadhini Organizer — Master Project State & New-Chat Handoff

**Snapshot:** 30 December 2026 (Asia/Kolkata)
**Coordinator:** Aadhini Organizer (ChatGPT)
**Canonical index:** `docs/coordination/WRK_REGISTRY_v0.1.json`
**Rule:** Read this file first in every new Aadhini / NiRa chat. Then read the registry and refresh live GitHub state before acting.

## 1. Continuity rule — do not restart

This file is the single first-read cross-project handoff. It consolidates existing checkpoints; it does not replace scoped technical reports or create a second architecture register.

- `CURRENT_STATUS.md` is the first-read handoff.
- `WRK_REGISTRY_v0.1.json` is the canonical repository and work-package index.
- Existing architecture decisions remain in their original verified project documents. Do not create another competing decision register.
- `AADHINI_CHECKPOINT_2026-12-28.md` remains the detailed WRK-05 / WRK-06 security checkpoint.
- `WRK-02_UI_NATIVE_GATEWAY_CORE_INTEGRATION_MAP.md` remains the detailed Aadhini-OS integration mapping report.
- Refresh branch heads, commits, PRs, issues and CI runs at the start of each session. Snapshot SHAs below are evidence, not permanent live state.
- Do not create another Aadhini/NiRa repository, organizer system, master handoff or overlapping checkpoint.
- Chat history and ChatGPT Memory help with context, but GitHub is the durable source of truth.

## 2. Accepted product architecture

```text
Aadhini OS App  ─────┐
(master Android app) │
                     ├── authenticated, versioned API ── Aadhini Gateway ── Aadhini Core
NiRa Companion App ──┘                                             │
(standalone app, own 3D avatar)                                      ├── one canonical Universal Memory
                                                                     ├── identity / permissions / policy
                                                                     └── model providers / tasks / audit
```

- **Aadhini OS** is the master Android application with modular Agents: Automations, Tools, Devices, Family, Reports and Security.
- **NiRa** is a separate standalone Android companion app. It owns its own realtime 3D avatar, voice, chat and companion experience; it is not merely an avatar embedded inside Aadhini OS.
- Both apps use the same authorised Aadhini Gateway/Core identity, permissions, policy and canonical Universal Memory. Do not create two competing brains or canonical memory databases.
- Continue the existing Aadhini Core + Termux + SQLite direction. Inspect actual source/runtime contracts before changing it; never assume an old port is live.
- Avatar acceptance targets include model loading, idle/blink, eye/head movement, listening/thinking expressions, TTS-synchronised lip movement, visemes, gestures, floating mode, fullscreen companion mode and lifecycle/performance. These are targets, not completed features.

## 3. Repository map

| Repository | Canonical purpose | Classification |
|---|---|---|
| [Aadhini-AI](https://github.com/sivabalaeswar/Aadhini-AI) | Platform architecture, Gateway/Core engineering, contracts, security and coordination | Active engineering + coordination |
| [Aadhini-OS](https://github.com/sivabalaeswar/Aadhini-OS) | Master Android app and modular Agents; active branch `develop` | Active master app |
| [Newavatar](https://github.com/sivabalaeswar/Newavatar) | Separate NiRa companion / 3D avatar prototype | Active prototype; security blockers remain |
| [NiRa-Android](https://github.com/sivabalaeswar/NiRa-Android) | Earlier Freya + voice Android prototype | Legacy/reference; preserve |
| [AaNira](https://github.com/sivabalaeswar/AaNira) | Private AmitAI-derived client and bridge/feature reference | Private prototype/reference; preserve |
| [NiRa-2.0](https://github.com/sivabalaeswar/NiRa-2.0) | Modular NiRa architecture and migration planning | Planning/foundation; not current canonical client |
| [Backup](https://github.com/sivabalaeswar/Backup) | Submodule index for selected legacy repositories | Pointers only; not a self-contained backup |
| [Niraworld](https://github.com/sivabalaeswar/Niraworld) | Separate Unity interactive NiRa world concept | Planning-only separate subsystem |

Do not merge repos merely because names overlap. Preserve each repository's history. Any future canonical-ownership change requires a recorded decision.

## 4. Verified project state

### WRK-00 — Organizer / continuity
- Existing branch: `coordination/wrk-00-organizer` in Aadhini-AI.
- Existing PR: [PR #1 — WRK-00 Organizer](https://github.com/sivabalaeswar/Aadhini-AI/pull/1) was merged on 2026-12-30. Merge commit: `77e49027b3881de70f474a501ff1a709462f2178`. The coordination branch is preserved as the historical work branch; `main` now contains the canonical handoff and registry.
- The merged seven-file diff is coordination documentation plus a read-only Termux diagnostic helper. The registry and handoff were refreshed in place; do not create another set of organizer files.
- The helper has been source-reviewed, but this session did not execute it on the phone.
- Direct Gemini Pro, Antigravity, Copilot, Microsoft Copilot and Meta AI sessions are not connected in this environment; no automatic cross-chat AI dispatch or reviews can be claimed.

### WRK-02 — Aadhini-OS mapping
- Mapping deliverable is complete on Aadhini-OS `develop`, commit `7082305735cc64c8500b46df2ae5bca70f1f6295`.
- Report: [WRK-02 UI / Native / Gateway / Core map](https://github.com/sivabalaeswar/Aadhini-OS/blob/develop/docs/coordination/WRK-02_UI_NATIVE_GATEWAY_CORE_INTEGRATION_MAP.md).
- Latest successful CI for the mapping-report commit: [Run 52574782757](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52574782757). Documentation reconciliation updated `README.md`, `docs/ARCHITECTURE.md` and `docs/STATUS.md`, advancing `develop` to `eb1209bf3a620d07d74eb929eb3cc9eca0af2b66`. Its documentation-triggered CI runs 52657443946 / 52657416103 / 52657394573 were still in progress at the last refresh; recheck before claiming their result.
- This does **not** mean live Core integration is complete. Inspected `MainActivity.kt` still hosts WebView/HTML and exposes a narrow local native bridge; most feature screens remain demo/in-memory and there is no verified native GatewayClient.
- Since owner-reported installed APK Run #40 (`d6e7912...`), `develop` gained the mapping report and a documentation-only status/architecture/README reconciliation. There is no evidence here that any later artifact was installed on the phone.
- Aadhini-OS Issue #1 was updated and closed on 2026-12-30 as complete for the WRK-02 mapping deliverable only: https://github.com/sivabalaeswar/Aadhini-OS/issues/1. Runtime integration remains open under WRK-05/WRK-06.

### WRK-03 — Architecture decision references
- Earlier registry notes marked the decision phase DONE and referenced `WRK-03_Architecture_Decision_Register_v1.0.md`; that exact path was not found in the organizer branch tree.
- A broader archive exists at [archive/DECISION_REGISTER.md](https://github.com/sivabalaeswar/Aadhini-AI/blob/wrk-05a-contract-reconciliation/archive/DECISION_REGISTER.md) on branch `wrk-05a-contract-reconciliation`.
- Aadhini-OS has product ADRs in `docs/DECISIONS.md`. Keep the accepted decisions; reconcile the missing WRK-03 file reference before relying on its exact D-01..D-04 wording.

### WRK-04 — Gateway
- G1 compile + mocked tests succeeded on branch `engineering/aadhini-gateway-v1`, head `c8180219c06ac41158e17f4b9d681e45fd4ec25d`; [Actions run 51651595490](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/51651595490) succeeded.
- G2 fresh Termux checkout/process/listener audit is still pending phone output.
- Existing helper: [wrk04_g2_readonly_audit.sh](https://github.com/sivabalaeswar/Aadhini-AI/blob/coordination/wrk-00-organizer/tools/diagnostics/wrk04_g2_readonly_audit.sh). It reports paths, versions, listener process names/PIDs and checkout state only; it does not start/stop services, change ports, open DBs or read secrets.

### WRK-05 — Gateway/Core contracts
- Parent issue #3 and child issues #5–#10 (WRK-05A–F) are open.
- Final contract/reconciliation reports exist on `coordination/wrk-05-contract-remediation` and related branches. These are not yet proof of integrated runtime behavior.
- Core remains the authority; Gateway is an adapter. Do not invent routes or duplicate Core-owned memory/task/approval state.

### WRK-06 — Security / Android transport
- Parent issue #12 is open. WRK-06A issue #13 is closed as a source-only audit; WRK-06B issue #14 remains open.
- The 28 December security checkpoint says WRK-06 is **not complete** and there is no production security sign-off.
- Resume at P0: prove Android Keystore key creation/sign/verify/fail-closed behaviour inside a disposable Kotlin test APK on the actual Motorola Edge 60 Pro. A Termux shell test does not prove Android-app UID Keystore access.
- Continue Android SQLCipher, cross-runtime format, secure IPC/client-auth, replay/failure handling tests using disposable data only.

## 5. NiRa app and avatar audit

- `Newavatar` is the current standalone NiRa 3D companion prototype; it includes a Three.js/WebView stage and bundled `avatar.glb`. Its current manifest/WebView and prior localStorage/direct-provider-key pattern are not production-safe. Fix security before live Core or real secrets.
- `NiRa-Android` is an earlier WebView client with `Freya.glb` and native speech/TTS; preserve as a legacy asset/voice reference.
- `AaNira` is a private AmitAI-derived client. Its integration audit says Core routes/device validation remain pending and upstream licensing must be checked before code reuse.
- `NiRa-2.0` has planning/architecture docs and legacy inventory; README says no legacy source copied yet. Its proposed Your Friend candidate-shell direction is not proof of the current installed app and does not silently replace Newavatar.
- `Backup` contains Git submodule pointers for selected repos. It is not a self-contained mirror of their Git object databases.
- `Niraworld` is a separate Unity world plan; its only master checklist says no Unity project or playable prototype exists yet.
- Aadhini-AI Filament avatar prototypes do not yet prove state-to-animation, viseme, lip-sync, expressions or gesture mapping.
- Business Girl Blender audit says `business girl Final.blend` is the master candidate over OBJ; exact production-ready shape-key names/counts and final mobile GLB still need Blender-side verification. Texture archive was incomplete/corrupt in the audit. Do not silently choose Freya, Business Girl, Riya or `avatar.glb` as the final avatar.

## 6. Non-negotiable operating rules

1. Read this file, then `WRK_REGISTRY_v0.1.json`, then the scoped technical checkpoint/report.
2. Refresh live branches, commits, PRs, Issues and CI runs before work. Old handoffs are snapshots, not current truth.
3. Preserve existing repositories and accepted architecture. No duplicate repo, master handoff, decision register or checkpoint.
4. One active writer per file. Use isolated work branches and review the diff before integration.
5. Never claim a feature/build/device test/runtime/security property without matching evidence.
6. Never inspect secrets, `.env` values, live DB/WAL/SHM, chat contents or private memory rows during continuity work.
7. Do not start/stop services, change ports, migrate/delete data, install/roll out APKs or alter production state without a separately scoped approval.
8. UI changes are permitted by the owner where needed, but must improve working behaviour and never disguise demo state as live.
9. Only connected tools may be operated directly. Do not claim automatic cross-AI dispatch if external AI sessions are not connected.
10. Keep secrets and personal/private data out of GitHub.

## 7. New-chat instruction

> Continue the existing Aadhini OS / NiRa project. First read `docs/coordination/CURRENT_STATUS.md` and `docs/coordination/WRK_REGISTRY_v0.1.json` from `sivabalaeswar/Aadhini-AI` on the current main branch. Refresh live branches, commits, PRs, issues and CI runs before acting. Read the scoped checkpoint relevant to the task. Preserve the accepted architecture: separate Aadhini-OS master app + standalone NiRa companion app, both using the same authenticated Aadhini Gateway/Core and one canonical Universal Memory. Do not create duplicate repositories, brains, memory stores, master handoffs or checkpoints. Do not restart the project or ask the owner to repeat confirmed decisions. Resume the highest-priority open workstream using verified evidence only; report completed, pending and blocked items truthfully.
