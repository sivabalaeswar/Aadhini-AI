# Aadhini Core v3 — Source Identity & Runtime Portability Audit v0.1

**Date:** 1 January 2027  
**Status:** Read-only source audit; implementation and deployment are not authorized by this report.  
**Repository:** `sivabalaeswar/Aadhini-AI`  
**Audit branch:** `audit/core-v3-source-portability-2027-01-01`  
**Architecture context:** PR #31 offline-first device mesh and Core Host Runtime blueprint.  
**Canonical constraints:** D-01–D-04, WRK-05A–F, WRK-06 security design.

## 1. Executive result

**Disposition: PORTABLE IN PRINCIPLE, NOT PORTABLE/SAFE TO DEPLOY AS-IS.**

The inspected Core v3 snapshot uses Python standard-library modules and cross-platform path/environment APIs. No Termux-only Python package or Android-only API is imported in the inspected file. This is a positive portability signal.

However, the current source is a small Termux-oriented prototype, not the accepted Aadhini Core host runtime. Its persistence, identity, authorization, conversation isolation, task authority and reliability behaviour do not satisfy the canonical architecture. Moving this file to Windows or registering it as a Windows service would carry these gaps forward.

**Recommendation:** Preserve one Core domain/business authority, but do not deploy this prototype directly on Windows. First establish a tested Core application boundary and replace platform-specific runtime, storage/key and process-lifecycle concerns through explicit adapters. Do not fork business rules between Termux and Windows.

## 2. Evidence identity and limitations

### 2.1 Source inspected

- Source snapshot branch: `engineering/wrk-05d-python-core-source-snapshot`.
- File: `backend/python-core/app/aadhini_engine_v3.py`.
- Git blob SHA reported by GitHub: `ed69bac8cf28787527d5ccfc94b3226ab633de49`.
- Owner-confirmed source SHA-256 recorded in `backend/python-core/SOURCE_PROVENANCE.md`: `a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608`.
- Original device path recorded in provenance: `$HOME/aadhini_core/app/aadhini_engine_v3.py`.
- Provenance reports source last-modified timestamp: 2026-11-22 11:11:58 IST.
- Source preservation PR #23 is open/draft and not merged.

### 2.2 Evidence classification

The source text was inspected from the GitHub-preserved owner-confirmed snapshot. The provenance document records a matching owner-confirmed SHA-256. This is not a fresh read from the Motorola device on 1 January 2027, and it does not establish that the live Termux file is unchanged today.

The source snapshot does not include runtime databases, WAL/SHM, secrets, keys, logs, virtual environments or private memory. None were accessed.

This report is a static source review only. No code was executed, no Windows installation was attempted, no live service or port was started, and no device state was changed.

## 3. Runtime and dependency inventory

| Area | Observed in v3 | Portability assessment |
|---|---|---|
| Python | Python 3 syntax, annotations and standard library | Likely portable to a supported Windows Python version; exact version matrix is not yet declared |
| HTTP server | `http.server.ThreadingHTTPServer` | Available on Windows, but prototype security/concurrency behaviour is not an acceptable production boundary |
| Storage | `sqlite3`, WAL mode, local DB file | SQLite is cross-platform; encryption and key custody are not evidenced |
| Paths | `pathlib.Path.home()`, environment overrides, `expanduser()` | Cross-platform API; default hidden-folder layout and Windows ACLs require an adapter/policy |
| Provider transport | `urllib.request` HTTPS call | Cross-platform; secret is placed in provider URL query string |
| Time | UTC datetime and monotonic timer | Cross-platform primitives; deadlines are not propagated end-to-end |
| Concurrency | ThreadingHTTPServer and per-operation SQLite connections | Requires explicit transaction and race review under concurrent requests |
| Process lifecycle | `main()`, blocking `serve_forever()`, KeyboardInterrupt shutdown | Developer-process compatible; no Windows Service integration or supervised lifecycle |
| Scheduler/tasks | No Core task/schedule/approval subsystem in inspected file | Missing required capability, not a portability issue |
| Android APIs | None imported in inspected file | No direct Android API dependency found in this file |
| Third-party packages | No third-party imports in inspected file | Low dependency portability risk; this does not describe the wider project environment |

## 4. Source-level findings

### 4.1 Positive portability properties

- Uses Python standard-library modules only in the inspected source.
- Uses `pathlib` and environment variables rather than hard-coded Android filesystem paths.
- Database and secret-file paths can be overridden through environment variables.
- Provider call uses standard HTTPS URL handling.
- No Termux package manager, Android framework, shell command or Linux-only syscall is referenced in the inspected file.

These properties support a controlled Windows development port, but they are not a deployment approval.

### 4.2 Blocking architecture and security gaps

