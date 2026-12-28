# WRK-05F — Integration & Regression Verification (Final Strategy)

- **Project:** Aadhini OS (`sivabalaeswar/Aadhini-AI`)
- **Workstream:** [WRK-05F](https://github.com/sivabalaeswar/Aadhini-AI/issues/10) (Parent: [WRK-05](https://github.com/sivabalaeswar/Aadhini-AI/issues/3))
- **Assigned Agents:** Antigravity — Primary Test Strategy Designer; Gemini Pro — Independent Review; ChatGPT — Final Integration Gate
- **Engineering Baseline:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d` (identical Gateway/test blobs to `fix/windows-invalid-core-readme-path` @ `029f0cd7a42e60e9eacec4df31c9e9698dd418a5`)
- **Incorporated Inputs:**
  - `WRK-03` D-01–D-04 (`docs/coordination/WRK_REGISTRY_v0.1.json` on `coordination/wrk-05-contract-remediation` @ `316329cbcd21552dff500c38366a579e77899aef`)
  - `WRK-04` G1/G2 Findings (`docs/coordination/WRK-04_G2_DEVICE_AUDIT_RESULT_2026-12-28.md` and `archive/` audits)
  - `WRK-05A` Contract Draft (`docs/contracts/WRK-05A_GATEWAY_CORE_API_CONTRACT.md` on `wrk-05a-contract-reconciliation` @ `a6016ab643f6a463138c6613fe3c93045f4bf995`)
  - `WRK-05B` Mode Isolation Final Specification (`docs/architecture/WRK-05B_CONVERSATION_MODE_ISOLATION.md`)
  - `WRK-05E` Gateway Reliability Audit ([Issue #9 comment](https://github.com/sivabalaeswar/Aadhini-AI/issues/9#issuecomment-8152822935))
  - `WRK-05C` Locked Decisions ([Issue #7](https://github.com/sivabalaeswar/Aadhini-AI/issues/7); **note:** Gemini's WRK-05C report itself is not yet published in GitHub)

> **Scope & Operational Constraint:** Read-only verification strategy. No runtime code, test files, databases, ports, or Termux services were altered or started. Under the owner's manual Termux workflow, Termux services are not 24/7 daemons; Stage 4 live tests must start services only for an explicitly approved test window and stop them immediately afterwards.

---

## 1. Baseline Evidence, Confirmed vs. Unresolved Contract State

### 1.1 Verified Baseline Hashes (from WRK-05A Section 7, `c818021`)

| Repository Path | Role | SHA-256 |
|---|---|---|
| `gateway_server.py` | HTTP adapter, routing, status/error mapping, transport | `5806B3038F76734091309133DB537336665F952C710CCDC9281914A9F8AE27C6` |
| `gateway_contract.py` | G1 request validation, serialization, `bridge_action_status`, `safe_error` | `C1AA504660AA91F180DB7398BE762BBC4863F2676125C1C88A4C7334820EC5C6` |
| `tests/test_gateway_server.py` | 13 mocked dispatcher tests (`MockTransport`) | `CECC4F84BB083666D0548E710BB308DEFAC46AD5ECE7B966727078D7C53753E0` |
| `tests/test_gateway_contract.py` | 14 pure unit contract helper tests | `3A410A87485ED64941151C94E94F54CACCF306DEA605D6C62FD8BFBCB0664DA5` |
| `aadhini-android/.../AadhiniCore.kt` | In-process Kotlin Core wiring | `6B220D1ABEFB7197F3A95A17352B8CEC33130E40F1DAF182E9797CB989E64131` |
| `aadhini-android/.../MainActivity.kt` | Current Android chat path instantiating `AadhiniCore` | `937C0086B818B86ABC309D09B2E41CE68B2CDE0AD385D64FCF5C5F06823DFB59` |

### 1.2 Confirmed Requirements vs. Unresolved Contract Points (No Route Invention)

| Area | Confirmed / Locked Behavior | Unresolved / Pending Approval (`[Pending Freeze]`) |
|---|---|---|
| **End-to-End Path** | `Android UI -> Gateway -> Core -> AI Provider -> Core -> Gateway -> Android UI`. Gateway is stateless; `provider`/`model` emitted only when reported by Core. | Exact Termux Core v3 route shapes (`WRK-05.1`); target Android client branch (`WRK-05A` Q10); `effective_mode` vs `mode` response key (`WRK-05A` Q3). |
| **Modes (D-01 / 05B)** | 6 modes (`Normal`, `Work`, `Task`, `Emotional`, `Guardian`, `Intimacy`); global default + isolated conversation override; unset inherits default; close/reopen resets to `Normal`; Intimacy never auto-activates. | Disposition of `SUPPORTED_MODES` legacy/device tokens (`companion`, `bike`, `tv_*`, `avita_work`); exact Core mode-override & session-reset routes (`WRK-05A` Q3–Q4). |
| **Memory (D-02 / 05C)** | Core owns Global Personal Memory & Conversation Context scopes; Intimacy permanent & encrypted/isolated; Normal 7-day temp expiry preserves permanent chat history; cleanup uses grouped checkbox approval (no auto-delete; Intimacy excluded by default). | **Gemini WRK-05C deliverable missing from GitHub**; exact Core/Gateway memory & cleanup endpoints/schemas (`WRK-05A` Q5); encryption key handling (`WRK-06`). |
| **Tasks / Approvals (D-03 / 05D)** | Core owns task records, lifecycle, schedules, approval policy; Bridge is advisory only; planning/`approval_ready`/`pending`/`approved_ready` never equal `succeeded` without Core-authoritative executor confirmation. | **WRK-05D deliverable missing from GitHub**; exact Core task/schedule/approval routes; whether Bridge `/discuss`, `/schedule`, `/scheduled`, `/approve` delegate or disable (`WRK-05A` Q6, Q8). |
| **Reliability & Errors (05E)** | Request validation, `request_id` correlation, deduplication, controlled timeout/retry (never blindly retry non-idempotent writes), honest `503`/`504` split, safe error codes preserving `404` & `code`, legacy `/chat` + `/health` parity. | Exact `request_id` TTL/storage, conflict status (`409` vs `422`), retry bounds (`WRK-05A` Q7), Core/Bridge error bodies (`WRK-05A` Q9). |
| **Security & Transport (D-04 / 06)** | Loopback-only (`127.0.0.1`), runtime Android permissions, Core approval verification, encrypted storage, metadata-only audit logging; frozen Android UI unchanged. | **WRK-06** controls (caller auth, `Origin`/`Host`/`Content-Type` CSRF checks, WebView `OPTIONS`/CORS, approval replay/expiry, Android `usesCleartextTraffic` / `8765` port cutover). |

---

## 2. Separate Four-Tier Test Strategy

Mocked passing tests (`27/27` in G1 baseline) **never** establish live integration. All verification executes across four strictly separated tiers:

1. **Tier 1 — Mocked Unit & Contract Tier (`Mocked`):**
   - Pure Python `unittest` against `gateway_contract.py` and isolated Core resolver/retention/idempotency logic using `:memory:` SQLite and injected deterministic clocks (`fake_now`). Zero sockets bound.
2. **Tier 2 — Local Loopback HTTP & Concurrency Tier (`Local HTTP`):**
   - Binds Gateway `ThreadingHTTPServer` to ephemeral `127.0.0.1:0` (never `8765–8768`) against real loopback stub Core/Bridge/Provider HTTP servers. Exercises real HTTP framing, timeouts, connection-refused errors, concurrency, `BrokenPipeError`, `OPTIONS`/CORS, and auth/CSRF rules.
3. **Tier 3 — Fixture & Non-Destructive Dry-Run Tier (`Fixture`):**
   - Tests audited legacy client payload fixtures (`Newavatar`, `NiRa-Android`, `AadhiniCoreClient`, Bridge `planning_only`/`approved_ready`) and runs additive SQLite schema migration dry-runs strictly against sanitized backup **copies** (never live Termux DBs).
4. **Tier 4 — Live Loopback & Physical Device Tier (`Live-Device`):**
   - Executed on Motorola Edge 60 Pro + Termux **only after Stages 0–3 pass**, fresh Termux DB backup is verified, and port allocation (`8765`/`8768`) is approved. Termux services are started manually for the scoped test window and stopped immediately upon completion.

---

## 3. Comprehensive Verification Test Matrix (10 Required Areas)

### Area 1: End-to-End Chat Path (`Android -> Gateway -> Core -> AI Provider -> Core -> Gateway -> Android`)

| Field | `VER-E2E-01` | `VER-E2E-02` |
|---|---|---|
| **Objective** | Verify Gateway <-> Core <-> Provider translation, `request_id`/`conversation_id` forwarding, and truthful `provider`/`model` metadata over HTTP. | Verify live end-to-end Android UI -> Gateway -> Core v3 -> Gemini -> Core v3 -> Gateway -> Android UI/TTS/Avatar path. |
| **Preconditions** | WRK-05A approved; Gateway & Core contract code merged on isolated branch. | Stages 0–3 passed; WRK-05.1 Core v3 snapshot verified; G2 port allocation approved; fresh Termux DB backup verified; target Android APK built. |
| **Steps** | 1. Start stub Provider, Core, and Gateway on `127.0.0.1:0`.<br>2. `POST /v1/chat` with `request_id`, `conversation_id`, `message`, `mode="normal"`, `client`, `locale`.<br>3. Repeat with stub Core omitting `provider`/`model`. | 1. Manually start Core v3 & Gateway on approved Termux loopback ports.<br>2. Send Tamil/English text & voice turns from target Android app.<br>3. Inspect redacted audit metadata & UI/TTS/avatar output.<br>4. Stop Core & Gateway services. |
| **Expected result** | Gateway forwards full context to Core, returns `200` with matching IDs, effective mode, reply, and Core-reported `provider`/`model`; omitted provider metadata stays absent. | Android displays Core reply, TTS speaks cleanly, avatar transitions states without UI change; audit log confirms real Gateway -> Core -> Provider traversal (not offline fallback). |
| **Evidence to capture** | Raw `unittest` output, loopback HTTP trace (secrets scrubbed), exact commit SHA. | APK commit SHA, temporary listener snapshot, redacted Gateway/Core audit entries, screen/log record, service-stop confirmation. |
| **Tier Classification** | `Local HTTP` | `Live-Device` |
| **Dependencies / Blockers** | **Blocked by:** WRK-05A approval (`e784563` open questions Q2, Q3). | **Blocked by:** BLK-01 (WRK-05A), BLK-02 (WRK-05.1), BLK-04 (WRK-06), BLK-05 (port `8765`/`8768` & Android client choice). |

### Area 2: Six Modes & Per-Conversation Isolation

| Field | `VER-MODE-01` | `VER-MODE-02` |
|---|---|---|
| **Objective** | Verify acceptance of all 6 locked modes (`Normal`, `Work`, `Task`, `Emotional`, `Guardian`, `Intimacy`), rejection of unsupported tokens, and removal of global `/mode/switch`. | Verify concurrent/interleaved conversations isolate mode overrides and `conversation_messages` with zero cross-thread bleed. |
| **Preconditions** | WRK-05A locks mode token casing & legacy alias disposition; WRK-05B mode validation implemented. | Core v3 and Gateway implement request-scoped resolution without global `/mode/switch` + `/chat` (`gateway_server.py` `L103–L113`). |
| **Steps** | 1. Validate/dispatch each of the 6 canonical modes.<br>2. Test invalid mode (`"made_up"`) and legacy token per WRK-05A.<br>3. Inspect Core transport call list. | 1. Launch 2 concurrent threads: Thread A sends 20 turns for `Conv A` (`Work`); Thread B sends 20 turns for `Conv B` (`Task` or omitted).<br>2. Interleave legacy `POST /chat`.<br>3. Inspect responses and test SQLite `conversation_messages`. |
| **Expected result** | All 6 locked modes accepted; unknown tokens return `422` without silent remapping; Gateway never sends global `/mode/switch`. | `Conv A` resolves `Work` on every turn, `Conv B` resolves `Task`/global default on every turn, and Core history queries strictly partition `Conv A` vs `Conv B`. |
| **Evidence to capture** | Raw test logs, Core call log assertions (`0` `/mode/switch` calls). | Multi-threaded test output (`0` failures), test SQLite row-scope dump (synthetic text only). |
| **Tier Classification** | `Mocked` + `Local HTTP` | `Local HTTP` |
| **Dependencies / Blockers** | **Blocked by:** WRK-05A Q3 (`Normal` vs `companion` and device tokens). | **Blocked by:** WRK-05A Q2–Q4 + WRK-05.1 Core v3 mode/history schema snapshot. |

### Area 3: Global Default Inheritance & App Restart Reset to Normal

| Field | `VER-MODE-03` | `VER-MODE-04` |
|---|---|---|
| **Objective** | Verify global default + per-conversation override precedence (`Normal` default, `Conv A = Work`, `Conv B` dynamic inheritance). | Verify Intimacy never auto-activates and full app close/reopen resets active mode to `Normal`. |
| **Preconditions** | WRK-05A freezes mode-override/default endpoints (`[Pending Freeze]`); WRK-05B schema active in test Core DB. | WRK-05B cold-start reset contract approved in WRK-05A (`WRK-05A` Q4). |
| **Steps** | 1. Set global default = `Normal`; set `Conv A = Work`; leave `Conv B` unset.<br>2. Verify `Conv A` (`Work`) & `Conv B` (`Normal`).<br>3. Update global default -> `Guardian`; re-query both.<br>4. Clear `Conv A` override (`null`). | 1. *Mocked/Local:* Attempt global default = `Intimacy`; send `Intimacy` from `scheduler`/`background` source; activate `Intimacy` interactively, invoke cold-start session reset and Core restart, then send omitted-mode turn.<br>2. *Live-Device:* Enter `Intimacy` on Motorola, force-stop app, reopen app. |
| **Expected result** | Step 3 updates `Conv B` dynamically to `Guardian` while `Conv A` keeps `Work`; Step 4 moves `Conv A` to `Guardian`. | Global default rejects `Intimacy` (`422`); non-interactive Intimacy denied (`403`/`422`); reopened app and restarted Core launch in `Normal` without auto-resuming `Intimacy`. |
| **Evidence to capture** | State-transition test table and raw `unittest` output. | Local reset & restart logs; device launch logs + screen confirmation showing `Normal` on reopen. |
| **Tier Classification** | `Mocked` + `Local HTTP` | `Local HTTP` (logic/restart) + `Live-Device` (Android lifecycle) |
| **Dependencies / Blockers** | **Blocked by:** WRK-05A freeze on global-default & conversation-override wire routes. | **Blocked by:** WRK-05A Q4 cold-start reset contract + Android client selection. |

### Area 4: Memory Scopes, 7-Day Temporary Expiry, Permanent History & Intimacy Isolation

| Field | `VER-MEM-01` | `VER-MEM-02` | `VER-MEM-03` |
|---|---|---|---|
| **Objective** | Verify Core-only memory persistence (`UI -> Gateway -> Core -> Storage`), Global Personal vs. Conversation Context scopes, promotion, and non-sensitive default metadata. | Verify 7-day temporary memory expiry in `Normal` mode never deletes permanent General chat history. | Verify Intimacy history persistence, encrypted/isolated boundary, and identity continuity without cross-mode leakage. |
| **Preconditions** | WRK-05C report published & routes frozen in WRK-05A (`[Pending Freeze]`); isolated test DB. | WRK-05C retention/expiry rules implemented using injectable `fake_now` clock. | WRK-05C + WRK-06 encrypted vault contract defined. |
| **Steps** | 1. Assert Gateway has zero `sqlite3` imports/access.<br>2. Save Conversation Context & Global Personal items via contracted Gateway memory route.<br>3. Promote temp item.<br>4. Call `/v1/chat` and inspect `memory` object. | 1. Save `Normal` chat turns + temp memory at `T0`.<br>2. Advance clock to `T0 + 6d 23h` -> verify active.<br>3. Advance clock to `T0 + 7d + 1s` -> run expiry/read.<br>4. Query chat history and temp memory. | 1. Persist turns & memories in `Intimacy`.<br>2. Prompt & list memory in all 5 standard modes (`Normal`, `Work`, `Task`, `Emotional`, `Guardian`).<br>3. Scan test SQLite DB on disk.<br>4. Restart session and explicitly re-enter `Intimacy`. |
| **Expected result** | Core owns all writes; scopes remain separate; `/v1/chat` returns metadata only (`used`/`saved`/`source_id`, no private content). | Expired 7-day temporary memory stops surfacing as active temp memory; **100% of original chat history remains intact**. | Zero Intimacy messages/memories appear in standard prompts or memory lists; disk payload is ciphertext; explicit re-entry retains Intimacy history & NiRa identity continuity. |
| **Evidence to capture** | Static import check, memory API payload logs, scope-promotion assertions. | Fake-clock test log + pre/post row-count table confirming permanent history preserved. | Standard-mode prompt dumps, DB ciphertext scan (no plaintext leak), restart test log. |
| **Tier Classification** | `Mocked` + `Local HTTP` | `Mocked` + `Fixture` (temp SQLite) | `Local HTTP` + `Fixture` + `Live-Device` |
| **Dependencies / Blockers** | **Blocked by:** **Missing WRK-05C deliverable** & WRK-05A Q5. | **Blocked by:** **Missing WRK-05C deliverable** (retention schema & expiry rules unverified). | **Blocked by:** **Missing WRK-05C deliverable** + WRK-06 encryption mechanism (`D-04`). |

### Area 5: Memory Cleanup Approval & No Automatic Deletion

| Field | `VER-MEM-04` |
|---|---|
| **Objective** | Verify low-storage cleanup builds a grouped checkbox list (`keyword`, `heading`, `date`), performs zero automatic deletion, deletes only confirmed selections, and excludes Intimacy history by default. |
| **Preconditions** | WRK-05C cleanup contract defined (`[Pending Freeze]`); test DB seeded with standard temp/permanent items + Intimacy history. |
| **Steps** | 1. Trigger low-storage signal without user confirmation -> verify row counts unchanged.<br>2. Fetch grouped cleanup candidates -> inspect `keyword`/`heading`/`date` grouping and verify Intimacy exclusion.<br>3. Submit cleanup with `confirmed=false` (expect zero deletions), then with 1 of 3 items checked and `confirmed=true`. |
| **Expected result** | Zero rows deleted automatically or when `confirmed=false`; only the 1 checked item is deleted; unchecked items and all Intimacy history remain intact. |
| **Evidence to capture** | Pre/post row counts by scope, raw grouped candidate JSON payload, negative-confirmation log. |
| **Tier Classification** | `Local HTTP` + `Fixture` (plus `Live-Device` UI checkbox smoke test once client wired) |
| **Dependencies / Blockers** | **Blocked by:** **Missing WRK-05C deliverable** (cleanup endpoint & schema undocumented). |

### Area 6: Core-Owned Tasks, Schedules & Approvals

| Field | `VER-GOV-01` | `VER-GOV-02` |
|---|---|---|
| **Objective** | Verify Core authority over tasks/schedules/approvals (`D-03`), Bridge non-authority, and runtime enforcement of `bridge_action_status` (`gateway_contract.py` `L66–L73`). | Verify full Core task/schedule lifecycle: creation -> due wake-up/notification -> explicit approval -> allowlisted execution -> verified completion audit. |
| **Preconditions** | WRK-05D contract approved (`WRK-05A` Q6, Q8); Gateway calls `bridge_action_status` on Bridge compatibility paths or delegates to Core. | WRK-05D scheduler/executor + WRK-06 approval auth/replay controls implemented. |
| **Steps** | 1. Route Bridge states (`planning_only`, `approval_ready`, `pending`, `approved_ready`, `completed` without `executor_confirmed=True`) through Gateway `/discuss`, `/schedule`, `/scheduled`, `/approve`.<br>2. Verify Bridge routes cannot mutate Core task state or claim success. | 1. Create scheduled task in Core.<br>2. Advance schedule due time.<br>3. Test denied approval, expired approval, and valid single-use approval followed by allowlisted execution & audit event. |
| **Expected result** | None of planning, `approval_ready`, `pending`, `approved_ready`, or unconfirmed `completed` map to `succeeded`; Core remains authoritative. | Denied/expired tasks never execute; valid approval executes once, emits `succeeded` only after executor confirmation, and writes metadata-only audit log. |
| **Evidence to capture** | Gateway dispatch logs for `/schedule`, `/scheduled`, `/approve`, `/discuss` and `bridge_action_status` assertions. | State trace (`scheduled -> awaiting_approval -> executing -> succeeded`), executor log, metadata audit entry. |
| **Tier Classification** | `Fixture` + `Local HTTP` | `Local HTTP` (stub executor) + `Live-Device` (Android notification/Mobile Agent adapter) |
| **Dependencies / Blockers** | **Blocked by:** **Missing WRK-05D deliverable**; `gateway_server.py` (`L14`, `L85–L92`) does not yet call `bridge_action_status` and passes Bridge routes raw. | **Blocked by:** WRK-05D contract + WRK-05.1 Bridge v02 deep audit + WRK-06 approval replay/auth controls. |

### Area 7: Duplicate Requests, Request IDs, Timeout, Retry & Unknown Execution Outcomes

| Field | `VER-REL-01` | `VER-REL-02` |
|---|---|---|
| **Objective** | Verify `request_id` generation/forwarding, idempotent duplicate protection, and payload-conflict rejection (`WRK-05E`). | Verify end-to-end timeout budget enforcement, read-only bounded retries, zero blind retries on writes, and honest unknown-outcome reporting. |
| **Preconditions** | WRK-05E reliability rules locked in WRK-05A (`WRK-05A` Q7); Gateway forwards `request_id` and persists dedupe state. | Fault-injecting loopback stub Core supporting artificial latency and mid-flight response drops after Core commit. |
| **Steps** | 1. Send `/v1/chat` without and with `request_id`; assert Core receives `request_id`.<br>2. Replay same `request_id` + identical payload sequentially & concurrently.<br>3. Replay same `request_id` + altered `message`/`mode`.<br>4. Trigger pre-validation `400`/`404`/`413`/`422` errors. | 1. Inject Core latency exceeding Gateway end-to-end timeout budget (within Android `30s` `readTimeoutMs`).<br>2. Inject transient `503`/timeout on `GET /health` vs `POST /v1/chat`, `/approve`, `/schedule`.<br>3. Simulate Core committing write then dropping connection before reply. |
| **Expected result** | Identical replay returns cached outcome and calls Core **once**; payload mismatch returns conflict (`409` / per WRK-05E/05A); all error envelopes retain non-null `request_id`. | Safe idempotent read retries stay bounded; non-idempotent writes are **never blindly retried**; post-timeout ambiguous execution reports `504`/unknown/unconfirmed (never `succeeded`). |
| **Evidence to capture** | Upstream call-count assertions (`calls == 1`), concurrent test output, conflict response payloads. | Elapsed request timing logs, upstream write call count (`1`), `504`/unknown-outcome payload logs. |
| **Tier Classification** | `Local HTTP` | `Local HTTP` |
| **Dependencies / Blockers** | **Blocked by:** WRK-05A Q7 & WRK-05E freeze on dedupe window, conflict status code, and restart persistence. | **Blocked by:** WRK-05A/05E retry policy & end-to-end timeout budget (`gateway_server.py` `L20` currently bounds per-`urllib`-op only). |

### Area 8: Error Handling & Gateway / Core Unavailability

| Field | `VER-ERR-01` | `VER-ERR-02` |
|---|---|---|
| **Objective** | Verify status-accurate, redacted safe error envelopes across all handler and upstream failure modes (`WRK-05E`). | Verify legacy `/chat` + `/health` compatibility and honest offline degradation when Core or Gateway is stopped. |
| **Preconditions** | WRK-05E error fixes merged (`safe_error` preserves `code`, maps `404` -> `not_found`, splits `503` refused vs `504` timeout, fixes `/mode/switch` `422` masking). | Loopback Gateway with Core stopped + audited legacy fixtures (`Newavatar`, `NiRa-Android`, `AadhiniCoreClient`). |
| **Steps** | 1. Send malformed JSON (`400`), non-UTF8 (`400`), negative/bad `Content-Length`, `>65536` body (`413`), unknown path (`404`), unsupported method (`405`/`501`), Core connection refused, Core timeout, Core `400`/`500`/non-JSON/oversized response, and simulated secret exception.<br>2. Verify HTTP status & JSON error envelope. | 1. Stop Core stub; query `GET /health`, `POST /v1/chat`, legacy `POST /chat`.<br>2. Stop Gateway; run Android client `/health` & `/chat` flow.<br>3. Run legacy `POST /chat` & `GET /health` against representative Core fixtures. |
| **Expected result** | Refused -> `503`; timeout -> `504`; unknown path -> `404 not_found` (not `internal_error`); invalid/oversized Core -> `502`; zero secrets, paths, or stack traces emitted. | Stopped Core yields honest `503` (never `504` or fake success); legacy fixtures preserve `data.reply` and Core health fields; Android displays offline state gracefully without crash. |
| **Evidence to capture** | Socket error-matrix test log + negative canary secret substring check. | Stopped-Core loopback log, legacy fixture comparison diff, Android offline log/screen capture (Stage 4). |
| **Tier Classification** | `Local HTTP` | `Fixture` + `Local HTTP` + `Live-Device` |
| **Dependencies / Blockers** | **Blocked by:** WRK-05E + WRK-05A error table approval (`gateway_contract.py` `L75–L86`). | **Blocked by:** WRK-05.1 Core v3 `/health` and `/chat` error payload capture. |

### Area 9: Android Regression & Transport Compatibility

| Field | `VER-AND-01` |
|---|---|
| **Objective** | Verify frozen Android UI/voice/TTS/3D avatar behavior does not regress and Android HTTP/WebView transports integrate cleanly without UI redesign. |
| **Preconditions** | Target Android client selected (`WRK-05A` Q10); CI Gradle build green; WRK-06 transport fixes applied if WebView/HTTP calls Gateway (`usesCleartextTraffic`/`networkSecurityConfig` for `127.0.0.1`, allowlisted WebView `OPTIONS`/CORS). |
| **Steps** | 1. Run CI Gradle build + unit tests (`aadhini-core`, `aadhini-platform`, `aadhini-android`) and log commit SHA separately from device validation.<br>2. Test Gateway socket handling for `OPTIONS` preflight, chunked POST, query string forwarding, and client disconnect (`BrokenPipeError`).<br>3. On Motorola: run typed chat, Tamil voice STT/TTS, avatar states (`IDLE -> THINKING -> SPEAKING -> ERROR`), and offline fallback check. |
| **Expected result** | CI compiles cleanly; Gateway handles `OPTIONS`, chunked framing, and disconnects without crashing worker threads; Motorola UI/avatar remain unchanged and complete requests within Android `30s` read timeout. |
| **Evidence to capture** | Gradle CI run URL + SHA (build-only), Python HTTP handler test log, Motorola regression checklist (live stage). |
| **Tier Classification** | `Local HTTP` + `Fixture` (CI) + `Live-Device` (Motorola) |
| **Dependencies / Blockers** | **Blocked by:** Target Android client decision (`MainActivity.kt` in `c818021` uses in-process `AadhiniCore` without `usesCleartextTraffic`, while `Newavatar`/`NiRa-Android` target `8765`/`8766` and require CORS/`OPTIONS`); WRK-06 transport hardening. |

### Area 10: Security & Privacy Verification (D-04 / WRK-06 Dependencies)

| Field | `VER-SEC-01` |
|---|---|
| **Objective** | Verify D-04 requirements: Android runtime permissions, Core approval authority, caller auth/CSRF/loopback defenses, encrypted storage, and metadata-only audit logging. |
| **Preconditions** | WRK-06 security controls and WRK-05B/05C encrypted vault specs implemented; synthetic canary secret tokens used (`CANARY_SECRET_DO_NOT_LOG`). |
| **Steps** | 1. Verify `127.0.0.1` loopback bind and rejection of userinfo bypass URLs (`http://127.0.0.1:8766@evil.example`).<br>2. Send unauthenticated requests, disallowed `Origin`/`Host`, and `Content-Type: text/plain` POSTs to mutating endpoints.<br>3. Replay used approval ID, submit expired approval, and tamper with parameters/mode post-approval.<br>4. Scan logs, `/health`, errors, WebView `localStorage`, and test SQLite files for canary secrets or plaintext Intimacy data.<br>5. Deny `RECORD_AUDIO` / notification runtime permissions on Android and verify behavior. |
| **Expected result** | 1. Malformed URL rejected at startup.<br>2. Unauthenticated/bad-Origin/non-JSON mutating requests rejected (`401`/`403`/`415`).<br>3. Replayed/expired/tampered approvals rejected (`403`/`409`/`410`), zero execution.<br>4. Zero canary keys or Intimacy plaintext in audit logs, `/health`, errors, or non-Intimacy DB rows.<br>5. Denied OS permissions fail gracefully without bypass. |
| **Evidence to capture** | Security test log, automated log/DB plaintext scan output, Android permission-denial logcat (Stage 4). |
| **Tier Classification** | `Local HTTP` + `Fixture` + `Live-Device` |
| **Dependencies / Blockers** | **Blocked by:** **WRK-06** (caller auth, `Origin`/`Host`/CSRF policy, approval replay/expiry enforcement, encrypted storage rollout — explicitly out of WRK-05A/05E scope). |

---

## 4. Unresolved Blockers

| Blocker ID | Description | Blocked Scope | Required Resolution |
|---|---|---|---|
| **BLK-01** | **WRK-05A Draft Unapproved** (`a6016ab`, 12 unresolved questions) | All Stage 1+ implementation & contract tests | ChatGPT/Organizer approval of WRK-05A open questions (modes, forwarded context, response/action keys, error/retry policy, target Android client). |
| **BLK-02** | **Termux Core v3 & Bridge v02 Source Snapshots Missing (WRK-05.1)** | `VER-E2E-*`, `VER-MODE-02..04`, `VER-MEM-*`, `VER-GOV-*`, `VER-ERR-02` | Sanitized read-only capture + SHA-256 manifest from Termux without `.env`/secrets/DB rows. |
| **BLK-03** | **WRK-05C & WRK-05D Deliverables Absent from GitHub** | `VER-MEM-01..04`, `VER-GOV-01..02` | Publication of Gemini's WRK-05C memory/cleanup spec and Codex's WRK-05D task/schedule/approval spec. |
| **BLK-04** | **WRK-06 Security & Android Transport Controls Pending** | `VER-AND-01`, `VER-SEC-01`, all `Live-Device` gates | WRK-06 scoping & implementation (auth, CSRF/`Origin`/`Content-Type`, WebView `OPTIONS`/CORS, approval replay/expiry, vault encryption). |
| **BLK-05** | **Port `8765`/`8768` Allocation & G2 Pilot NO-GO** | `Live-Device` Stage 4 tests | Resolve `8765` NiRa Core/Bridge collision, allocate Gateway port, confirm target APK branch, and obtain separate live-pilot approval. |

---

## 5. One-Pass Execution Order & Pass/Fail Exit Gates

1. **Stage 0 — Contract & Snapshot Freeze:**
   - Obtain `WRK-05.1` sanitized Core v3 & Bridge v02 source snapshots with SHA-256 hashes, publish **WRK-05C** + **WRK-05D**, and finalize Organizer sign-off on **WRK-05A** + **WRK-05B** + **WRK-05E**.
   - **Exit Gate:** Zero `[Pending Freeze]` items remaining in WRK-05A/B/C/D/E contracts.
2. **Stage 1 — Tier 1, Tier 2 & Tier 3 Automated Validation (CI):**
   - Implement and run all `Mocked`, `Local HTTP`, and `Fixture` suites (`VER-E2E-01`, `VER-MODE-01..04` local, `VER-MEM-01..04` local, `VER-GOV-01..02` local, `VER-REL-01..02`, `VER-ERR-01..02` local, `VER-AND-01` socket/CI, `VER-SEC-01` local) on isolated branches with single-writer file locks.
   - **Exit Gate:** `py_compile` + `unittest` + loopback HTTP + concurrency + SQLite backup-copy migration dry-runs + redaction checks **100% pass** in CI with raw logs.
3. **Stage 2 — WRK-06 Security & Port Cutover Sign-Off:**
   - Verify WRK-06 auth, CSRF/`Origin`/`Content-Type`, WebView CORS/`OPTIONS`, approval replay/expiry, and vault encryption (`VER-SEC-01` local pass); record port cutover & rollback plan (`BLK-05` closed).
   - **Exit Gate:** Zero unresolved P0/P1 security defects and approved port map.
4. **Stage 3 — Stage 4 Live Loopback & Motorola Pilot (Manual Termux Window Only):**
   - Capture fresh verified Termux DB backup (`BACKUP_MANIFEST.json` OK).
   - Manually start approved Core/Gateway services for the test window **only**; run `VER-E2E-02`, `VER-MODE-04` (device), `VER-GOV-02` (device), `VER-ERR-02` (device), `VER-AND-01` (device), `VER-SEC-01` (device).
   - **Mandatory Teardown:** Stop all Termux services immediately after verification and confirm zero lingering listeners (`ss`/`netstat`).
   - **Exit Gate:** All live tests pass with redacted evidence, frozen UI untouched, zero secret/Intimacy leaks, and rollback confirmed before closing WRK-05 as **DONE**.
