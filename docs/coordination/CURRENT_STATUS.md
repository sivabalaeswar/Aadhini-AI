# Aadhini Organizer — Master Project State & New-Chat Handoff

**Snapshot:** 30 December 2026 (Asia/Kolkata)
**Coordinator:** Aadhini Organizer (ChatGPT)
**Canonical index:** `docs/coordination/WRK_REGISTRY_v0.1.json`
**Strict rule:** After every completed job/WRK, reread this file, the registry and applicable design/security rules; compare acceptance criteria; update the checkpoint before moving on. Do this even when the owner does not remind you.

## 1. Continuity and authority

- This is the only first-read cross-project handoff. `WRK_REGISTRY_v0.1.json` is the only canonical repository/WRK index.
- Read scoped reports/design docs after these two files. Do not create duplicate master handoffs, repositories or decision registers.
- Refresh current branches, commit SHAs, PRs, issues and CI before every new chat/task.
- GitHub is the durable project source of truth. ChatGPT Memory is a supporting context, not a complete source archive.
- After every job: inspect the applicable rules and acceptance criteria, verify actual evidence, record completed/pending/blocked state, update the existing registry and handoff, then proceed.

## 2. Accepted product architecture

```text
Aadhini OS App ──────┐
(master Android app) │
                    ├── authenticated/versioned API ── Aadhini Gateway ── Aadhini Core
NiRa Companion App ──┘                                             ├── canonical Universal Memory
(standalone 3D app)                                                  ├── identity / permission / policy
                                                                     └── providers / tasks / approvals / audit
```

- Aadhini OS is the master Android app with modular Agents.
- NiRa is a separate standalone Android companion app with its own realtime 3D avatar, voice and chat.
- Both apps share one authenticated Gateway/Core, identity/permissions and one canonical Universal Memory. They are not separate AI brains or separate canonical memory stores.
- Preserve the existing Aadhini Core + Termux + SQLite system. Do not assume ports or runtime state without current evidence.
- The avatar acceptance list (GLB load, idle/blink, eye/head, expressions, lip sync/visemes, gestures, floating/fullscreen and lifecycle/performance) remains a target, not a completed feature.

## 3. Repository roles