| ID | Finding | Evidence in source | Required direction |
|---|---|---|---|
| P-01 | Plain SQLite, no SQLCipher open/key path | `sqlite3.connect(DB_PATH)`; no cipher/key setup | Storage adapter and approved encrypted DB/key provider; fail closed |
| P-02 | Weak secret custody | Reads `GEMINI_API_KEY` from environment or plaintext secret file | OS-backed secret provider adapter; never package or log secret |
| P-03 | Provider key in URL query | API key appended to Gemini request URL | Use provider-supported secure header/auth mechanism where available; redact transport diagnostics |
| P-04 | No caller authentication | HTTP handlers accept requests without an authenticated principal | WRK-06 authenticated client and explicit authorization boundary |
| P-05 | No request identity/idempotency | `/chat` and memory mutation routes accept no request ID or durable claim | WRK-05E Core-owned atomic idempotency and replay/conflict semantics |
| P-06 | No shared deadline/retry contract | Per-provider timeout; primary then fallback call can consume separate timeouts | One 60-second logical deadline and at most two retry attempts after initial attempt, only when safe |
| P-07 | Global mode state | Single `session_state(id=1)`; `/mode/switch` changes global row | D-01 per-conversation override, global default and one-turn hint semantics |
| P-08 | Conversation history not isolated | History query has no conversation ID or mode scope | Canonical conversation identity and scoped queries |
| P-09 | Memory model is incomplete | Only category/content/pinned/time; no canonical scopes, expiry, promotion or vault boundary | WRK-05C memory schema/policy; separate encrypted Intimacy vault |
| P-10 | Memory listing exposes content to any reachable caller | `GET /memory/list` returns memory content | Authenticated Core policy checks; remove unauthorised exposure |
| P-11 | Chat persistence is not atomic | User and assistant messages are saved in separate transactions after provider call | One Core transaction with mode/chat and idempotency outcome |
| P-12 | Duplicate memory race | `save_memory_if_new` checks then inserts in separate transactions | Unique canonical constraint and atomic insert/replay |
| P-13 | Task/schedule/approval routes absent | Only health, mode, memory and chat routes appear | WRK-05D Core-owned task/schedule/approval APIs and lifecycle |
| P-14 | Error contract differs | Runtime returns ad hoc `error` payloads; provider failures map to 503; no canonical request_id envelope | WRK-05A/E standard error envelope and status mapping |
| P-15 | Logging is not metadata-only by construction | Exception representations and HTTP request log strings are written | Structured allowlisted metadata; redact paths, payloads and provider details |
| P-16 | No service readiness model | `/health` returns process status and mode only | Separate liveness/readiness/degraded states and dependency checks |

### 4.3 Additional correctness concerns

- `save_message()` is called twice for a chat; a crash between calls can leave only one side of the exchange persisted.
- `save_memory_if_new()` is a read-then-write sequence; concurrent duplicate requests can both insert.
- `ThreadingHTTPServer` permits concurrent handlers, so transaction boundaries and state races must be explicit.
- The source does not define a request body schema/version, principal binding, rate limiting or route-specific authorization.
- The provider API key may be present in the request URL handled by lower-level HTTP diagnostics; URL redaction must be enforced.
- The source's `/health` response reveals whether a provider key is configured. This may be acceptable only behind an authenticated health policy; it should not be exposed to arbitrary callers.
- The current mode tokens include legacy/context values such as `companion`, `bike`, `tv_kids` and `avita_work`, while WRK-05 canonical APIs permit six canonical modes with Gateway-only compatibility mapping.

## 5. Windows portability decision

### 5.1 What can be reused

- Pure Python domain logic after it is separated from the HTTP handler and storage calls.
- Standard-library JSON, time, URL, typing and path utilities.
- Provider orchestration after request identity, secret custody, deadlines and redaction are corrected.
- Synthetic unit fixtures that do not open the live database or access credentials.

### 5.2 What must be adapted or replaced

1. **Runtime host adapter:** explicit config, data, log and secret locations; Windows ACLs; process identity; service start/stop; graceful shutdown.
2. **Storage adapter:** encrypted Core persistence and approved Windows key custody. Plain SQLite must not silently become the production store.
3. **Transport adapter:** authenticated local IPC/HTTP boundary, strict Host/Origin policy, canonical API errors and request correlation.
4. **Provider adapter:** protected secret retrieval, URL/header handling, bounded deadline propagation and safe fallback classification.
5. **Conversation/memory domain:** canonical conversation IDs, mode resolution, scoped memory, expiry, promotion and isolated Intimacy vault.
6. **Reliability layer:** durable request claims, payload conflict, replay, atomic mutation records and crash recovery.
7. **Task domain:** Core-owned task/schedule/approval lifecycle and correlated device adapter results.
8. **Health/supervision:** liveness/readiness, dependency checks, bounded restart and recovery state.

### 5.3 Process boundary

