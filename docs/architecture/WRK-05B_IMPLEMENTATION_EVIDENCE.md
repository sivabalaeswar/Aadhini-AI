# WRK-05B Implementation Evidence — Conversation Mode Isolation Reconciliation

## 1. Change Scope & Branch Metadata

- **Workstream:** WRK-05B — Mode Isolation Reconciliation (Aadhini OS / NiRa)
- **Canonical Specification:** `docs/coordination/WRK-05B_FINAL_MODE_ISOLATION_RECONCILIATION_v1.0.md` (on `main`)
- **Base Branch:** `engineering/aadhini-gateway-v1` (`c8180219c06ac41158e17f4b9d681e45fd4ec25d`)
- **Implementation Branch:** `feat/wrk-05b-mode-isolation`
- **Modified / Added Files (WRK-05B only):**
  - `backend/core_mode_isolation.py` (new Core authoritative mode & Intimacy vault module)
  - `gateway_contract.py` (updated stateless WRK-05B validation & error envelopes)
  - `gateway_server.py` (updated stateless routing without `_mode_lock` or `/mode/switch`)
  - `tests/test_gateway_contract.py` (reconciled Gateway contract unit tests)
  - `tests/test_gateway_server.py` (reconciled Gateway mocked integration tests)
  - `tests/test_wrk05b_mode_isolation.py` (WRK-05B unit, migration, and local loopback HTTP integration suite)
  - `docs/architecture/WRK-05B_IMPLEMENTATION_EVIDENCE.md` (this report)

---

## 2. Source Audit Summary & Pre-Fix Gaps

Audit performed against existing Android, Gateway, Core, and documented runtime baselines:

1. **Gateway Contract (`gateway_contract.py` pre-change L5, L35, L85):**
   - `SUPPORTED_MODES` accepted 10 legacy/context tokens (`companion`, `bike`, `tv_kids`, `tv_entertainment`, `tv_work`, `avita_work`, etc.) while omitting canonical `normal` and `intimacy`.
   - `validate_request` generated replacement `conversation_id = str(uuid4())` instead of requiring caller-supplied `conversation_id`.
   - `safe_error` omitted WRK-05A canonical error fields (`"ok": false`, `"retryable"`, `403 permission_denied`, `404 resource_not_found`, `409 idempotency_conflict`).
2. **Gateway Server (`gateway_server.py` pre-change L21, L103–113):**
   - Held global `_mode_lock` and mutated Core state via `POST /mode/switch` before message-only `POST /chat`, causing per-turn global mode leakage and stripping `conversation_id`, `request_id`, `mode`, `client`, and `locale`.
   - Lacked canonical `/v1/mode/default` (`GET`/`PUT`), `/v1/conversations/{conversation_id}/mode` (`GET`/`PUT`), and `/v1/session/reset` (`POST`) routing, as well as legacy `/chat` boundary isolation.
3. **Core Runtime Baseline (documented remote Termux audit `aadhini_engine_v3.py`, SHA-256 `a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608`, L89–128, L306–360):**
   - Used singleton `session_state(id=1)` global mode and unscoped `conversation_messages` / `memory_items` tables without per-conversation `mode_override`, `vault_scope`, or Intimacy isolation.
   - Live Termux files and production DBs were **not** modified from this VM.
4. **Android Shell & Frozen Kotlin Skeleton (read-only audit; preserved untouched per WRK-05B UI freeze):**
   - `aadhini-android/src/main/kotlin/ai/aadhini/android/ui/MainActivity.kt` L26 instantiates local in-process `AadhiniCore()` with no Gateway HTTP client or cold-start `POST /v1/session/reset`.
   - `aadhini-android/src/main/AndroidManifest.xml` L9–35 omits `usesCleartextTraffic`; `aadhini-android/build.gradle.kts` L17–21 sets `targetSdk = 34` and `BuildConfig.GEMINI_API_KEY`.
   - `aadhini-core/src/main/kotlin/ai/aadhini/core/engine/BasicContextEngine.kt` (L1–38), `ConversationEngine.kt` (L1–8), and `ContextType.kt` (L1–10) contain frozen Kotlin interfaces/stubs lacking conversation-scoped mode overrides.

