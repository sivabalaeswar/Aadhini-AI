# AADHINI OS — PHASE 1 RUNTIME & INTEGRATION AUDIT

**Audit date:** 2026-12-24  
**Scope:** Read-only source inspection of the existing Termux Aadhini AI Bridge v02, NiRa Core, Aadhini Core v3, Mobile Agent, SQLite databases and historical migration scripts.  
**Audit approach:** Source inspection and previously reported device inventory; no source edits, service starts, migrations or database mutations were performed during this audit phase.

## 1. Architecture authority

Preserve the established project model:

- **Aadhini OS** is the Master OS / Master System / Living Digital Intelligence.
- **Aadhini Core** is its core intelligence and decision engine.
- **NiRa** is Aadhini's virtual chat companion, identity and live conversational presence; it is not the Master OS and not a separate OS.
- **NiRa 3D Avatar** is the visual/conversational presence.
- **BIK-E** is the connected Smart Bike subsystem.

This audit does not change that architecture and does not authorize a restart or redesign.

## 2. Current Termux device inventory

Device inspected: Motorola Edge 60 Pro, Android 17, ARM64, Termux Google Play build.

Previously captured read-only inventory:

- No Python/server processes and no listeners on ports 8765, 8766 or 8768 at the time of inspection. The owner reports starting services only when needed and then closing Termux.
- Multiple historical project folders coexist: `AaNira`, `Aadhini`, `AadhiniProject`, `Newavatar`, `NiRa-Android`, `aadhini_core`, `nira_core`, `nira_mobile_agent`, and the Bridge v02 folder.
- `~/.nira_secrets` exists. Its contents were deliberately not inspected or recorded.
- `/sdcard/NiRa` contains avatar, memory, family, tasks and vault folders, a ChatGPT digest, preference/task text files and avatar HTML assets.

### SQLite inventory

All seven databases passed `PRAGMA integrity_check = ok` in the reported audit. A separate backup was made and subsequently SHA256-manifest and integrity verified: **7/7 databases, 0 errors**.

Backup location:
`~/NiRa_Backups/Aadhini_Phase1_20261224_225854`

| Database | Reported tables / row counts |
|---|---|
| `nira_core/data/nira.db` | `memory_items`: 43; `session_state`: 1 |
| `aadhini_core/data/aadhini.db` | `conversation_messages`: 12; `memory_items`: 4; `session_state`: 1 |
| `nira_mobile_agent/data/agent.db` | `actions`: 3 |
| Bridge `memory/nira_memory.db` | `memories`: 0 |
| Bridge `security/nira_approvals.db` | `approvals`: 2 |
| Bridge `tasks/nira_tasks.db` | `tasks`: 0 |
| Bridge `tasks/nira_scheduler.db` | `scheduled_tasks`: 1 |

The schemas are not uniform. NiRa Core memory uses bucket/mode_scope/content/pinned fields; Aadhini Core memory uses category/content/pinned; Bridge memory has category/content timestamps. Do not merge or migrate these databases until source-of-truth, retention, replication, conflict and deletion rules are designed.

## 3. Runtime and port map

| Component | Source/runtime configuration | Role and current evidence |
|---|---|---|
| NiRa Core | `127.0.0.1:8765` | HTTP chat backend; uses `nira_core/data/nira.db`. |
| Aadhini Core v3 | `127.0.0.1:8766` by default | Standalone chat + SQLite memory API; not proven integrated into the current Android chat path. |
| NiRa Mobile Agent | `127.0.0.1:8767` | Narrow mobile action server; calls NiRa Core at 8765. |
| Bridge v02 | `127.0.0.1:$PORT`, default 8765 | Chat/discuss/approve/schedule server; conflicts with NiRa Core if both bind to 8765 on the same device. |
| Historical test endpoint | 8768 | Mentioned in prior history; not established as a current active service. |

Do not blindly change ports. A future integration must assign one authoritative owner per listener and explicitly configure clients.

## 4. Aadhini Core v3 source findings

Inspected source: `aadhini_core/app/aadhini_engine_v3.py` and related version files.

- Exposes health, memory list/add/forget/pin, mode switch and chat routes.
- Uses SQLite through an environment-configurable DB path, defaulting to Aadhini's `aadhini.db`.
- Modes include companion, task, work, emotional, guardian, bike and TV/work contexts.
- Conversation history is limited to the latest 12 messages; memory matching scans a bounded recent DB window and returns a small selected set, with pinned memories included.
- Gemini primary and fallback model configuration is present in the inspected source.
- The forget and pin endpoints mutate SQLite; no authentication/approval gate was evident in the inspected route code. Keep this service loopback-only until a security boundary is implemented and tested.
- The inspected Android app path does not establish that the current app calls this v3 runtime.

