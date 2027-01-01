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
- Parent [Issue #12](https://github.com/sivabalaeswar/Aadhini-AI/issues/12) and WRK-06B [Issue #14](https://github.com/sivabalaeswar/Aadhini-AI/issues/14) remain OPEN. WRK-06A #13 is closed for source audit only.
- Security/transport design baseline: `WRK-06_SECURITY_TRANSPORT_DESIGN_v0.1.md`. Production security sign-off remains NOT GRANTED.
- **Keystore device gate PASS:** Motorola Edge 60 Pro / Android 17 / API 37. ECDSA P-256 signing, non-exportable private key, TEE hardware-backed key (KeyInfo security level raw=1; not StrongBox), AES-256-GCM wrapping feasibility and missing-key fail-closed passed.
- **Biometric lifecycle gate PASS:** owner screenshots confirm strong-biometric-bound key creation and normal authenticated use, followed by `KEY_PERMANENTLY_INVALIDATED=DETECTED` and `FAIL_CLOSED=PASS` after biometric enrollment change. This is device-scoped evidence only.
- Disposable Android POC: [Aadhini-OS PR #3](https://github.com/sivabalaeswar/Aadhini-OS/pull/3), branch `security/wrk-06-android-keystore-poc`, package `ai.aadhini.wrk06poc`. No network permission, no production app/DB access.
- **Android-native SQLCipher device gate — PASS (owner-reported physical Motorola Edge 60 Pro / API 37, 30 Dec 2026):** pinned `net.zetetic:sqlcipher-android:4.22.0`; app-private disposable DB; `SQLCIPHER_DB_CREATE_WRITE_READ=PASS`, `ENCRYPTED_AT_REST_HEADER_CHECK=PASS`, `WRONG_KEY_REJECTED=PASS`, `CORRECT_KEY_REOPEN=PASS`, `SQLITE_INTEGRITY_CHECK=PASS`, `OVERALL=PASS`. Key handling report: `KEY_STORAGE=ANDROID_KEYSTORE_AES_GCM_WRAPPED`, `DB_KEY_PRINTED=NO`, `DB_KEY_PLAINTEXT_PERSISTED=NO`, `PRODUCTION_DATA_TOUCHED=NO`. This is POC/device-scoped evidence only; no production security sign-off.
- **Build and device evidence:** baseline SQLCipher integration commit `2fea4d5dc8fcf5acc0232e1c0c9ae01f2cd462d2` built successfully in [Actions run 52682697041](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52682697041). Later source adds SAF export/import for a separate test-only interop DB and a Termux ctypes probe. **Latest recorded code build PASS:** commit `5ed4cef94da762a1e6441e037e2ca8ee04c7e2b5`, [Actions run 52683021348](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52683021348). Artifact `wrk06-keystore-poc-debug` (ID `18212522193`) ZIP inspected; contains `app-debug.apk` (8,812,409 bytes). Owner has now supplied the separate Android-native SQLCipher full device report and the cross-runtime import-back screenshot; both are recorded as distinct POC gates.
- **Cross-runtime SQLCipher round-trip — PASS (owner-reported physical device evidence, 30 Dec 2026):** On Termux Python 3.13 with SQLCipher 4.16.0 Community (`libsqlcipher.so.3.53.1`; SQLite library version 3.53.1), the disposable probe reported `ANDROID_CREATED_DB_READ=PASS`, `TERMUX_WRITE=PASS`, `INTEGRITY_CHECK=PASS` and `OVERALL=PASS`. Owner then returned the same `wrk06_interop_disposable.db` to the Android WRK-06 POC. The supplied Android screenshot reports `TERMUX_MODIFIED_DB_IMPORTED=PASS`, `ANDROID_READ_TERMUX_WRITE=PASS`, `OVERALL=PASS`, `DB_SCOPE=DISPOSABLE_ONLY`. **Disposition:** accept the exact Android → Termux read/write/integrity → Android import/read round-trip as PASS for this tested SQLCipher configuration and disposable DB only. Production data untouched. The fixed passphrase is public test material and MUST NEVER be used for real data.
- Earlier source audit recorded a separate Termux native SQLCipher/ctypes disposable create/write/reopen/wrong-key test PASS, but it did not prove Android↔Termux file compatibility or production key custody.
- **Authenticated IPC POC — IMPLEMENTED (isolated / offline only):** Fresh owner-supplied read-only audit on 30 Dec 2026 identifies the Motorola Edge 60 Pro / Android 17 / API 37; Core source at `/data/data/com.termux/files/home/aadhini_core/app/aadhini_engine_v3.py` (17,752 bytes; SHA-256 `a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608`, matching the WRK-05 source identity manifest); Gateway source at `/data/data/com.termux/files/home/Aadhini-AI/gateway_server.py` (7,674 bytes; SHA-256 `b295ae53e70d4ec244739dab7c7ceb76b46b342cf6f6b9c7a6bdacbe8adb7d99`), checkout `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`. No listeners on ports 8765–8768 or matching processes were present at audit time. This clears the fresh source-identity/listener-evidence sub-gate only; it does not prove a deployed Gateway. A standalone P-256 verifier, one-time pairing and freshness/nonce/request-claim ledger plus a pre-auth Gateway boundary helper are in branch `security/wrk-06-authenticated-ipc-poc` @ `e08b832b293eeb3f703d48a1e003b43208fc20ae`, draft [PR #18](https://github.com/sivabalaeswar/Aadhini-AI/pull/18). Local and GitHub Actions run [52694995614](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/52694995614) both report 23/23 tests PASS. POC is not wired to the live Core/Gateway or Android apps.
- **Termux authenticated IPC POC test — PASS (owner-supplied physical-device verification, 30-Dec-2026):** Motorola Edge 60 Pro / Termux ARM64 (`aarch64`), Python 3.13.13, OpenSSL 3.6.3, native `python-cryptography` 48.0.1. Owner ran `python -m unittest discover -s tests -v` from a separate temporary clone of branch `security/wrk-06-authenticated-ipc-poc`; result: **23 tests, 0.549 s, OK**. This confirms the isolated POC suite passes under the Termux 48.0.1 runtime. GitHub Actions remains pinned to `cryptography==46.0.4` for reproducibility; the pin is unchanged. This does not prove live Core/Gateway integration or an Android Keystore-signed request. No live Core/Gateway source, database, service, port, key or APK was changed.
- **Android Keystore ↔ Termux signature cross-verification — PASS (owner-reported physical Motorola Edge 60 Pro / Android 17 / Termux, 30-Dec-2026):** latest disposable POC APK head `3f0fb5b8b33c495b436bd4b051a74ac8e533aad2` built successfully in [Actions run 52696416671](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52696416671); artifact `wrk06-keystore-poc-debug` (ID `18218216637`). Owner exported the public-only Android Keystore ECDSA P-256/SHA256withECDSA DER test vector and ran the verifier in Termux. Reported outputs: `ANDROID_DER_SIGNATURE_VERIFY=PASS`, `TAMPERED_MESSAGE_REJECTED=PASS`, `PUBLIC_KEY_CURVE=P-256`, `SIGNATURE_ENCODING=DER`, `PRIVATE_KEY_EXPORTED=NO`, `PRODUCTION_DATA_TOUCHED=NO`, `OVERALL=PASS`. Accept only for this device/runtime and exact disposable test vector. This proves signature-format interoperability, not canonical IPC envelope signing, pairing, replay protection, Origin, TLS/pinning, live Gateway/Core wiring or production readiness. PR #3 remains draft/open; production security sign-off remains NOT GRANTED.

- **Android canonical IPC request-signing POC — IMPLEMENTED / CI pending (30-Dec-2026):** Aadhini-OS PR #3 adds a separate POC-only Android Keystore P-256 alias and canonical request signer for the exact v0.1 envelope (client_id, timestamp, nonce, request_id, POST method, exact path/query and SHA-256 of exact body bytes). It exports only public X.509 DER key + signature + disposable request fields using SAF; no network request is sent. Explicit POC-key deletion control added. Code commit `8124dd120c99a39acb41cb558c1361c985efa56e`; Android build Actions run [52758339720](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/52758339720) was still in progress at this checkpoint. PR #3 latest head includes README commit `a72df1a6fad11d3e8c168d7c3b38ec153ef79d11`; remains OPEN/DRAFT.
- **Android canonical IPC vector verifier — CI PASS (30-Dec-2026):** Aadhini-AI PR #18 adds `verify_android_ipc_vector.py` and four automated tests against the existing canonical-byte contract. Actions run [52758377245](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/52758377245) succeeded on code head `67c2b27b6888012723aef9955d7fbe46222614a0`; logs show **27 tests, OK** (23 existing + 4 new). README checkpoint commit `51140002995566c5d73ced0e446717280ec017d4`; PR #18 remains OPEN/DRAFT. The tests use Python-generated fixtures; physical Android-exported vector verification remains pending.
- **Still open:** review/merge of PR #18; actual Android Keystore signing/pairing client; exact deployed WebView/native Origin selection; loopback TLS/certificate pinning; Core/Gateway route integration; encrypted persistent replay/idempotency storage and atomic capability side-effects; remaining lock-screen/reinstall/key lifecycle tests; and the integrated security negative-test matrix. Parent WRK-06 and #12/#14 remain OPEN. Production security sign-off remains NOT GRANTED. No live DB, app, service, port, key or APK rollout was changed.

## 5. Source-conformance findings governing implementation

- Inspected G1 Gateway: canonical mode mismatch; ordinary chat can mutate persistent mode; conversation/request IDs are not forwarded correctly; mode+chat is not atomic; memory endpoints are missing; legacy task/schedule/approval routes proxy Bridge; error/correlation/deadline/retry mapping differs from contract; caller-authentication/Host/Origin/CSRF baseline is absent in the inspected Gateway path.
- Inspected Termux Core v3: one global mode row; history not conversation/mode-filtered; reviewed memory schema lacks conversation/vault/expiry scope; reviewed handlers do not evidence target request ID, mode isolation or approval policy.
- Inspected Bridge v02: owns task/schedule/approval records and scheduler pathway, conflicting with Core sole authority.
- Findings are scoped to hash-identified files/functions in the 29-Dec source report. They do not prove uninspected middleware, database encryption state or every runtime path.

## 6. Next execution order

1. **WRK-06 security integration:** The isolated authenticated IPC POC is implemented on branch `security/wrk-06-authenticated-ipc-poc` / draft PR #18; local and GitHub Actions verification passed 23/23 tests. Review the canonical-byte/header proposal and source-evidence gate. Next integration remains separate: confirm the real Android signing/client path and exact Origin, validate the crypto dependency on Termux, choose loopback TLS/pinning, and wire Core verification before any protected route. Then complete lifecycle cases and the integrated negative matrix; production sign-off stays withheld.
2. **WRK-06 authenticated IPC topology — source/listener evidence refreshed:** owner-supplied read-only audit on 30-Dec-2026 confirms the same Motorola Edge 60 Pro host, exact Core/Gateway paths and hashes, Gateway checkout/HEAD, and no listeners/processes on 8765–8768 at audit time. The source identity/listener sub-gate is cleared for an isolated POC only. Same-device loopback remains a candidate, not a deployed transport. No service start, port change, LAN bind or production DB access.
3. **WRK-06 lifecycle/security reconciliation:** verify reinstall/lock-screen and key-loss policy where supported; record device/runtime limitations. Keep production security sign-off withheld until all gates are independently evidenced.
4. **WRK-05 implementation:** after the security boundary is proven, implement Core authority (conversation/mode isolation and memory scopes first; tasks/approvals and durable idempotency next) in an isolated source branch with tests.
5. **Gateway adapter:** keep it stateless; forward identity/IDs; enforce schemas, error/deadline rules; remove Bridge authority only when Core endpoints exist.
6. **WRK-05F:** run Tier 1 mocked, Tier 2 local HTTP/concurrency, Tier 3 disposable-copy migration/integrity tests. Tier 4 physical-device pilot has its own separate GO/NO-GO.
7. After these gates, integrate a single chat vertical slice into Aadhini-OS and standalone NiRa; never duplicate canonical memory.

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


## 9. Owner authorization and 30-Dec-2026 checkpoint

### Standing project authorization
The owner has granted standing permission for the Organizer to independently carry out routine, low-risk, reversible Aadhini OS / NiRa project work through project completion, including analysis, implementation on isolated branches, tests, documentation, GitHub checkpointing and coordination. Ask for suggestions/decisions where useful rather than repeatedly requesting routine approval.

This standing authorization does **not** override platform/tool restrictions, repository protections, the project's security guardrails, or explicit confirmation gates for materially consequential or irreversible actions. Production deployment/APK rollout, live service or port changes, LAN binding, production DB/data access or migration/deletion, secrets/private-key access, and other high-impact external actions remain prohibited unless separately authorized through the applicable explicit gate. Never infer approval to bypass a safety or evidence requirement.

### Latest verified WRK-06 checkpoint
- Aadhini-OS PR #3 is OPEN + DRAFT, base `develop`, head `3f0fb5b8b33c495b436bd4b051a74ac8e533aad2`. Its latest disposable Keystore signature-vector build passed in Actions run 52696416671; artifact ID 18218216637. Owner-reported physical Motorola Edge 60 Pro / Termux verification passed Android DER ECDSA P-256 signature verification and rejected a tampered message. The dedicated POC test key and exported JSON vector were subsequently deleted by the owner. This is signature-format interoperability only.
- Aadhini-AI PR #18 is OPEN + DRAFT, base `main`, head `5258e09003e4c398e6a9253137be4dbcaf4241f9`. Isolated authenticated IPC verifier/boundary POC: 23/23 local tests PASS, GitHub Actions run 52694995614 SUCCESS, and owner-reported Termux ARM64 / Python 3.13.13 / cryptography 48.0.1 suite 23/23 PASS. It is not wired to the Android client or live Core/Gateway.
- Parent WRK-06 Issue #12 and child WRK-06B Issue #14 remain OPEN. PR #3 and PR #18 remain drafts; neither is merged. Production security sign-off remains NOT GRANTED.
- Confirmed POC/device gates: Android Keystore ECDSA P-256 non-exportable TEE-backed key; biometric-enrollment invalidation/fail-closed; Android SQLCipher disposable DB; Android ↔ Termux SQLCipher disposable-file round-trip; Termux authenticated IPC POC suite; Android Keystore ↔ Termux DER signature-vector interoperability.
- Next gate: review PR #18 canonical-byte/header contract, then implement Android Keystore signing of the canonical IPC request envelope and a native client in an isolated disposable branch. Separately decide exact Origin and loopback TLS/certificate pinning. Only after that should Core verification and Gateway forwarding be integrated on an isolated branch with negative tests.
- Still prohibited: live Core/Gateway changes, production DB access, service start/stop, port changes, LAN binding, production APK rollout or deployment without their explicit gates.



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


## 30-Dec-2026 — WebViewAssetLoader hardening prototype started

An isolated Aadhini-OS branch `security/wrk06-webview-assetloader-hardening` and draft [PR #4](https://github.com/sivabalaeswar/Aadhini-OS/pull/4) add AndroidX WebKit 1.14.0, move local HTML loading to the `https://appassets.androidplatform.net/assets/` origin using `WebViewAssetLoader`, disable file/content access, and restrict top-level in-WebView navigation to the exact appassets host. External HTTPS top-level links require a user gesture and open outside the WebView. Global `usesCleartextTraffic=false` is unchanged.

**Not a security sign-off:** remote Tailwind/Google Fonts/Lucide resources remain; the legacy `addJavascriptInterface` is therefore not approved for privileged IPC. No strict resource CSP, origin-scoped message bridge, actual runtime Origin/Host capture, disposable endpoint, negative test matrix, TLS/pinning, Gateway client or Core/Gateway integration is complete. CI lookup immediately after PR creation returned no runs; build status is pending/unverified. No physical-device validation was performed. Full evidence: `docs/coordination/WRK-06_WEBVIEW_ASSETLOADER_HARDENING_CHECKPOINT_2026-12-30.md`. WRK-06 remains IN_PROGRESS; production security sign-off NOT GRANTED.


## 30-Dec-2026 — origin-scoped Android WebMessage bridge update

The same isolated Aadhini-OS PR #4 now removes `addJavascriptInterface` / `@JavascriptInterface` and uses AndroidX `WebViewCompat.addWebMessageListener` restricted to the exact `https://appassets.androidplatform.net` origin. Kotlin rejects messages not from the exact origin or not from the main frame, dispatches only six fixed native UI actions, and returns correlated JSON replies. The HTML caller now uses an asynchronous request/reply wrapper with a five-second timeout; the previous synchronous bridge calls were removed from the inspected call path.

Static source checks confirm: no legacy JavaScript interface remains; exact-origin + main-frame checks exist; the action dispatcher has a fixed allowlist; HTML bridge requests use `postMessage`. This is source inspection only, not runtime proof. Remote Tailwind, Google Fonts and Lucide CDN assets remain in the document. Since remote scripts execute in the same trusted document, the message bridge must not be treated as safe for privileged IPC until third-party runtime assets are removed or otherwise fully controlled and the resource policy is enforced. No instrumentation/Origin capture tests or physical-device tests were run. CI lookup still returned no workflow run. PR #4 remains OPEN/DRAFT; production security sign-off NOT GRANTED.


## 30-Dec-2026 — WebView local-resource isolation implementation checkpoint

Aadhini-OS PR #4, branch `security/wrk06-webview-assetloader-hardening`, now contains an isolated local-resource implementation. The HTML no longer references Tailwind CDN, Google Fonts or Lucide CDN. Exact versions Tailwind CSS 3.4.17 and Lucide 0.474.0 are declared in `package.json`; a Gradle `preBuild` task invokes `scripts/build-web-assets.sh` to generate local `tailwind.css` and copy the Lucide UMD bundle into app assets. Node.js 22 is configured in the branch CI workflow. Generated dependencies are gitignored.

The document CSP now defaults to deny, limits scripts/styles to same-origin plus inline content required by the legacy HTML, restricts images/fonts to same-origin/data, and denies network connections, frames, objects, base URI and form submissions. WebView request interception returns HTTP 403 for non-appassets origins and unknown paths; only same-origin `/assets/` resources are eligible for AssetLoader. Top-level navigation is narrowed to the exact local HTML entry point; external HTTPS navigation still requires a user gesture and opens externally. Global `usesCleartextTraffic=false` remains unchanged.

An Android instrumentation test was added to assert removal of remote runtime references, presence of CSP/local asset references, appassets document origin, the main-frame message bridge and local Lucide runtime. Android CI workflow was updated to include `develop` PRs and an API 35 emulator test step. **No workflow run is currently returned for the latest PR head**; the workflow changes exist only on the draft PR branch, while the current base workflow still only triggers pull requests targeting `main`. Therefore build and instrumentation results are NOT VERIFIED. No physical Motorola device test was performed.

Known limitations: legacy inline scripts, event handlers and dynamic style attributes require CSP `'unsafe-inline'`; a nonce/hash refactor is still required before privileged IPC. The local build pins direct npm package versions but does not yet commit a lockfile, so transitive dependency reproducibility remains incomplete. Runtime-rendered Tailwind utility coverage and visual parity are unverified. PR #4 remains OPEN/DRAFT. No Gateway client, TLS/pinning, pairing, Core/Gateway integration, live service, port, DB, key, secret or production APK was touched. Production security sign-off remains NOT GRANTED.


**Latest PR #4 checkpoint refresh:** head `80f01e3868f11a8fe0b18b915c732b0a4f391d68`; PR remains OPEN/DRAFT against `develop`. Commit workflow lookup returned no runs and combined commit status returned no statuses. The branch now registers WebMessageListener before loading the first document; the instrumentation test includes local asset presence, appassets origin, bridge/Lucide runtime and a CSP-blocked remote fetch probe. These are source/test additions only; no CI or device result is claimed.


**Final source checkpoint refresh:** Aadhini-OS PR #4 head `80f01e3868f11a8fe0b18b915c732b0a4f391d68` includes the WebView third-party notices and latest resource isolation report. PR remains OPEN/DRAFT against `develop`; workflow run and combined status queries remain empty. No CI or physical-device verification is claimed.


## 1 January 2027 — WRK-06 implementation checkpoint (isolated work only)

The WRK-06 security work remains **IN_PROGRESS**. Production security sign-off is **NOT GRANTED**. No PR in this checkpoint was merged; no live Core/Gateway/Termux process, production DB/WAL/SHM, production key, port, installed app, APK rollout or deployment was changed.

### Android WebView hardening

- Aadhini-OS PR #4: https://github.com/sivabalaeswar/Aadhini-OS/pull/4 — branch `security/wrk06-webview-assetloader-hardening`, head `48497b5bcf7acbe93edc21a7f4621d713df8d97b`, OPEN. WebViewAssetLoader exact appassets origin, local-only resources, CSP, navigation controls and Android instrumentation source remain under review.
- PR #4 exact-head Actions run [53158803871](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53158803871): source/build steps PASS, debug APK build PASS; Android emulator instrumentation was still IN_PROGRESS at this checkpoint. The 2 GB userdata setting is a CI-only adjustment following a prior hosted-runner disk allocation failure. No emulator instrumentation PASS is claimed here.
- Aadhini-OS PR #12: https://github.com/sivabalaeswar/Aadhini-OS/pull/12 — branch `security/wrk06-strict-csp-event-delegation`, head `83203c009d88125780af20b56efbabc4f3d61fdd`, OPEN/DRAFT. It removes inline event handlers, uses a strict delegated action allowlist, removes `unsafe-inline` from script/style CSP, and adds a runtime instrumentation test for UI actions.
- PR #12 branch was reconciled with latest PR #4 head using a two-parent Git merge commit; this only updates the isolated branch and does not merge either PR. PR #12 earlier run [53159063777](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53159063777) verified the base reconciliation, but is superseded. The updated exact-head run [53160329645](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53160329645) on head `83203c009d88125780af20b56efbabc4f3d61fdd` reports strict-CSP source verifier PASS; debug APK build was IN_PROGRESS and emulator instrumentation had not started at this checkpoint. Earlier attempts that failed before emulator startup were caused by insufficient hosted-runner space for the AVD userdata partition; tests did not execute in those failed attempts.
- The earlier PR #4 physical Motorola Edge 60 Pro / Android 17 / API 37 evidence covers two WebView resource/navigation tests. It does not cover the new strict-CSP UI-action test. PR #12 physical UI regression remains pending.

### Authenticated IPC verifier POC

- Aadhini-AI PR #18 remains OPEN/DRAFT: https://github.com/sivabalaeswar/Aadhini-AI/pull/18. It is the offline verifier/pairing/replay POC and is not wired into Core, Gateway or an Android HTTP client.
- Aadhini-AI PR #36: https://github.com/sivabalaeswar/Aadhini-AI/pull/36 — branch `security/wrk06-ipc-request-target-hardening`, current head `cb25dd562b649a43a2a622ae88965be343e0e447`, OPEN/DRAFT. It rejects encoded route aliases and hardens the disposable Gateway-boundary OPTIONS check with an explicit allowlist of canonical Aadhini request headers; malformed and unknown requested headers are rejected.
- Exact-head Actions run [53159322762](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53159322762) and push run [53159317317](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/53159317317) both completed SUCCESS. Logs report **35 tests, OK**. This is isolated Python POC evidence only; not live Gateway enforcement.

### Remaining WRK-06 acceptance blockers

1. Implement and review a real Android-native GatewayClient that signs canonical requests with the non-exportable Keystore key, uses explicit one-time pairing, and handles key revocation/reinstall lifecycle.
2. Select and implement loopback TLS/certificate pinning for the actual Termux Gateway endpoint. Signed requests alone do not protect response confidentiality or integrity. No trust-all certificate handling or global cleartext fallback.
3. Wire Gateway Host/Origin/CSRF/Content-Type/preflight enforcement and Core signature/pairing/replay checks before every protected read or mutation. The current auth code is a POC helper and protects no production route.
4. Persist client registry, pairing state and nonce/request claims in approved encrypted storage; prove key custody across Android Keystore ↔ Termux without exporting master keys. The existing SQLCipher cross-runtime pass used a public disposable test passphrase and is not production key custody.
5. Implement Core-owned approval actor identity, exact action/parameter binding, expiry, atomic one-time consumption and replay protection; reconcile dependencies on WRK-05 Core authority/idempotency before any live integration.
6. Verify separate main DB and Intimacy vault keys, backup/restore, rotation, WAL/interrupted writes, lock-screen/reinstall/key-loss lifecycle, metadata-only logging, secret/canary absence and full integrated negative tests.
7. Complete exact-head Android instrumentation and physical Motorola UI regression. Any live pilot, production DB/key/service/port change, APK installation/rollout or deployment requires a separate scoped approval and review.

**Disposition:** accept only the scoped POC/device tests listed above. Do not mark SEC-01–SEC-06 or parent WRK-06 DONE. Keep production security sign-off NOT GRANTED.


### Additional PR #12 source audit (1 January 2027)

A broader source-wide audit found an inline `oninput` handler that the initial verifier did not cover. It has been replaced with delegated `input` handling through the explicit `updateToolSearch` action. The verifier now detects any quoted inline `on...=` attribute; static source inspection on head `83203c009d88125780af20b56efbabc4f3d61fdd` reports zero inline event attributes, no `unsafe-inline`, no `eval`/dynamic Function, and no unapproved delegated action names.

The same branch now HTML-escapes user-controlled task and chat text before inserting it into demo UI templates. Instrumentation was extended to verify search filtering/focus retention and that markup-shaped task/chat text remains inert. Exact-head Android instrumentation is still pending; these assertions are not yet device/CI PASS.

### Gateway/Core integration source boundary (1 January 2027)

Read-only review of Gateway candidate code at Aadhini-AI PR #35 source commit `07f6e41022a1ddf7bab87153b27a21e28e8acde7` confirms its current HTTP Handler does not validate request Host/Origin, has no OPTIONS handler, does not pass authenticated client envelope headers to Core, and uses HTTP for loopback upstreams. The isolated IPC verifier helper is separate and not wired to either Gateway or Core. Do not insert the verifier into Gateway as a replacement for Core-owned authorization. A real Core verifier/pairing store integration and encrypted replay persistence are required before a transport PR can be considered end-to-end.


### Android manifest/WebView baseline spot-check (1 January 2027)

Read-only source checks at Aadhini-OS PR #12 head `83203c009d88125780af20b56efbabc4f3d61fdd` confirm: Android manifest sets `allowBackup=false` and `usesCleartextTraffic=false`; WebView disables file access, content access and mixed content; remote WebView resources are rejected unless served by the exact appassets origin; the message bridge checks exact `APP_ORIGIN` and main-frame status; no explicit WebView debugging enablement call exists; shipped UI JS contains no `localStorage`/IndexedDB access or literal OpenAI/Gemini provider-key strings. This is source evidence only, not dynamic penetration testing or full data-flow assurance. WebView DOM storage remains enabled but is not currently used by this JS source.


### 1 January 2027 — emulator command-line correction and latest strict-CSP source scan

- PR #4 current head `e16638c4b482c2f4dc07a017b94eee1b3a2e7570` now adds explicit Android Emulator `-partition-size 2048` to the launch options, in addition to `disk-size: 2G`. The previous CI attempts #53158803871/#53159063777 still failed because setting the AVD config did not override the emulator's default userdata creation size (7,372.80 MB requested; only ~7,279 MB available). The documented emulator CLI flag is now passed directly to the emulator process. Exact-head PR #4 Actions run [53161075945](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53161075945) is IN_PROGRESS; no pass is claimed. PR #4 is OPEN/DRAFT, not merged.
- PR #12 current head `9a92557ffbc6660a9ae8717896cc544f59810a4f` is OPEN/DRAFT, based on PR #4 current head. It includes a two-parent merge commit reconciling PR #4 changes without merging either PR, explicit emulator `-partition-size 2048`, strict-CSP event delegation, delegated Tools search input, escaping of user task/chat content, and instrumentation tests for search and markup-shaped task/chat input.
- Exact-head PR #12 runs [53161394667](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53161394667) (push) and [53161402538](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53161402538) (pull_request) are IN_PROGRESS at the checkpoint. Earlier exact-head runs [53161136524](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53161136524) and [53161130169](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53161130169) are for the reconciled pre-latest-verifier commit and were still in progress when last checked. Do not treat them as latest source proof.
- Static source audit at PR #12 head `9a92557ffbc6660a9ae8717896cc544f59810a4f`: **0 inline event attributes across HTML and JS template tags**, 90 delegated action attributes, 0 unapproved action names, strict script-src/style-src self-only with no `unsafe-inline`, delegated input handling present, no `eval` or dynamic Function, user search/task/chat text escaped before template insertion; instrumentation source includes search filter/focus and markup-shaped task/chat inertness assertions. This is static source evidence only; latest Android build/instrumentation is not yet complete.


### 1 January 2027 — latest Android CI phase update

- Aadhini-OS PR #4 exact-head run [53161075945](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53161075945), head `e16638c4b482c2f4dc07a017b94eee1b3a2e7570`: debug APK build **PASS**; Android WebView emulator instrumentation **IN_PROGRESS** after explicit `-partition-size 2048`. No final result yet.
- Aadhini-OS PR #12 exact-head push run [53161394667](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53161394667) and PR run [53161402538](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53161402538), head `9a92557ffbc6660a9ae8717896cc544f59810a4f`: strict-CSP source verifier **PASS**, debug APK build **PASS**, Android WebView emulator instrumentation **IN_PROGRESS**. Neither exact-head run has final conclusion at this checkpoint.
- Older PR #4 run #53158803871 and PR #12 run #53159063777 failed before instrumentation because the emulator attempted its default 7,372.80 MB userdata allocation. Those runs predate the explicit `-partition-size 2048` correction and are not evidence of an app code failure.
