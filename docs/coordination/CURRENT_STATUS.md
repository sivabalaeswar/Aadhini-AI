# Aadhini Organizer — Master Project State & New-Chat Handoff

**Snapshot:** 2 January 2027 (Asia/Kolkata)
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


## 1-Jan-2027 — WRK-06 recovery checkpoint (PR #11)

The immediate resume point is Aadhini-OS draft PR #11, branch `security/wrk06-externalize-inline-script`, head `b0e6a62cce96718d59fa47b785db99959470f1d8`, stacked on PR #4 head `73018d8a443d8ed78c52c2463ee539d453c1615b`. PR #11 remains OPEN/DRAFT and unmerged. Inline JS/CSS blocks are externalized; `style-src 'self'` is active. **36 inline event attributes remain** (33 onclick, 1 onpointerdown, 2 onsubmit); delegated-handler migration has not been committed, and `script-src 'unsafe-inline'` remains intentionally. Exact-head PR Actions run 53142069861: local JS/CSP checks PASS, Gradle debug build PASS, emulator instrumentation FAIL because emulator-5554 was not found / boot timed out; artifact upload skipped. This is an emulator infrastructure failure, not a compile failure and not a passing instrumentation result. Next action: migrate all 36 handlers to explicit delegated actions preserving form, pointer, and dynamic-template semantics; add strict CSP/negative handler assertions and interaction parity tests; rerun exact-head build/instrumentation; remove script unsafe-inline only after those gates pass. Full recovery note: `docs/coordination/WRK-06_RECOVERY_CHECKPOINT_2027-01-01.md`. PR #4, #3 and Aadhini-AI PR #18 remain separate open POCs; no live Core/Gateway integration, merge, production APK rollout or production security sign-off.


## 1-Jan-2027 — OpenUltron reference adoption mapped to Aadhini (WRK-07)

Owner asked to adapt the reviewed OpenUltron ideas for Aadhini. Created `docs/coordination/WRK-07_OPENULTRON_REFERENCE_ADOPTION_PLAN_v1.0.md` at commit `e9c0af528f02d048639c0814d45146a87dc70637`.

Decision: adopt concepts, not the OpenUltron app wholesale. Proposed Aadhini work includes a permission-scoped native Android Action Agent, typed/allowlisted actions, visible STOP and approval, semantic screen targeting, pre/postcondition checks, Teach-a-task as versioned recipes, and later opt-in notification assistance. Reuse Aadhini's existing local/cloud provider routing and Core-owned Universal Memory; reject localStorage as canonical memory and reject Tailscale/PC pairing as a requirement because the selected Aadhini topology is same-device Android + Termux loopback IPC.

WRK-07 is READY for planning only. Implementation is dependency-gated behind WRK-06 WebView/origin/authenticated IPC security gates and relevant WRK-05 Core identity/memory/task/approval/idempotency contracts. First implementation slice, when eligible: read-only screen inspection and redaction; next a reversible action vertical slice; Teach-a-task only after executor acceptance; notification assistance later. No OpenUltron source, APK or dependency was copied/installed. No Aadhini source, runtime, service, port, database, key, APK or physical-device state was changed. WRK-06 PR #11 remains the immediate active task and must be completed first; all PRs remain unmerged and production security sign-off NOT GRANTED.


## 1-Jan-2027 — TinyASR offline voice input evaluated (WRK-08)

Owner shared `dkaraush/tinyasr` for Aadhini review. Inspected upstream README, `INTEGRATION.md`, `Cargo.toml`, `include/tinyasr.h` and `include/tinylid.h`. TinyASR is a Rust/C-API offline ASR library, not an LLM or voice assistant. It supports streaming partial/final recognition, full-context file transcription, Silero VAD, optional tinylid language identification and 75 languages; Tamil is listed. Upstream describes ~30–38 MiB compressed speech models and ~120 MiB loaded RAM. Android integration uses an ARM64 Rust static library and JNI. Audio input contract is mono 16 kHz float [-1,1], and blocking calls must run off the UI thread.