---

## 3. Reconciled Implementation Details

1. **Authoritative Core Mode & Intimacy Engine ([`backend/core_mode_isolation.py`](../../backend/core_mode_isolation.py)):**
   - Enforces solely the six canonical modes (`normal`, `work`, `task`, `emotional`, `guardian`, `intimacy`), rejecting `companion` and the five context tokens (`bike`, `tv_kids`, `tv_entertainment`, `tv_work`, `avita_work`) as modes inside Core (`400 invalid_request`), while allowing context tokens in optional `environment` metadata.
   - Implements [`CoreModeStore`](../../backend/core_mode_isolation.py#L226) with two separate SQLite databases (`main_db_path` and `intimacy_db_path`, defaulting to `:memory:`):
     - Dynamic global default inheritance (`get_default_mode`, `set_default_mode`) rejecting `intimacy` as global default (`400 invalid_request`).
     - Independent per-conversation overrides (`get_conversation_mode`, `switch_conversation_mode`) including `mode: null` override reset to dynamic inheritance.
     - Atomic mode switch + first `message` execution invoking `_provider_fn` prior to `COMMIT` and rolling back both mode override and chat messages on provider failure, backed by canonical JSON SHA-256 `idempotency_records` (`409 idempotency_conflict` on payload mismatch).
     - One-turn hint (`mode_hint` on `chat`) never persisting or altering `mode_override`.
     - Dedicated `__legacy_default__` slot for legacy `POST /chat` turns, blocking `intimacy` (`403 permission_denied`).
     - Strict `vault_scope` immutability (`standard` vs `intimacy`) and AES-256-GCM authenticated encryption (`_VaultCipher`, 96-bit nonce; key supplied externally; ephemeral key permitted only for in-memory tests) for `intimacy_messages` and `intimacy_memory_items`.
     - Standard modes query `main_db` only and never enumerate or read Intimacy IDs, dates, quotes, messages, or memories.
     - Interactive unlock tracking (`_unlocked_intimacy` keyed to in-memory `_session_epoch`) cleared by `reset_session` (`POST /v1/session/reset`) so the new app session starts in `normal` without overwriting the persistent global default, and blocks Intimacy auto-resumption while preserving Intimacy vault history.
     - Character identity trait pipeline (`propose_identity_trait`, `decide_identity_trait`, `remove_identity_trait`) enforcing non-verbatim abstraction (`400` on quotes/verbatim substrings), storing no Intimacy conversation IDs in `main_db`, requiring `user_interactive` approval (`403` otherwise), and never deleting Intimacy history on rejection or removal.
     - Migration helper (`migrate_legacy_core_tables`) requires an externally provisioned stable 32-byte key and refuses, before mutation, if legacy Intimacy message or memory rows are detected. Cross-database copy/delete is not claimed safe; a staged/replay-safe migration remains pending.
2. **Stateless Gateway Reconciliation ([`gateway_contract.py`](../../gateway_contract.py), [`gateway_server.py`](../../gateway_server.py)):**
   - Removed global `_mode_lock` and eliminated `/mode/switch` + message-only `/chat` calls from `/v1/chat`.
   - Enforces required `conversation_id` on canonical `/v1/chat` (`400 invalid_request`), forwards full request context to Core `POST /v1/chat`, and adds stateless routing for `GET`/`PUT /v1/mode/default`, `GET`/`PUT /v1/conversations/{conversation_id}/mode`, and `POST /v1/session/reset`.
   - Restricts `companion -> normal` translation exclusively to the legacy `POST /chat` Gateway boundary (`translate_legacy_mode_payload`) while rejecting `intimacy` (`403`) and context tokens (`400`) as modes.
   - Emits WRK-05A canonical error envelopes (`ok`, `request_id`, `status`, `error.{code,message,retryable}`) while preserving redaction of upstream failure strings.
   - Preserves existing Bridge routes (`/discuss`, `/schedule`, `/scheduled`, `/approve`) untouched.

---

## 4. Evidence Classification

### A. Source Evidence (Repository Files Audited / Changed)
- **Changed in this branch:** `backend/core_mode_isolation.py`, `gateway_contract.py`, `gateway_server.py`, `tests/test_gateway_contract.py`, `tests/test_gateway_server.py`, `tests/test_wrk05b_mode_isolation.py`, `docs/architecture/WRK-05B_IMPLEMENTATION_EVIDENCE.md`.
- **Untouched by policy:** `docs/coordination/*`, `docs/contracts/*`, `tools/wrk06-ipc-poc/*`, Android UI/Kotlin sources (`aadhini-android/*`, `aadhini-core/*`), Bridge routes, CI workflow `.github/workflows/gateway-tests.yml`.
- **Not accessed:** Secrets, `.env` files, private databases, production/Termux data.

### B. Test Evidence (Executed in VM)
- Syntax compilation:
  - `python3 -B -c "import py_compile, tempfile; [py_compile.compile(f, cfile=tempfile.mktemp(), doraise=True) for f in ('gateway_contract.py','gateway_server.py','backend/core_mode_isolation.py')]"` -> exit 0 (`py_compile ok`).
- Test suite (`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v`):
  - **Tier 1 (Unit & Mocked Gateway + Isolated SQLite `CoreModeStore`):** 36 tests (`test_gateway_contract.py`: 15 tests; `test_gateway_server.py`: 13 tests; `test_wrk05b_mode_isolation.py` `WRK05BCoreAuthorityUnitTests`: 8 tests including temp-DB legacy migration).
  - **Tier 2 (Live Local Loopback HTTP `Gateway` <-> `CoreModeHTTPHandler` via `ThreadingHTTPServer` on `127.0.0.1:0`):** 1 multi-step concurrent end-to-end test (`WRK05BLoopbackHTTPTests.test_end_to_end_gateway_core_mode_isolation_and_reset`).
  - **Result:** Original 37-test local report belongs to the parent candidate and does not cover this correction. The new exact-head CI run is pending; no corrected test-pass claim is made here.

### C. Device Evidence (Explicit Separation)
- **Not executed on physical device or live Termux services.**
- Live Termux Core (`127.0.0.1:8766`, `aadhini_engine_v3.py`), Bridge (`127.0.0.1:8765`), production SQLite files, and Android APK / WebView clients (`aadhini-android`, `Newavatar`, `NiRa-Android`) remain unmodified and untested on-device from this environment.

---

## 5. Unresolved Gaps & Downstream Dependencies

1. **Live Termux Core Deployment & Migration:** `backend/core_mode_isolation.py` reconciles the Core mode authority in-repo; integrating it into the live Termux Core entrypoint and running `migrate_legacy_core_tables` is currently fail-closed for any legacy Intimacy rows; a staged, crash-recoverable migration with parity and rollback evidence remains required before any data migration.
2. **Android & WebView Client Wiring:** `MainActivity.kt` L26 still instantiates local `AadhiniCore()` rather than calling Gateway endpoints (`/v1/session/reset` on app launch, client-generated persistent `conversation_id`, and `PUT /v1/conversations/{id}/mode` for explicit user-initiated switches / `activation_source="user_interactive"` for Intimacy).
3. **Device Keystore Binding:** `_VaultCipher` uses AES-256-GCM with an externally supplied 32-byte key. Persistent stores fail closed when no key is supplied. In-memory tests may use an ephemeral test-only key. Binding the key to Android Keystore and proving lifecycle/recovery (per WRK-06) remains a device-security dependency.
4. **Separate WRK Scopes:** WRK-05D (Bridge governance), WRK-05E (full HTTP client retry/deadline harness), and WRK-06 (`X-Aadhini-Auth` IPC authentication and TLS/localhost hardening) remain outside WRK-05B and require integration before production release.