**Assessment:** Aadhini Core v3 is a candidate Master Intelligence Runtime, but current integration with NiRa Core, Mobile Agent and Bridge is not verified.

## 5. NiRa Core and Mobile Agent

### NiRa Core

- `nira_core/app/nira_engine.py` binds to 127.0.0.1:8765 and uses its own SQLite database.
- It is the Mobile Agent's configured brain endpoint.
- It is a separate service from Aadhini Core v3 and must not be mistaken for the Master OS.

### Mobile Agent

Inspected `nira_mobile_agent/agent.py`.

- Listens on port 8767 and calls Core at 8765.
- Provides health, pending actions and history routes.
- Supports a narrow browser action flow, primarily YouTube search / browser URL opening.
- Validates allowed action type and URL, records a pending action, requires approval, and only then calls `termux-open-url`.
- Execution result is recorded as a launch request/failure; this is not a general Android automation executor.

**Assessment:** One real, narrow mobile execution path exists in source. Full-device automation is not implemented by this agent.

## 6. Bridge v02 orchestration and permissions

Inspected `server.py`, `integration_engine.py`, `agents/agent_dispatcher.py`, `agents/api_orchestrator.py`, `agents/brain_router.py`, `agents/orchestrator.py`, `agents/file_agent.py`, `agents/research_agent.py`, `agents/coding_agent.py`, `security/permission_engine.py`, `tools/tool_registry.py`, `tasks/task_engine.py` and `tasks/scheduler.py`.

### Router and planner

- Brain router selects agents/modes and records model/approval metadata.
- Orchestrator creates a structured plan with task, mode, agent, model fields, approval requirement, steps, status and reason.
- These components plan and route; a plan is not an executed action.
- Research and coding agents return planning steps and mark execution as planning-only.
- File agent maps read/create/modify/delete requests to tool names and checks permission, but returns planning-only; no file executor was found in the inspected tools directory.

### Permission engine

Rules in source:

| Action | Allowed automatically | Approval required |
|---|---:|---:|
| read | Yes | No |
| create | Yes | No |
| modify | No | Yes |
| execute | No | Yes |
| external | No | Yes |
| delete | No | Yes |
| unknown | No | Yes / denied pending approval |

The permission engine is a decision catalogue. It does not execute the operation.

### Tool registry

Thirteen tool definitions are registered: memory search/save/update/delete; task create/search/update/delete; file read/create/modify; research search; system command.

The registry exposes tool metadata and permission checks. No corresponding general executor modules were found in the inspected `tools/` directory. Therefore, 13 registered definitions must not be described as 13 working tools.

### Task engine

- SQLite task CRUD exists: create, get, list, search, update and delete.
- Update and delete functions require an `approved=True` argument.
- The inspected Bridge `process_chat` path does not show direct dispatch to these task CRUD functions.
- Task DB was empty at the reported inventory time.

## 7. Bridge server and approval flow

### Server

- `server.py` loads environment values from `.env` without printing secret values.
- Exposes `/health`, `/scheduled`, `/discuss`, `/chat`, `/approve` and `/schedule`.
- The active `/chat` path calls `process_chat(body, ask_gemini, discussion)`.
- Gemini is identified as primary in the health response; OpenAI is reported disabled. An OpenAI request function exists in source, but the inspected chat path supplies Gemini.
- The server binds to loopback (127.0.0.1).
- No separate authentication check was evident in the inspected `/approve` route. CORS is not authentication.

### Approval workflow

- Persistent approval records use UUID identifiers and SQLite.
- Approval checks bind the approval to the exact task and mode.
- Pending decisions transition to approved or rejected.
- The inspected integration path requests approval and returns without proceeding when approval is missing.
- Approval gating is a useful foundation, but it does not itself perform the requested action.

## 8. Scheduler lifecycle and execution gap

The inspected scheduler source:

1. Stores timezone-aware scheduled tasks in SQLite.
2. Polls every 15 seconds in a background thread.
3. Moves due tasks from `scheduled` to `awaiting_approval`.
4. Creates an approval request.
5. When approved, changes the scheduled task state to `approved_ready`; rejection changes it to `rejected`.

No executor was found in the inspected scheduler source after `approved_ready`. Therefore, the scheduler can detect due tasks and record approval, but this source does not prove that an approved scheduled task is actually executed.

## 9. Historical batch scripts — source audit only

Two scripts were fully inspected. They are **mutating migration/install scripts**, not read-only diagnostics. Do not rerun them as part of this audit.

### `nira_gemini_migration.py` (309 lines)

Source intends to:

- Back up `server.py`, `agents/api_orchestrator.py` and `integration_engine.py`.
- Overwrite the API orchestrator and integration engine with a Gemini-only response path.
- Replace the server discussion function and route chat to Gemini.
- Compile changed modules.
- Run mock routing/approval tests.
- Make one live Gemini API request.