Decision: register **WRK-08 — TinyASR Offline Voice Input Adoption** as READY for planning/evaluation. Candidate use is local-first, user-initiated push-to-talk/dictation in Aadhini OS and NiRa. Transcript goes through the existing chat composer and Gateway/Core; ASR has no action/tool authority. No always-on microphone, background capture, hidden audio upload, TTS or wake-word scope. Tamil benchmark numbers are upstream-reported only (FLEURS WER/CER 25.0/8.2; Common Voice 17 28.6/4.8) and require owner-device Tamil/English/code-switch testing before default adoption. Device RAM/latency/thermal/battery behavior is not yet measured.

Plan: `docs/coordination/WRK-08_TINYASR_OFFLINE_VOICE_ADOPTION_PLAN_v1.0.md`, commit `f5837d45ae84bf7a06a556f012ea51a31d6e43b4`. Root project license is Apache-2.0; upstream notes Silero VAD MIT and YODAS v3 CC BY 3.0 dataset attribution. No source code, Cargo dependency, native library, model file, APK or runtime permission was added/changed; no microphone capture or model download occurred.

Execution remains gated: inspect actual Aadhini native audio/JNI architecture and supported ABI/toolchain; then build an isolated ARM64/JNI proof-of-concept; verify manifest version compatibility, model integrity and atomic updates; test Tamil, English and code-switching on Motorola Edge 60 Pro; measure memory, latency, thermals, battery and offline/no-network behavior. Connect transcripts to protected Gateway routes only after WRK-06 security boundary is accepted. Manual text input remains fallback. WRK-08 is planning-only and does not preempt active WRK-06 PR #11.


## 1-Jan-2027 — WRK-06 strict-CSP delegated action hardening follow-up

Aadhini-OS PR #12 remains OPEN/DRAFT/unmerged on `security/wrk06-strict-csp-event-delegation`, based on PR #4 WebViewAssetLoader branch. Latest source implementation commit: `e5cc38951e9086972eb6e1d8265eab29fede1d6b`; evidence documentation checkpoint follows at `a385acbc112e2e2a7bd6124ce6f6ba6d9e4ec4dc`.

The strict-CSP implementation removes all 88 original inline event-handler attributes (85 click, 1 pointerdown, 2 submit), uses delegated click/input/pointerdown/submit listeners, and sets `default-src 'none'`, `script-src 'self'`, `style-src 'self'` with no `unsafe-inline`/`unsafe-eval`. Follow-up code review removed the delegated dispatcher’s generic state-property mutation path: UI state changes now use explicit named functions with accepted-value checks, and unsupported calls fail closed. A quote-aware splitter preserves semicolons inside quoted arguments. The source verifier checks CSP directives, absence of inline event/style attributes and blocks, allowlist membership, literal/approved template-bound values, quote-aware parsing and absence of dynamic code execution. Android instrumentation includes navigation, settings overlay, dynamic Tools search focus/query preservation, task/chat markup-injection resistance and semicolon-argument regression assertions. Latest source audit: 90 delegated action attributes, 40 allowlisted functions; zero source-scan failures.

