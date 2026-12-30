# Aadhini Organizer — Master Project State & New-Chat Handoff

**Snapshot:** 30 December 2026 (Asia/Kolkata)
**Coordinator:** Aadhini Organizer (ChatGPT)
**Canonical index:** `docs/coordination/WRK_REGISTRY_v0.1.json`
**Strict rule:** After every completed job/WRK, reread this handoff, the registry and applicable design/security rules; compare acceptance criteria; update the same checkpoint before moving on. Do this even when the owner does not remind you.

## 1. Continuity and authority

- This is the only first-read cross-project handoff. `WRK_REGISTRY_v0.1.json` is the canonical repository/WRK index.
- Read scoped reports/design docs after these two files. Do not create duplicate master handoffs, repositories or decision registers.
- Refresh branches, commit SHAs, PRs, issues and CI before every new chat/task.
- GitHub is the durable project source of truth. ChatGPT Memory is a supporting context, not a complete archive.
- After every job: inspect applicable rules and acceptance criteria, verify actual evidence, record completed/pending/blocked, update the existing registry and handoff, then proceed.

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
- Avatar acceptance requirements remain targets, not completed features.

## 3. Repository roles

| Repository | Role | Current classification |
|---|---|---|
| [Aadhini-AI](https://github.com/sivabalaeswar/Aadhini-AI) | Gateway/Core platform, contracts, security and coordination | Active engineering + canonical docs |
| [Aadhini-OS](https://github.com/sivabalaeswar/Aadhini-OS) | Master Android app and Agents; active `develop` | Active, integrations pending |
| [Newavatar](https://github.com/sivabalaeswar/Newavatar) | Separate NiRa 3D companion prototype | Active prototype; security blockers |
| [NiRa-Android](https://github.com/sivabalaeswar/NiRa-Android) | Earlier Freya/voice prototype | Legacy/reference; preserve |
| [AaNira](https://github.com/sivabalaeswar/AaNira) | Private AmitAI-derived client/feature reference | Legacy/private reference; preserve |
| [NiRa-2.0](https://github.com/sivabalaeswar/NiRa-2.0) | Modular NiRa planning and migration design | Planning/foundation |
| [Backup](https://github.com/sivabalaeswar/Backup) | Submodule pointers to selected legacy repos | Not a self-contained backup |
| [Niraworld](https://github.com/sivabalaeswar/Niraworld) | Separate Unity world concept | Planning only |

Preserve histories. Never merge or delete projects merely because names overlap.

## 4. Verified work status

### WRK-00 — Organizer / continuity
- Organizer charter, registry, templates and handoff merged through [PR #1](https://github.com/sivabalaeswar/Aadhini-AI/pull/1), merge commit `77e49027b3881de70f474a501ff1a709462f2178`.
- Verified evidence pack promoted through [PR #17](https://github.com/sivabalaeswar/Aadhini-AI/pull/17), merge commit `480526e224c28345fd2d8c017a25b117980ed63c`.
- Older [PR #4](https://github.com/sivabalaeswar/Aadhini-AI/pull/4) was closed unmerged as superseded; it targeted the historical organizer branch and carried stale snapshots.
- External AI cross-chat dispatch is not connected. Checkpointing remains a required manual GitHub workflow.

### WRK-02 — Aadhini-OS mapping
- Mapping report: [WRK-02 UI / Native / Gateway / Core map](https://github.com/sivabalaeswar/Aadhini-OS/blob/develop/docs/coordination/WRK-02_UI_NATIVE_GATEWAY_CORE_INTEGRATION_MAP.md), report commit `7082305735cc64c8500b46df2ae5bca70f1f6295`.
- [Aadhini-OS Issue #1](https://github.com/sivabalaeswar/Aadhini-OS/issues/1) closed on 30 December for mapping/documentation only.
- This is not live app-to-Core integration. Inspected app source still has a WebView/HTML shell, limited native bridge and demo/in-memory features; no authenticated native GatewayClient is verified.

### WRK-03 — Architecture decisions
- **DONE.** D-01 through D-04 anchors are in the existing `engineering/DECISIONS.md` on `main`; no duplicate register was created.
- D-01: global default plus per-conversation overrides; ordinary chat mode is a one-turn hint; explicit mode-switch changes a sticky override.
- D-02: Core-owned unified Memory API; UI/Gateway do not access canonical SQLite; Core owns scopes, expiry, promotion and deletion.
- D-03: Core owns task/schedule/approval policy and authoritative outcomes; Bridge is advisory/compatibility only.
- D-04: Android owns OS runtime permissions; Core owns app-level approval validation/consumption/replay; sensitive storage encrypted and audit logs metadata-only.
- Detailed policy lives in the mainline WRK-05 canonical baseline and final WRK-05A–05F documents.

### WRK-04 — Gateway G1 / G2 evidence
- **DONE.** G1 source/mock-CI and fresh G2 read-only Termux runtime audit are complete; [Issue #2](https://github.com/sivabalaeswar/Aadhini-AI/issues/2) closed on 28 December.
- G1 branch `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`; [Actions run 51651595490](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/51651595490) succeeded.
- G2 found no live listeners (expected under manual-service workflow), source defaults with NiRa Core and Bridge both on 8765, Core v3 on 8766 and Gateway 8768 unallocated/unverified.
- G2 result: GO for read-only contract remediation; NO-GO for live integration. No service or port change was made.
- Report: `WRK-04_G2_DEVICE_AUDIT_RESULT_2026-12-28.md`.

### WRK-05 — Gateway/Core contract and source conformance
- **Policy/design complete:** 13/13 Product Owner decisions recorded; final WRK-05A–F design documents and canonical baseline v1.0 are on `main`.
- **Read-only evidence complete:** WRK-05.1 #11, WRK-05.2 #15 and WRK-05.3 #16 are closed. Six Termux source files were hash-identified; structural inventory and allowlisted semantic review completed.
- **Engineering not complete:** parent [Issue #3](https://github.com/sivabalaeswar/Aadhini-AI/issues/3) and child #5–#10 remain open. The 29-Dec conformance audit verified significant G1/Core v3/Bridge v02 mismatches in the inspected paths.
- **Live/production gate:** NO-GO for live integration, APK rollout or production deployment. No runtime source, DB, APK, UI, service or port was changed by read-only reviews.
- Canonical evidence: `WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md`, `WRK-05A_FINAL_API_CONTRACT_RECONCILIATION_v1.0.md` through `WRK-05F_FINAL_INTEGRATION_VERIFICATION_PLAN_v1.0.md`, `WRK-05_SOURCE_VS_CONTRACT_GAP_AUDIT_2026-12-29.md`, `WRK-05_SOURCE_CONFORMANCE_AND_FINAL_GATE_2026-12-29.md`.

### WRK-06 — Security and Android transport
- Parent [Issue #12](https://github.com/sivabalaeswar/Aadhini-AI/issues/12) and WRK-06B [Issue #14](https://github.com/sivabalaeswar/Aadhini-AI/issues/14) remain open. WRK-06A #13 is closed as a source-only audit.
- Security/transport design is documented. Android-app Keystore signing/key lifecycle, Android SQLCipher, cross-runtime DB compatibility and authenticated IPC proof have NOT been run.
- Termux native SQLCipher/ctypes disposable DB POC is limited evidence only, not Android Keystore proof or production sign-off.
- P0 implementation started: separate disposable Keystore POC app in Aadhini-OS PR #3 (`https://github.com/sivabalaeswar/Aadhini-OS/pull/3`), branch `security/wrk-06-android-keystore-poc`, package `ai.aadhini.wrk06poc`.
- It contains ECDSA P-256 sign/verify, private-key non-exportability/public-key export checks, KeyInfo security-level reporting, AES-256-GCM in-memory dummy DB-key wrap/unwrap, missing-key fail-closed and test-alias cleanup. No network permission, production app or DB access.
- Initial CI SDK setup failures were fixed. A subsequent Kotlin compile failed on a `ByteArray` helper expression, corrected in commit `89f0d232b42efc5149d7049443b174987be72324`.
- **Build PASS:** [Actions run 52663134094](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52663134094) completed successfully for that commit.
- Uploaded artifact: `wrk06-keystore-poc-debug` contains `app-debug.apk` (860,276 bytes; retention through 13 January 2027). The ZIP was downloaded and its contents verified; a convenience APK copy is available in this conversation.
- Aadhini-OS PR #3 remains draft/open. Owner supplied the full on-device report from Motorola Edge 60 Pro, Android 17/API 37.
- **Device POC PASS:** ECDSA P-256 generation/sign/verify PASS; private key non-exportable PASS; public key exportable PASS; AES-256-GCM dummy-key wrap/unwrap PASS; missing-key fail-closed PASS; aliases cleaned; no production data touched.
- **Hardware finding:** `KEY_SECURITY_LEVEL_RAW=1` = Android `TRUSTED_ENVIRONMENT` (TEE); `KEY_INSIDE_SECURE_HARDWARE=true`. This is hardware-backed TEE, not StrongBox.
- **Lifecycle POC implementation:** Aadhini-OS PR #3 now includes a separate biometric-authenticated ECDSA key configured for invalidation when biometric enrollment changes, a BiometricPrompt use check, `KeyPermanentlyInvalidatedException` fail-closed reporting and a delete control for the POC alias.
- **Updated build PASS:** runs [52666799537](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52666799537), [52666811892](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52666811892) and [52666828064](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52666828064) all completed successfully for the biometric lifecycle POC changes.
- Latest artifact `wrk06-keystore-poc-debug` (artifact ID `18204824740`) was downloaded and ZIP inspected; it contains `app-debug.apk` (864,148 bytes; expires 13 January 2027). The updated APK has not yet been installed/run on Motorola.
- Follow-up diagnostic commit `372f1ae378f4127929b203534599122ccc58921d` adds a POC-only key-creation marker so a missing alias after prior creation is reported as `BIOMETRIC_KEY=MISSING_AFTER_CREATION`, `FAIL_CLOSED=PASS`, `INVALIDATION_CAUSE=UNCONFIRMED` rather than claiming permanent invalidation. **Build PASS:** [Actions run 52674718034](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52674718034). Latest artifact `wrk06-keystore-poc-debug` contains `app-debug.apk` (864,644 bytes; expires 13 January 2027); ZIP downloaded and inspected. Install/retest on Motorola is pending.
- **Biometric enrollment invalidation DEVICE PASS:** owner supplied follow-up Motorola screenshots. After biometric-bound key creation and successful baseline authenticated use, the later report showed `KEY_PERMANENTLY_INVALIDATED=DETECTED` and `FAIL_CLOSED=PASS`. Accept this specific enrollment-change invalidation gate on Motorola Edge 60 Pro / Android 17 / API 37. This resolves the earlier ambiguous `BIOMETRIC_KEY=NOT_FOUND` report for the latest test sequence.
- **Still not proven:** reinstall/lock-screen lifecycle, Android SQLCipher, Termux/Core cross-runtime SQLCipher compatibility and authenticated IPC. `PRODUCTION_SECURITY_SIGNOFF=NOT_GRANTED_BY_POC` remains in force.
- WRK-06B first Keystore feasibility/device gate is accepted as PASS for this device and exact test scope; parent WRK-06 and Issue #12/#14 remain open.
- The first POC does not force a permanent key-invalidation event; that remains a separate device lifecycle test.
- Updated WRK-06B Issue #14 with the implementation/CI progress. Physical Motorola Edge 60 Pro execution remains the next acceptance gate.

## 5. Source-conformance findings governing implementation

- Inspected G1 Gateway: canonical mode mismatch; ordinary chat can mutate persistent mode; conversation/request IDs are not forwarded correctly; mode+chat is not atomic; memory endpoints are missing; legacy task/schedule/approval routes proxy Bridge; error/correlation/deadline/retry mapping differs from contract; caller-authentication/Host/Origin/CSRF baseline is absent in the inspected Gateway path.
- Inspected Termux Core v3: one global mode row; history not conversation/mode-filtered; reviewed memory schema lacks conversation/vault/expiry scope; reviewed handlers do not evidence target request ID, mode isolation or approval policy.
- Inspected Bridge v02: owns task/schedule/approval records and scheduler pathway, conflicting with Core sole authority.
- Findings are scoped to hash-identified files/functions in the 29-Dec source report. They do not prove uninspected middleware, database encryption state or every runtime path.

## 6. Next execution order

1. **WRK-06 P0:** build a disposable Android Keystore POC APK and obtain real Motorola Edge 60 Pro evidence.
2. **WRK-05 implementation:** after the key/authentication boundary is proven, implement Core authority (conversation/mode isolation and memory scopes first; tasks/approvals and durable idempotency next) in an isolated source branch with tests.
3. **Gateway adapter:** keep it stateless; forward identity/IDs; enforce schemas, error/deadline rules; remove Bridge authority only when Core endpoints exist.
4. **WRK-05F:** run Tier 1 mocked, Tier 2 local HTTP/concurrency, Tier 3 disposable-copy migration/integrity tests. Tier 4 physical-device pilot has its own separate GO/NO-GO.
5. After these gates, integrate a single chat vertical slice into Aadhini-OS and standalone NiRa; never duplicate canonical memory.

## 7. Non-negotiable operating rules

1. Read this file, then `WRK_REGISTRY_v0.1.json`, then all applicable architecture/design/security/WRK documents.
2. After **every** completed job/WRK, compare against acceptance criteria and evidence rules; update this exact handoff and registry before proceeding.
3. Refresh live branches, commits, PRs, issues and CI. Old snapshots are not current truth.
4. Preserve repositories and architecture. No duplicate brain, memory DB, repo or master checkpoint.
5. One active writer per file; isolated branches and reviewed diffs.
6. Never conflate designed, implemented, build-verified, device-tested and production-ready.
7. Never inspect secrets, `.env`, DB/WAL/SHM, personal chat or private memory rows during audits.
8. Do not start/stop services, change ports, migrate/delete data, install/roll out APKs or deploy production without a scoped approval and evidence gate.
9. Do not claim external AI cross-chat dispatch if those sessions are not connected.
10. Keep secrets and personal/private data out of GitHub.

## 8. New-chat instruction

> Continue the existing Aadhini OS / NiRa project. Read `docs/coordination/CURRENT_STATUS.md`, then `docs/coordination/WRK_REGISTRY_v0.1.json`, then applicable scoped reports/design/security rules. Refresh live GitHub branches, commits, PRs, issues and CI. Preserve the accepted architecture: separate Aadhini-OS master app + standalone NiRa companion app sharing one authenticated Aadhini Gateway/Core and one canonical Universal Memory. Do not restart, redesign or create duplicate repos/handoffs/registers. After each completed job/WRK, reread the rules, verify acceptance/evidence, update the existing handoff+registry and checkpoint before moving on. Resume the highest-priority open implementation gate using evidence only.