The generated `execute_plan` returns a model response with `execution: response_only`; it does not implement general file/system/research execution. The presence of test code in the script is not evidence that the script was run successfully. Its live-test section would make an external Gemini API request if executed.

### `nira_persistence_batch.py` (397 lines)

Source intends to:

- Back up `server.py` and `security/approval_workflow.py`.
- Overwrite the approval module with persistent SQLite approval logic.
- Overwrite the scheduler module with a persistent scheduled-task queue and 15-second worker.
- Patch server routes for scheduling, listing and approval resolution.
- Compile modules and run approval/scheduler mock tests.

Its tests create approval and scheduled-task records in the databases. The script does not clean up those test rows in the shown source. The test verifies the `approved_ready` state, not downstream task execution. The presence of test code is not proof the script was executed successfully.

**Important evidence distinction:** The current inspected `server.py` and reported scheduler/approval sources contain the same features these scripts are designed to install. This is consistent with the intended migration state, but without execution logs or file hashes from the time of migration, it does not prove exactly when or how those changes were installed.

## 10. Consolidated capability assessment

| Capability | Assessment |
|---|---|
| Separate Aadhini Core v3 chat + SQLite memory | Source exists; runtime integration unverified |
| NiRa Core chat + SQLite memory | Source exists; device service was not running during audit |
| Mobile Agent browser launch | Implemented in source; narrow scope |
| Router / orchestration plans | Implemented in source |
| Permission catalogue | Implemented in source |
| Persistent approvals | Implemented in source; test execution not independently established |
| Task CRUD | Implemented in source; chat integration not established |
| Scheduled due detection | Implemented in source |
| Scheduled execution after approval | Not found |
| General file execution | Not found |
| General system command execution | Not found |
| Research/coding API execution | Not found; planning-only agents |
| Bridge memory engine integration | Memory engine exists but reported table had zero rows and was not used by `process_chat` |
| Universal Memory v2 cloud replication | Approved design; not implemented/verified |
| Bidirectional ChatGPT sync | Approved design; not implemented/verified |
| Full Android automation | Not implemented; narrow browser agent only |

## 11. Universal Memory v2 constraints

Owner-approved design (2026-12-24):

- Cloud storage.
- ChatGPT sync in both directions.
- Continue the existing Aadhini Core + Termux + SQLite architecture.
- Inspect existing implementation before upgrade; do not restart.

Memory lifecycle decisions:

- Temporary, Permanent and Archive memory types.
- Recent, Important and Patterns as user-facing views.
- Controls: Remember this, Forget this, Pin and review.
- New information starts Temporary and is promoted after validation.

Not yet implemented/verified:

- Authoritative source of truth.
- Cloud replication protocol.
- Conflict resolution.
- Deletion propagation.
- Encryption/key management.
- ChatGPT sync mechanism and limitations.
- Backup/restore and disaster recovery.

Do not alter existing schemas or merge databases until these are designed against the verified backup.

## 12. Risks and integration order

1. **Port ownership:** Resolve 8765 conflict between NiRa Core and Bridge before starting both.
2. **Master runtime selection:** Integrate Aadhini Core v3 as the Master Intelligence Runtime only after its actual API contract and Android client path are verified.
3. **Approval security:** Keep all mutation-capable endpoints loopback-only; implement authentication/authorization before any network exposure.
4. **Execution boundary:** Build one explicit executor pipeline: permission decision → approval binding → allowlisted execution → result capture → audit record.
5. **Scheduler:** Add a separately tested executor for `approved_ready` tasks; do not treat approval as execution.
6. **Task integration:** Connect task CRUD through the same permission/approval/execution boundary.
7. **Memory:** Preserve all existing DBs; design source-of-truth and replication before migration.
8. **Android/NiRa:** Connect the avatar/mobile agent to the authoritative Aadhini Core API without making NiRa a separate OS.
9. **BIK-E:** Integrate as a subsystem with stricter hardware/safety permissions, not as an unrestricted system executor.

## 13. Audit limits and next phase

- This was a source and reported device-inventory audit, not a live end-to-end runtime test.
- No services were started during this audit.
- No application source files or database schemas were changed during this audit.
- The seven DBs had already been backed up and verified before this phase.
- The two historical batch scripts were read, not executed.
- The migration scripts' test code was inspected, but no new test run is claimed.

**Phase 1 conclusion:** Existing Aadhini components provide substantial foundations for intelligence, routing, memory, permissions, approvals, task storage, scheduling and limited mobile action. They are not yet one fully integrated runtime. The next phase should consolidate interfaces and execution boundaries while preserving the existing databases, repositories, architecture and owner-approved decisions.