The ThinkPad blueprint's split remains the target:
- Core Host owns canonical business state and policy.
- Gateway is stateless and replaceable.
- Windows Agent owns only local device identity, task claims and execution journal.
- Session Worker owns interactive Excel/GUI operations and runs only inside an eligible logged-in user session.

Do not move Excel COM or GUI automation into a non-interactive Windows Service. Do not add arbitrary remote PowerShell/CMD execution. The inspected Core v3 file does not yet implement this topology.

## 6. Recommended implementation sequence

1. **Source provenance gate:** refresh device source SHA-256 and Git snapshot identity using a read-only command; confirm the file has not changed since the recorded snapshot.
2. **Pure domain extraction:** define interfaces for Core domain, persistence, provider, clock and transport without changing business semantics.
3. **Contract-first tests:** add deterministic tests for D-01 mode isolation, WRK-05C memory scopes, WRK-05D task/approval lifecycle and WRK-05E idempotency/deadlines.
4. **Storage/security adapter:** prove encrypted storage and Windows key custody before any real user data is opened.
5. **Windows process adapter:** run only synthetic-data development processes with ephemeral loopback ports; no service registration or firewall changes.
6. **Gateway/Agent contract tests:** use stubs and device simulators; preserve Core as sole authority.
7. **Backup/restore and crash recovery:** synthetic fixture and disposable-copy Tier 3 tests.
8. **Separate live gate:** only after WRK-05A–F and WRK-06 acceptance, source/device verification and explicit scoped pilot authorization.

## 7. Verification matrix

| Check | Result | Evidence class |
|---|---|---|
| Source text fetched from GitHub snapshot | PASS | Static source inspection |
| Owner-confirmed SHA-256 available in provenance | PASS (historical snapshot record) | Provenance record |
| Python standard-library-only imports in inspected v3 file | PASS | Static source inspection |
| Hard-coded Termux-only API/import found in inspected v3 file | NOT FOUND | Static source inspection |
| Windows Python execution | NOT RUN | Requires isolated Windows environment |
| Windows service lifecycle | NOT RUN | Requires isolated Windows environment |
| SQLCipher/Windows key custody | NOT PROVEN | WRK-06 security gate |
| Authenticated transport | FAIL / ABSENT in inspected file | Static source inspection |
| WRK-05 D-01–D-05E source conformance | FAIL / significant gaps | Static source inspection |
| Tier 1–3 tests for this audit | NOT RUN | No implementation was changed |
| Live Termux/Android verification | NOT RUN | Separately gated |

## 8. Decisions and unresolved prerequisites

- Do not choose Windows SQLite/SQLCipher/key provider solely from availability. WRK-06 must approve and prove the exact combination.
- Do not run two Core writers against one canonical store during host migration.
- Do not assume Termux source and preserved snapshot remain identical without a fresh owner-supplied hash.
- Do not treat a successful Python syntax check as runtime portability or security evidence.
- Do not update D-01–D-04: this audit identifies implementation gaps and does not propose changing the locked decisions.
- D-03 offline delegation and host authority transfer remain subject to explicit architecture reconciliation under PR #31.

## 9. Final disposition

**Core v3 source portability audit: COMPLETE for the preserved source snapshot.**

**Windows runtime readiness: NOT READY.** The source is Python-portable in principle, but it is not contract-conformant or production-secure as-is. The next engineering task is a contract-first Core boundary and adapter implementation on an isolated branch, after fresh source provenance and WRK-06 storage/transport design are established.

No production source, live database, WAL/SHM, secret, key, service, port, firewall, APK, personal file or physical device was changed. No service was started. No deployment or migration was performed.

## 10. Fresh owner-supplied source identity confirmation (1 January 2027)

After the static audit was committed, the owner executed the following read-only command directly in Termux on the Motorola Edge 60 Pro:

```bash
sha256sum "$HOME/aadhini_core/app/aadhini_engine_v3.py"
```

Returned path:
`/data/data/com.termux/files/home/aadhini_core/app/aadhini_engine_v3.py`

Returned SHA-256:
`a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608`

This exactly matches the SHA-256 recorded in the preserved source provenance for the inspected Core v3 snapshot. Therefore, as of the owner-supplied check on 1 January 2027, the live Termux source file content matches the preserved GitHub snapshot content.

**Evidence class:** owner-supplied command output in the ChatGPT conversation; command is read-only. The model did not independently execute the command on the device. No source contents, DB/WAL/SHM, private memory, secrets, keys or logs were read or transferred.

**Effect on disposition:** source identity/provenance freshness gate is now PASS for this file and this check. The Windows runtime readiness disposition remains **NOT READY** because authenticated transport, encrypted persistence/key custody, WRK-05 contract conformance and Windows host lifecycle remain unresolved/unproven. No runtime or deployment approval is implied.