| Repository | Role | Current classification |
|---|---|---|
| [Aadhini-AI](https://github.com/sivabalaeswar/Aadhini-AI) | Gateway/Core platform, contracts, security, coordination | Active engineering and source-of-truth docs |
| [Aadhini-OS](https://github.com/sivabalaeswar/Aadhini-OS) | Master Android app and Agents; active branch `develop` | Active, integrations pending |
| [Newavatar](https://github.com/sivabalaeswar/Newavatar) | Separate NiRa 3D companion prototype | Active prototype; security blockers |
| [NiRa-Android](https://github.com/sivabalaeswar/NiRa-Android) | Earlier Freya/voice prototype | Legacy/reference; preserve |
| [AaNira](https://github.com/sivabalaeswar/AaNira) | Private AmitAI-derived client/feature reference | Legacy/private reference; preserve |
| [NiRa-2.0](https://github.com/sivabalaeswar/NiRa-2.0) | Modular NiRa planning and migration design | Planning/foundation |
| [Backup](https://github.com/sivabalaeswar/Backup) | Submodule pointers to selected legacy repos | Not a self-contained backup |
| [Niraworld](https://github.com/sivabalaeswar/Niraworld) | Separate Unity world concept | Planning only |

Preserve histories. Never merge or delete projects merely because names overlap.

## 4. Verified work status

### WRK-00 — Organizer / continuity
- Existing framework, registry, templates and first-read handoff were merged to Aadhini-AI `main` via [PR #1](https://github.com/sivabalaeswar/Aadhini-AI/pull/1), merge commit `77e49027b3881de70f474a501ff1a709462f2178`.
- External AI cross-chat dispatch is not connected. Do not claim that Gemini/Antigravity/Copilot have been automatically assigned or reviewed work.
- Chat continuity/checkpointing remains manual at GitHub level and is enforced as a mandatory post-job gate.

### WRK-02 — Aadhini-OS mapping
- Mapping report: [WRK-02 UI / Native / Gateway / Core map](https://github.com/sivabalaeswar/Aadhini-OS/blob/develop/docs/coordination/WRK-02_UI_NATIVE_GATEWAY_CORE_INTEGRATION_MAP.md), report commit `7082305735cc64c8500b46df2ae5bca70f1f6295`.
- [Aadhini-OS Issue #1](https://github.com/sivabalaeswar/Aadhini-OS/issues/1) closed on 30 December for mapping/documentation only.
- This does not mean app-to-Core runtime integration is complete. The inspected app still uses a WebView/HTML shell, limited native bridge and demo/in-memory feature states; no authenticated native GatewayClient is verified.

### WRK-03 — Architecture decisions
- <badge color="success">DONE</badge> Canonical D-01 through D-04 anchors are now recorded in the existing `engineering/DECISIONS.md` on `main`. No duplicate WRK-03 register was created.
- D-01: global default plus independent conversation overrides; ordinary chat mode is a one-turn hint; explicit mode-switch changes the persistent override.
- D-02: one Core-owned unified Memory API; UI/Gateway do not access canonical SQLite; Core owns scopes, expiry, promotion and deletion.
- D-03: Core owns tasks, schedules, approvals and authoritative outcomes; Bridge is advisory/compatibility only.
- D-04: Android owns OS runtime permissions; Core owns app-level approval validation/consumption/replay; protected encrypted storage and metadata-only audit logs.
- Detailed policy is preserved in `WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md` and WRK-05A–F documents. These files are being promoted from the evidence branch to main in the current docs-only PR.

### WRK-04 — Gateway G1 / G2 evidence
- <badge color="success">DONE</badge> G1 compile + mocked tests succeeded on `engineering/aadhini-gateway-v1` at `c8180219c06ac41158e17f4b9d681e45fd4ec25d`; [Actions run 51651595490](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/51651595490) succeeded.
- Fresh G2 read-only Termux audit completed 28 December at `2026-12-28T17:37:43+0530`; [Issue #2](https://github.com/sivabalaeswar/Aadhini-AI/issues/2) closed.
- G2 found no listeners (expected under the manual-service workflow), source defaults with NiRa Core and Bridge both on 8765, Core v3 on 8766 and Gateway 8768 not allocated/verified.
- G2 disposition: GO for read-only contract remediation planning; NO-GO for live integration pilot. Do not change ports or start services based on that audit.
- Report: `WRK-04_G2_DEVICE_AUDIT_RESULT_2026-12-28.md`.

### WRK-05 — Gateway/Core contract and source conformance
- **Policy/design complete:** 13/13 Product Owner decisions recorded; WRK-05A–F final design documents and canonical baseline v1.0 are complete.
- **Read-only evidence complete:** WRK-05.1 issue #11, WRK-05.2 issue #15 and WRK-05.3 issue #16 are closed. Six Termux source files were hash-identified; AST inventory and allowlisted semantic review completed.
- **Engineering not complete:** parent [Issue #3](https://github.com/sivabalaeswar/Aadhini-AI/issues/3) and children #5–#10 remain open. The 29-Dec source gap/conformance review verified significant G1/Core v3/Bridge v02 mismatches in the inspected paths.
- **Final gate:** NO-GO for live integration, APK rollout or production deployment. No runtime source, DB, APK, UI, service or port was changed by the read-only source review.
- Key evidence: `WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md`, `WRK-05A_FINAL_API_CONTRACT_RECONCILIATION_v1.0.md` through `WRK-05F_FINAL_INTEGRATION_VERIFICATION_PLAN_v1.0.md`, `WRK-05_SOURCE_VS_CONTRACT_GAP_AUDIT_2026-12-29.md`, `WRK-05_SOURCE_CONFORMANCE_AND_FINAL_GATE_2026-12-29.md`.

### WRK-06 — Security and Android transport
- [Parent Issue #12](https://github.com/sivabalaeswar/Aadhini-AI/issues/12) and [WRK-06B #14](https://github.com/sivabalaeswar/Aadhini-AI/issues/14) remain open. WRK-06A #13 is closed as a source-only audit.
- Security design is documented; real Android Keystore signing/key lifecycle, Android SQLCipher, cross-runtime DB compatibility and authenticated IPC proof are NOT RUN.
- Termux native SQLCipher/ctypes disposable DB POC is limited evidence only; it is not Android Keystore proof or production sign-off.
- Resume P0 with a disposable Android test APK: ECDSA P-256 sign/verify, KeyInfo security level, AES key wrap/unwrap and fail-closed key-loss checks on Motorola Edge 60 Pro.

## 5. Source-conformance findings that govern implementation

- Inspected G1 Gateway: canonical modes mismatch; ordinary chat can trigger persistent mode switch; conversation ID and request ID are not forwarded correctly; mode-switch/chat is not atomic; memory endpoints missing; legacy schedule/approval routes proxy Bridge; error/correlation/retry/deadline mapping differs from contract; no caller authentication/Host/Origin/CSRF baseline in that Gateway source.
- Inspected Termux Core v3: one global mode row; history not filtered by conversation or mode; memory schema lacks conversation/vault/expiry scope in the reviewed declarations; selected handlers did not evidence request id, mode isolation, approval policy, or target memory scopes.
- Inspected Bridge v02: own task/schedule/approval records and scheduler pathway remain, which conflicts with Core sole authority.
- These findings are scoped to the hash-identified functions/files in the 29-Dec report. They do not prove uninspected middleware, database encryption state or every runtime path.

## 6. Next execution order

1. **WRK-06 P0:** create/build a disposable Android Keystore POC APK and obtain real Motorola device evidence. No production app or live DB changes.
2. **WRK-05 implementation:** after the security/key boundary is proven, implement Core authority (conversation/mode isolation and memory scope first; then task/approval lifecycle and idempotency), with a dedicated source checkout/branch and automated tests.
3. **Gateway adapter:** make it stateless, forward caller identity/IDs, enforce the canonical schemas/errors/deadline and remove Bridge authority. Do not claim support until Core API exists.
4. **WRK-05F:** execute Tier 1 mocked, Tier 2 local HTTP/concurrency, Tier 3 disposable-copy migration/integrity tests. Tier 4 physical-device pilot requires its own GO/NO-GO.
5. Only after these gates: integrate a single chat vertical slice into Aadhini-OS and standalone NiRa; never duplicate canonical memory.

## 7. Non-negotiable operating rules

1. Read this file, then `WRK_REGISTRY_v0.1.json`, then all applicable architecture/design/security/WRK rules before work.
2. After **every** completed job or WRK, compare work against its acceptance criteria and evidence rules; update this exact handoff and the registry before moving on.
3. Refresh live branches, commits, PRs, Issues and CI. Old snapshots are not current state.
4. Preserve existing repositories and architecture. No duplicate brain, memory database, repo or master checkpoint.
5. One active writer per file; use isolated branches and review diffs.
6. Never claim designed/implemented/build-verified/device-tested/production-ready as interchangeable.
7. Never inspect secrets, `.env`, DB/WAL/SHM, personal chat or private memory rows during audits.
8. Do not start/stop services, change ports, migrate/delete data, install/roll out APKs or deploy production without a scoped approval and evidence gate.
9. Connected GitHub tools do not provide direct Gemini/Antigravity/Copilot sessions; no automatic external AI orchestration claim.
10. Keep secrets and personal/private data out of GitHub.

## 8. New-chat instruction

> Continue the existing Aadhini OS / NiRa project. Read `docs/coordination/CURRENT_STATUS.md`, then `docs/coordination/WRK_REGISTRY_v0.1.json`, then the relevant scoped reports and design/security rules. Refresh live GitHub branches, commits, PRs, issues and CI. Preserve the accepted architecture: separate Aadhini-OS master app + standalone NiRa companion app sharing one authenticated Aadhini Gateway/Core and one canonical Universal Memory. Do not restart, redesign or create duplicate repos/handoffs/registers. After every completed job/WRK, reread the rules, verify acceptance/evidence, update the existing handoff+registry and checkpoint before proceeding. Resume the highest-priority open implementation gate using evidence only.