Exact-source CI runs: push run [53176935204](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53176935204) and PR run [53176940821](https://github.com/sivabalaeswar/Aadhini-OS/actions/runs/53176940821). At checkpoint, Node/CSP static verification steps were PASS; Android debug APK build was still IN_PROGRESS and emulator instrumentation had not started. Do not claim build or instrumentation PASS until the exact run finishes. PR review thread list currently empty. PR #12 remains Draft and must not merge before exact-head CI + owner physical interaction regression/review.

WRK-06 parent remains IN_PROGRESS; this closes only a strict-CSP source implementation slice, not the security work package. No authenticated Android Gateway client, pairing, loopback TLS/certificate pinning, Core/Gateway route integration, durable replay store or integrated physical negative matrix is included. No live Termux/Core/Gateway service, port, production DB/key, production APK rollout or deployment was changed. Production security sign-off remains NOT GRANTED.


## 1-Jan-2027 — WRK-06 hosted Android emulator CI provisioning fix

The exact-head PR #12 Actions runs #155/#156 completed source verification and `assembleDebug` successfully but failed before instrumentation tests ran. Log diagnosis: hosted Ubuntu 26.04 runner had no usable KVM accelerator; `reactivecircus/android-emulator-runner` launched the AVD with `-accel off`, and the emulator exited with `Software CPU emulation (-accel off) is not supported. A hardware CPU accelerator is required (or set ANDROID_I_WANT_MY_TCG=yes to force TCG software emulation).` This is an emulator provisioning failure, not a test assertion or Android compilation failure.

Workflow fix committed on PR #12 branch `security/wrk06-strict-csp-event-delegation`: commit `01711579839e9ec56c69a37ffcaee90108674835`. The emulator-runner step now sets `ANDROID_I_WANT_MY_TCG: 'yes'` to explicitly permit TCG software CPU emulation when KVM is unavailable. Exact fix push CI run #159 (`53180198259`) is running; its instrumentation outcome remains pending. PR #12 remains OPEN/DRAFT/unmerged. Do not mark emulator verification complete until run #159 passes. No live service, production data/key, port, deployment or APK rollout was touched; production security sign-off NOT GRANTED.


## 2-Jan-2027 — Owner-approved NOCA-informed cross-device Aadhini direction (WRK-09)

Owner confirmed the target is one Aadhini OS ecosystem spanning the Android phone, laptop and cloud. The shared NiRa identity and Aadhini Core/Gateway remain the single authority for permissions, canonical Universal Memory, task state, approvals, durable idempotency and audit. Device-specific adapters provide Android-native, laptop desktop/browser/terminal and approved cloud execution; no device or worker owns a separate brain or canonical memory.

Created `docs/coordination/WRK-09_NOCA_CROSS_DEVICE_AGENT_ORCHESTRATION_PLAN_v1.0.md` at commit `0361a0bffd28f50c4722e66640ca3c50c76eda0f`. The plan evaluates NOCA concepts: Planner/Executor/Assessor separation, isolated agent sandbox versus target machine, least-privilege controller tools, provider credential separation, approvals, task traces, cancellation and independently verified outcomes. WRK-07 remains the Android-native/OpenUltron-inspired action and Teach-a-task stream; WRK-09 evaluates laptop and cross-device orchestration using shared Core contracts.

WRK-09 is registered READY for architecture planning only in `WRK_REGISTRY_v0.1.json`, commit `810bca7115c2e6b02c6a9a24a2edb4e264c24fe6`. Implementation is dependency-gated behind WRK-06 security integration, WRK-05 Core authority, WRK-07 Android action prerequisites and a laptop environment/threat-model audit. First future implementation slice is laptop-only read-only observation in an isolated branch; reversible actions and cross-device handoff follow only after evidence gates pass.

No NOCA/OpenShell source, binary, container image or dependency was copied/installed. No VM was provisioned, and no phone/laptop/cloud runtime, service, port, database, key, APK or deployment was changed. This is an architecture decision and planning checkpoint, not implementation or acceptance evidence. Existing WRK-06 work remains the immediate priority; production security sign-off remains NOT GRANTED.


## 2-Jan-2027 — PR #12 physical-device testing transition

Aadhini-OS PR #12 remains OPEN + DRAFT + unmerged on branch `security/wrk06-strict-csp-event-delegation`. Current branch head at this checkpoint: `6a5257833d38fe6dc16ea1f074dac7c6abd163cd` (workflow change commit `7faaaf2630585674c4d546db57d954b5427e0a4e`, followed by the physical-device test guide commit).

- Exact-head runs #163/#164 on `0352e11f9177d355335cf2e4d972b3df2a774c8c`: strict-CSP verifier and debug APK build PASS; hosted emulator ADB became unresponsive and Gradle reported `Unknown API Level` / `No compatible devices connected`.
- Runs #165/#166 on `1263fef338a42ae06e589d46b9b89eafc58e33f2`: app-module-only instrumentation removed cross-module test fan-out, but the hosted AVD still could not install the APK. Exact runner error: `cmd: Can't find service: package`. Source verifier + debug APK build + artifact upload PASS; instrumentation assertions did not execute. This is an emulator system-service failure, not a test assertion failure.
- New workflow commit `7faaaf2630585674c4d546db57d954b5427e0a4e` removes the hosted emulator stage. CI now runs source/CSP verification, builds `assembleDebug` and `assembleDebugAndroidTest`, and publishes both `app-debug.apk` and `app-debug-androidTest.apk` as `aadhini-os-wrk06-device-test`.
- Owner-facing guide added: `docs/coordination/WRK-06_PHYSICAL_DEVICE_TEST_GUIDE_2027-01-02.md`. On the physical Motorola Edge 60 Pro, connect ADB from an authorized host and run `gradle --no-daemon --max-workers=1 :app:connectedDebugAndroidTest` from this isolated branch. This runs the actual WebView instrumentation suite on the phone; manual app smoke checks are separate evidence.
- Runs #167/#168 for workflow commit `7faaaf2630585674c4d546db57d954b5427e0a4e` and follow-up PR run #170 for head `6a5257833d38fe6dc16ea1f074dac7c6abd163cd` were IN_PROGRESS at checkpoint. Source verifier passed; app + instrumentation APK assembly was still in progress. Do not claim build/artifact PASS until those exact-head runs complete.
- Owner physical-device instrumentation and visual regression remain NOT RUN. The CI packaging change does not substitute for device evidence; WRK-06 remains IN_PROGRESS and production security sign-off remains NOT GRANTED.

No merge, production APK rollout, live service/port change, production DB/key access or deployment was performed.


### App-module-only package build follow-up (2-Jan-2027)

The first emulator-free workflow command used root aggregate `assembleDebug assembleDebugAndroidTest`. The build step was still in progress on runs #167/#168/#170. Workflow commit `f485206e0c566f8db14c6b70569439e77bcc9116` now scopes packaging to:

```sh
gradle --no-daemon --max-workers=1 :app:assembleDebug :app:assembleDebugAndroidTest
```

This limits packaging to the app under review and serializes Gradle workers. Exact-head push run #173 and pull-request run #174 were IN_PROGRESS at this checkpoint. The test APK build/artifact upload is still pending; no physical-device instrumentation has run. PR #12 head subsequently advanced with evidence-doc commit `0b0ffc06b0990e94e22e6215cdf02f43cd5e18b2`; refresh its PR workflow status before claiming any CI outcome.


### Final CI/device execution split (2-Jan-2027)

The cloud `assembleDebugAndroidTest` packaging path remained slow/in-progress; it is not needed for physical-device instrumentation because `:app:connectedDebugAndroidTest` builds the instrumentation APK as part of execution on the connected ADB host. Final workflow commit `090303ea296db0102c6fa7fb8cb4a3ff2b73bffa` therefore keeps hosted CI to `gradle --no-daemon --max-workers=1 :app:assembleDebug` and publishes only the app debug APK as `aadhini-os-wrk06-device-build`.

The owner test guide was corrected in `0a00a83cb358c53071ebfce24b44288e3f34725e`; PR/evidence description refresh is `654e5f8e613e677a2baad8f754b4a2213701aae7`. On the physical Motorola Edge 60 Pro, use an authorized ADB host and run `gradle --no-daemon --max-workers=1 :app:connectedDebugAndroidTest` from the isolated PR branch. This generates and installs the test APK locally and runs all three instrumentation methods on the phone.

Latest PR head `654e5f8e613e677a2baad8f754b4a2213701aae7` Actions push run #181 and pull-request run #182 were IN_PROGRESS at checkpoint. Source/CSP verification result and final app APK build result are pending in these runs. Owner physical-device instrumentation and visual regression remain NOT RUN. PR #12 remains OPEN/DRAFT/unmerged. WRK-06 remains IN_PROGRESS; production security sign-off NOT GRANTED.
