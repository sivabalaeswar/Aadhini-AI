# WRK-05B — Conversation Mode Isolation (Final Design & Audit Baseline)

- **Project:** Aadhini OS (`sivabalaeswar/Aadhini-AI`)
- **Workstream:** [WRK-05B](https://github.com/sivabalaeswar/Aadhini-AI/issues/6) (Parent: [WRK-05](https://github.com/sivabalaeswar/Aadhini-AI/issues/3))
- **Assigned Agent:** Antigravity — Isolated Mode Workstream (Read-Only Design/Audit)
- **Architecture & Integration Owner:** ChatGPT / Aadhini Organizer
- **Engineering Baseline:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`
- **WRK-05A Reference Draft:** `docs/contracts/WRK-05A_GATEWAY_CORE_API_CONTRACT.md` on `wrk-05a-contract-reconciliation` @ `a6016ab643f6a463138c6613fe3c93045f4bf995`
- **Status:** Final Design Specification Complete — **Source changes remain gated on WRK-05A contract approval and WRK-05.1 Core v3 source-hash capture.**

> **Scope notice:** Documentation and design specification only. No runtime code, UI, databases, ports, or Termux services were modified or started.

---

## 1. Locked Requirements & Canonical Mode Vocabulary

### 1.1 Binding WRK-03 / WRK-05 Decisions
- **WRK-03 D-01 & WRK-05B Locked Behavior:**
  1. Six canonical conversation modes: **Normal** (`normal`), **Work** (`work`), **Task** (`task`), **Emotional** (`emotional`), **Guardian** (`guardian`), and **Intimacy** (`intimacy`).
  2. One **global default mode** (`normal` by default) plus independent **per-conversation mode overrides**.
  3. Any conversation without an override (`mode_override = NULL`) **dynamically inherits** the current global default.
  4. Changing one conversation's override (`Conversation A = Work`) **must never affect** another conversation (`Conversation B` continues inheriting `Normal` or its own override) or mutate the global default.
  5. Changing the global default affects **unset conversations only**; overridden conversations preserve their overrides.
  6. **App close / reopen reset:** Fully closing and reopening the application resets the active session mode to **Normal** (General Chat) and **must not auto-resume Intimacy**.
- **Intimacy Mode Locked Product Owner Requirements:**
  1. Separate mode identity (`intimacy`).
  2. Persistent chat history (retained across restarts; excluded from ordinary low-storage cleanup by default per WRK-05C / Issue #7).
  3. Encrypted and isolated memory boundary (`intimacy_vault` / encrypted storage coordinated with WRK-05C and WRK-06 / D-04).
  4. Persistent Intimacy history contributes to NiRa's character identity without exposing raw Intimacy content or facts to standard modes.
  5. Full app close and reopen resets active mode to Normal.
  6. Intimacy **must never automatically activate** (forbidden as global default, forbidden from non-interactive triggers, and never triggered by text classification or heuristics).

### 1.2 Mode Vocabulary Discrepancy Requiring WRK-05A Sign-Off
- **Observed in `gateway_contract.py` (`L5`):** `SUPPORTED_MODES = {"companion","task","work","emotional","guardian","bike","tv_kids","tv_entertainment","tv_work","avita_work"}`.
- **Observed in `prototype/aadhini-core-engine-v1` (`backend/aadhini_engine.py`, `L32–L43`):** `MODE_PROMPTS` defines the same 10 tokens.
- **Discrepancy:** Both omit **`normal`** and **`intimacy`**, even though `Normal` is required by WRK-05B and appears in `tests/test_gateway_contract.py` (`L41`), `archive/DECISION_REGISTER.md` (`L28`, `L74`), and `sivabalaeswar/Newavatar` (`NiraAvatar/app/src/main/assets/index.html`, `L99–L104`, `L142–L146`), while `intimacy` / `intimacy_vault` appears in `archive/DECISION_REGISTER.md` (`L28–L29`) and `archive/PHASE2_P1.2_MEMORY_PROVIDER_AUDIT_2026-12-24.md` (`L32`).
- **Design Reconciliation Proposal (for WRK-05A approval):**
  - Canonical conversation mode set (`CONVERSATION_MODES`): `{"normal", "work", "task", "emotional", "guardian", "intimacy"}`.
  - Standard global-eligible subset (`STANDARD_MODES`): `{"normal", "work", "task", "emotional", "guardian"}`.
  - Separate device/surface context (`bike`, `tv_kids`, `tv_entertainment`, `tv_work`, `avita_work`) into `client` / `environment` metadata rather than mixing surface identifiers with conversation modes, and lock the exact disposition of legacy `"companion"` in WRK-05A Question 3 (either explicit documented migration alias to `"normal"` or explicit rejection).

---

## 2. Source Audit & Global-State Leakage Evidence

### 2.1 Directly Inspected Repository & Companion Evidence

| Component & Reference | Observed Implementation | Global-State Leakage / Gap Identified |
|---|---|---|
| **Gateway Server**<br>`gateway_server.py` (`L21`, `L85–L88`, `L101–L113`) | `Gateway.dispatch` acquires process-local `_mode_lock` (`L21`), sends `POST /mode/switch` (`{"mode": ...}`) when `mode` is present (`L104–L111`), then sends `POST /chat` with **only** `{"message": request["message"]}` (`L112–L113`). | 1. **Omitted-mode bleed:** Conv A sets `"work"` globally; Conv B omits `mode` expecting global default -> Gateway skips `/mode/switch` and Conv B silently runs in `"work"`.<br>2. **Dropped context:** `conversation_id`, `request_id`, `client`, `locale` are validated and echoed by Gateway but never forwarded to Core.<br>3. **Unlocked legacy route:** `POST /chat` (`L85–L88`) does not acquire `_mode_lock`.<br>4. **Process-local lock:** `_mode_lock` cannot isolate direct Core clients or another Gateway instance. |
| **Gateway Contract**<br>`gateway_contract.py` (`L5`, `L31–L39`, `L51`) | `validate_request` preserves `conversation_id` and `mode` locally; `serialize_core_response` copies Core-reported `mode` if `str`. | `SUPPORTED_MODES` omits `normal` and `intimacy` and accepts 10 legacy tokens; no `mode_source` / inheritance visibility; no `activation_source` or cold-start reset guard. |
| **Gateway Tests**<br>`tests/test_gateway_server.py` (`L26–L41`) | `test_v1_chat_calls_core_and_serializes` (`L34`) asserts Core receives only `{"message":"hello"}`; `test_mode_switch_then_chat` (`L36–L41`) asserts `/mode/switch` precedes `/chat`. | Mocked tests assert the leaking global-switch pattern and do not test concurrent conversations or omitted-mode inheritance. |
| **Python Core Prototype**<br>`prototype/aadhini-core-engine-v1`: `backend/aadhini_engine.py` (`L92–L149`, `L318–L361`) | `session_state` (`id INTEGER PRIMARY KEY CHECK(id=1)`) holds one global `mode`. `conversation_messages` (`L96–L99`) and `memory_items` (`L100–L103`) have **no `conversation_id`**, and `memory_items` has no `mode_scope` / vault isolation. | `recent_history()` (`L120–L125`) and `relevant_memories()` (`L128–L141`) read globally across all conversations and modes. Both mode state and raw message/memory history leak across conversations. |
| **Kotlin Core / Platform**<br>`aadhini-core/.../BasicContextEngine.kt` (`L8–L37`), `ConversationEngine.kt` (`L5–L7`), `AadhiniCoreClient.kt` (`L21–L33`) | `BasicContextEngine` holds a single mutable `currentContext: Context?`; `AadhiniCoreClient` sends `{message}` to `/chat` and mutates global state via `/mode/switch`. | No `conversationId` or per-conversation mode-override model exists in Kotlin Core/Platform adapters. |
| **Companion UI Reference**<br>`sivabalaeswar/Newavatar`: `index.html` (`L98–L104`, `L155`, `L356–L365`, `L420–L432`) | Holds ephemeral `let currentMode = 'normal'` in JS RAM (resets on reload) and sends `{message, mode}` to `/chat`. | Cold reopen resets UI to `'normal'`, but Gateway `/chat` forwards raw body to Core where prototype `backend/aadhini_engine.py` ignores `mode` in `/chat`. |

### 2.2 Historical / Unverified Runtime State (Distinct from Repo Proof)
- Live Termux **`~/aadhini_core/app/aadhini_engine_v3.py`** is confirmed present on device by `WRK-04_G2_DEVICE_AUDIT_RESULT_2026-12-28.md` (`coordination/wrk-05-contract-remediation`), **but its source bytes and SHA-256 hash are not in GitHub** (`WRK-05.1` blocker).
- Historical audits (`archive/PHASE1_RUNTIME_INTEGRATION_AUDIT_2026-12-24.md`, `L63–L71`; `archive/PHASE2_P1.2_MEMORY_PROVIDER_AUDIT_2026-12-24.md`, `L22–L44`) record `aadhini_engine_v3.py` uses session-level mode in `aadhini.db`, while `nira_core/app/nira_engine.py` (`nira.db`) used `mode_scope` and redirected `intimacy` memories to `bucket='intimacy_vault'`. Current Termux Core v3 route behavior remains unverified pending `WRK-05.1`.

---

## 3. Core-Owned Three-Layer Mode State Architecture

All authoritative mode state resides in **Aadhini Core** (`UI -> Gateway -> Core -> Storage`). Gateway owns zero mode persistence and never guesses effective mode.

| Layer | Persistence & Owner | Allowed Values | Lifecycle & Isolation Rules |
|---|---|---|---|
| **1. Global Default (`mode_settings`)** | Core SQLite (`id = 1`, persistent) | `STANDARD_MODES` (`normal`, `work`, `task`, `emotional`, `guardian`); default `'normal'` | **`'intimacy'` strictly forbidden.** Updated only by explicit global-default operation; never mutated by per-conversation chat turns or overrides. |
| **2. Per-Conversation State (`conversations`)** | Core SQLite (`conversation_id` PK, persistent) | `mode_override` (`NULL` or one of the 6 modes); `vault_scope` (`'standard'` \| `'intimacy'`) | `mode_override = NULL` dynamically inherits `mode_settings.global_default_mode`. `vault_scope` locks immutably on first message so Standard and Intimacy threads cannot cross-convert. |
| **3. Active Interactive Session (`volatile_session_state`)** | Core RAM (non-persistent) + Client launch state | `session_id`, `intimacy_unlocked` (`bool`), active launch `conversation_id` | **Never persisted as `'intimacy'` across restart.** Cleared on Core restart AND on Android app close/reopen (`session reset`), ensuring reopened apps always start in `Normal` / General Chat. |

---

## 4. Effective-Mode Resolution & Lifecycle Specification

### 4.1 Deterministic Resolution Algorithm (Per Core Turn)
Given `(conversation_id, requested_mode, activation_source, session_id)`:

1. **Validate `requested_mode` (when supplied):**
   - Must belong to `CONVERSATION_MODES`; otherwise fail `422 unsupported_mode` (never silently remap unknown modes).
2. **Enforce Intimacy Non-Auto-Activation Gate:**
   - Reject (`403` / `422 intimacy_explicit_activation_required`) if:
     - `requested_mode == "intimacy"` arrives from any non-interactive `activation_source` (`"scheduler"`, `"background"`, `"boot"`, `"notification"`, `"classifier_auto"`), OR
     - `mode_settings.global_default_mode` update targets `"intimacy"`, OR
     - an intent/LLM classifier attempts to elevate a turn into `"intimacy"`.
3. **Load or Initialize `conversations` Row (`WHERE conversation_id = ?`):**
   - If absent: initialize `vault_scope = "intimacy"` if `requested_mode == "intimacy"` (after Gate 2 passes), else `"standard"`; initialize `mode_override = requested_mode` (or `NULL` if omitted).
   - If present, enforce **Scope-Lock Invariant**:
     - `row.vault_scope == "intimacy"` + `requested_mode in STANDARD_MODES` -> reject `409 mode_scope_conflict`.
     - `row.vault_scope == "standard"` (with existing messages) + `requested_mode == "intimacy"` -> reject `409 mode_scope_conflict`.
4. **Resolve `effective_mode` & `mode_source`:**
   - **Case A (`requested_mode` supplied):**
     - If `requested_mode in STANDARD_MODES`: update `conversations.mode_override = requested_mode` **only for `conversation_id`** -> `effective_mode = requested_mode`, `mode_source = "request_override"` (note: WRK-05A may distinguish sticky conversation override vs transient turn hint if desired; default locked behavior updates only this conversation without touching any other).
     - If `requested_mode == "intimacy"` (Gate 2 & Gate 3 passed): record/verify volatile `intimacy_unlocked = True` for `(session_id, conversation_id)` -> `effective_mode = "intimacy"`, `mode_source = "explicit_intimacy_session"`.
   - **Case B (`requested_mode` omitted / `None`):**
     - If `row.vault_scope == "intimacy"`: require valid active `intimacy_unlocked` for `(session_id, conversation_id)`. If missing (app restarted/closed or Core restarted), **do not auto-resume Intimacy** -> return `409 intimacy_session_reset_required`.
     - Else if `row.mode_override is not None`: `effective_mode = row.mode_override`, `mode_source = "conversation_override"`.
     - Else (`row.mode_override is None`): `effective_mode = mode_settings.global_default_mode` (always in `STANDARD_MODES`, default `"normal"`), `mode_source = "global_default"`.
5. **Scope History & Memory Queries Strictly to `(conversation_id, effective_mode, vault_scope)`:**
   - `recent_history` queries `WHERE conversation_id = ? AND vault_scope = ?`.
   - Memory retrieval queries `vault_scope = 'standard'` for `STANDARD_MODES` and `vault_scope = 'intimacy'` **only** when `effective_mode == "intimacy"`.

### 4.2 Cold Close / Reopen Behaviour (Android + Termux)
- Because Termux Core can remain running across Android app force-close/reopen (or restart independently):
  1. **Client cold start:** Android/UI must **never** persist `"intimacy"` as startup mode across full app close; on launch it initializes UI mode to `normal`, opens/creates a standard General Chat `conversation_id`, and signals session reset (`session/reset` or fresh `session_id`).
  2. **Core restart / session reset:** Clears volatile `intimacy_unlocked` grants immediately; any omitted-mode request on standard/new conversations resolves to `global_default_mode` (`normal`), and stale Intimacy threads cannot auto-resume silently.

---

## 5. Intimacy Isolation & Identity Boundary (D-02 / D-04 / Issue #6 Alignment)

- **Separate Mode Identity:** Distinct prompt guidance (`MODE_PROMPTS["intimacy"]`) preserving NiRa's consistent single companion identity without fabricating an alternate OS.
- **Persistent Encrypted Chat History:** Messages in `vault_scope = 'intimacy'` persist permanently in encrypted storage (coordinated with WRK-06 key custody) and are **excluded from ordinary low-storage cleanup** by default (Issue #7 / WRK-05C).
- **Encrypted & Isolated Memory Boundary:** `intimacy_vault` records never appear in standard mode prompt assembly, standard memory search, or default `/memory/list` payloads when `effective_mode != "intimacy"`.
- **Character Identity Contribution Without Leakage:**
  - Inside explicit `intimacy` sessions, decrypted Intimacy history and `intimacy_vault` memories directly provide continuity.
  - For cross-mode character continuity, only **redacted, non-verbatim, non-sensitive persona traits** (scrubbed of quotes, names, dates, facts, and secrets under WRK-05C/D-04 policy) may inform NiRa's general character profile; raw Intimacy transcripts and vault items never cross into Standard modes.

---

## 6. Gateway Metadata Requirements (For WRK-05A Approval)

1. **Eliminate Global `/mode/switch` + Message-Only `/chat` in `POST /v1/chat`:**
   - Remove `_mode_lock` + `POST /mode/switch` + `{"message": ...}` in `gateway_server.py` (`L21`, `L103–L113`) once WRK-05A approves request-scoped forwarding.
2. **Versioned Request Context (`Gateway -> Core`):**
   - Forward: `request_id`, `conversation_id`, `message`, optional `mode` (omitted when unset so Core resolves inheritance vs override), `activation_source` (default `"user_interactive"`), `session_id`, `client`, `locale`.
3. **Versioned Response Metadata (`Core -> Gateway -> Client`):**
   - Echo `request_id`, `conversation_id`.
   - Include Core-reported `mode` (or `effective_mode` pending WRK-05A Q3 resolution) and `mode_source` (`"global_default"` | `"conversation_override"` | `"request_override"` | `"explicit_intimacy_session"`).
   - Keep `memory` metadata non-sensitive (`used`/`saved`/`source_id` only; fix existing `isinstance(..., bool)` vs `int` defect in `gateway_contract.py` `L56`).
4. **Proposed Management & Reset Surfaces (`[Pending WRK-05A Freeze — Do Not Treat as Existing Routes]`):**
   - Global default read/update (rejecting `"intimacy"`).
   - Per-conversation override read/update/clear (`mode: null` clears override back to dynamic inheritance).
   - Cold-start session reset (clears volatile Intimacy grant on app reopen without deleting persistent Intimacy history).
   - Legacy `POST /chat` compatibility: binds to an isolated legacy slot (`__legacy_default__`) inheriting `global_default_mode` and rejecting `"intimacy"` without an explicit interactive session grant; legacy `/mode/switch` (if retained temporarily for `AadhiniCoreClient.kt`) must target only `__legacy_default__` and never mutate named conversations or `global_default_mode`.
   - `GET /health`: may expose `default_mode`, **never** active `intimacy` state or private `conversation_id`s.

---

## 7. Affected Files & Ownership Boundaries (Post-WRK-05A Only)

| Layer / File | Planned WRK-05B Change (After WRK-05A Freeze) | Single-Writer Coordination |
|---|---|---|
| `gateway_contract.py` | Align `SUPPORTED_MODES` to the 6 locked modes (plus WRK-05A alias decision), validate `activation_source` / `session_id`, serialize Core-reported `mode` + `mode_source`. | Coordinate with **WRK-05A / WRK-05E**. |
| `gateway_server.py` | Replace `_mode_lock` + `/mode/switch` sequence (`L21`, `L103–L113`) with single context-carrying Core request; route approved mode/session endpoints. | Coordinate with **WRK-05A / WRK-05D / WRK-05E**. |
| `tests/test_gateway_contract.py`, `tests/test_gateway_server.py` | Add unit + concurrent loopback isolation, dynamic inheritance, Intimacy guard, and cold-start reset tests. | Coordinate with **WRK-05F**. |
| Termux `~/aadhini_core/app/aadhini_engine_v3.py` (ref: `backend/aadhini_engine.py`) | Add `mode_settings` & `conversations` schema, scope `conversation_messages` + `memory_items` by `conversation_id` & `vault_scope`, add 6 `MODE_PROMPTS`, implement resolver & session reset. | Memory schema/retention with **WRK-05C**; Intimacy encryption/auth with **WRK-06**. |
| Kotlin `ContextType.kt`, `BasicContextEngine.kt`, `ConversationEngine.kt`, `AadhiniCoreClient.kt` | Later phase: carry `conversationId` + mode context, call `/v1/chat` and cold-start session reset without changing UI. | **Deferred** until Core/Gateway contracts freeze; **no UI redesign**. |
| **Untouched / Frozen** | Android UI layouts/avatars, `engineering/ui-foundation`, `Newavatar`, `NiRa-Android`, Bridge v02 task/approval DBs, existing 7 DB backups. | Frozen per WRK-05 rules. |

---

## 8. Additive Migration & Backward-Compatibility Strategy

1. **Pre-Migration Prerequisites:**
   - Capture SHA-256-verified snapshot of Termux `~/aadhini_core/app/aadhini_engine_v3.py` (`WRK-05.1`).
   - Verify a fresh timestamped backup of `~/aadhini_core/data/aadhini.db` and `~/nira_core/data/nira.db` (`PRAGMA integrity_check = ok`, row counts recorded) before DDL execution.
2. **Additive SQLite Migration (`aadhini.db` Only; No DB Merge):**
   - Preserve all existing rows in `session_state`, `conversation_messages`, and `memory_items`.
   - Create `mode_settings(id INTEGER PRIMARY KEY CHECK(id=1), global_default_mode TEXT NOT NULL DEFAULT 'normal', updated_at TEXT NOT NULL)`.
     - Seed from `session_state.mode` (mapping `'companion' -> 'normal'`, **clamping `'intimacy'` to `'normal'`** so Intimacy never seeds global default).
   - Create `conversations(conversation_id TEXT PRIMARY KEY, mode_override TEXT NULL, vault_scope TEXT NOT NULL DEFAULT 'standard', created_at TEXT NOT NULL, updated_at TEXT NOT NULL)`.
   - Alter `conversation_messages`: `ADD COLUMN conversation_id TEXT NOT NULL DEFAULT '__legacy_default__'`, `ADD COLUMN vault_scope TEXT NOT NULL DEFAULT 'standard'`, plus encrypted payload support coordinated with WRK-05C/WRK-06; index `(conversation_id, vault_scope, id)`.
   - Keep `nira.db` (`intimacy_vault`) untouched and separate pending WRK-05C's approved read-only facade/import plan.
3. **Rollback Safety:**
   - Because all schema changes are additive with backward-compatible defaults (`'__legacy_default__'`, `'standard'`), rolling back Gateway/Core code preserves all existing data and queries without loss.

---

## 9. WRK-05B Verification Scenarios & Unresolved Blockers

### Mode Isolation Test Scenarios (Mapped into WRK-05F)
- **`T-01` (Mode Set):** Validate all 6 canonical modes; reject invalid modes (`422`), no silent remap.
- **`T-02` (Per-Conv Override):** Global default `Normal`, `Conv A = Work`, `Conv B = unset` -> `Conv A` resolves `Work`, `Conv B` resolves `Normal`.
- **`T-03` (Isolation):** Update `Conv A` `Work -> Task` -> `Conv B` stays `Normal`, global default stays `Normal`.
- **`T-04` (Dynamic Inheritance):** Update global default `Normal -> Guardian` -> `Conv B` dynamically resolves `Guardian`; `Conv A` keeps `Work`.
- **`T-05` (Clear Override):** Clear `Conv A` override (`null`) -> `Conv A` dynamically inherits `Guardian`.
- **`T-06` (Global Intimacy Block):** Attempt setting global default to `Intimacy` -> rejected (`422`).
- **`T-07` (No Auto-Activate):** Non-interactive `activation_source` (`scheduler`, `background`, `boot`, `classifier_auto`) requesting `Intimacy` -> rejected (`403`/`422`).
- **`T-08` (Scope Lock):** Standard conversation with history cannot switch to `Intimacy`; `Intimacy` thread cannot switch to Standard (`409`).
- **`T-09` (Concurrency):** Interleaved/parallel threads (`Conv A = Work`, `Conv B = unset`, legacy `POST /chat`) show zero mode or message leakage and zero `/mode/switch` calls.
- **`T-10` (Intimacy Boundary):** Intimacy messages/memories never appear in `Normal`/`Work`/`Task`/`Emotional`/`Guardian` prompts or `/memory/list`; stored ciphertext only.
- **`T-11` (Cold-Start Reset):** Enter Intimacy, invoke `session/reset` (app close/reopen) and/or Core restart -> reopened session starts in `Normal`, omitted-mode request cannot auto-resume Intimacy, persistent Intimacy history remains intact on explicit re-entry.
- **`T-12` (Migration Dry-Run):** Additive DDL on backup copy preserves row counts, `PRAGMA integrity_check = ok`, and clamps legacy `'intimacy'` global seed to `'normal'`.
- **`T-13` (Device Lifecycle):** On Motorola (post-G2/WRK-06), close/reopen app after Intimacy -> launches in `Normal` / General Chat.

### Unresolved Blockers
1. **WRK-05A Contract Approval:** Mode vocabulary reconciliation (`normal`/`intimacy` vs `companion`/device modes), field naming (`mode` vs `effective_mode`), and approved mode/session-reset wire routes.
2. **WRK-05.1 Core v3 Source Snapshot:** Sanitized `aadhini_engine_v3.py` capture + SHA-256 hash from Termux.
3. **WRK-05C & WRK-06 Dependencies:** Memory retention/identity promotion policy (WRK-05C, currently unpublished in GitHub) and Intimacy encryption/auth/cold-start token handling (WRK-06).
