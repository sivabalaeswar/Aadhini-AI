# WRK-05.2 — Termux source inventory results and contract gap assessment
**Date:** 29 December 2026  
**Device:** Motorola Android / Termux  
**Capture:** 2026-12-29T11:11:28+05:30  
**Parent:** WRK-05 #3  
**Tracking:** WRK-05.2 #15  
**Branch:** `coordination/wrk-05-source-gap-audit`

## 1. Result integrity

The owner ran the standalone read-only inventory helper on the Motorola phone. All six expected source files were present. For every file:
- SHA-256 before and after reading matched.
- SHA-256 matched the 28-Dec WRK-05.1 manifest.
- AST parsing succeeded.
- No project code was executed, no database was opened, no environment file or secret was read/printed, and no service or project setting was changed.

The helper's output is retained in issue #15. It is source-structure evidence, not a runtime behaviour test.

## 2. Verified source identity

| File | Size | Expected hash match | AST |
|---|---:|---|---|
| Core v3 `aadhini_core/app/aadhini_engine_v3.py` | 17,752 B | YES | PASS |
| Bridge `server.py` | 10,235 B | YES | PASS |
| Bridge `integration_engine.py` | 1,391 B | YES | PASS |
| Bridge `tasks/scheduler.py` | 3,420 B | YES | PASS |
| Bridge `security/approval_workflow.py` | 2,044 B | YES | PASS |
| Bridge `tasks/task_engine.py` | 4,620 B | YES | PASS |

No source drift from the WRK-05.1 manifest was detected for these six files.

## 3. Core v3 — observed structural surface

The current Core source defines these route/path checks:
- `GET /health`
- `GET /memory/list`
- `POST /mode/switch`
- `POST /memory/add`
- `POST /memory/forget`
- `POST /memory/pin`
- `POST /chat`

Relevant functions include `current_mode`, `switch_mode`, `recent_history`, `relevant_memories`, `save_message`, `add_memory`, `extract_explicit_memory`, `save_memory_if_new`, `build_system_instruction`, `generate_reply`, and HTTP handler methods `do_GET` / `do_POST`.

Detected SQL identifiers: `conversation_messages`, `memory_items`, `session_state`.

The inventory detected `message` and `mode` as request-field names in its limited allowlist scan. It did not detect `conversation_id`, `request_id`, task/schedule/approval identifiers or vault scope in the scanned request-field surface. This is an AST heuristic, not proof that such values cannot appear through another code path.

**Initial contract assessment:**
- Health, chat, mode switching and basic memory endpoints: **PRESENT at structural level**.
- Conversation-isolated mode and request/session identity: **NOT EVIDENCED / likely GAP** in the inspected structural surface; semantic confirmation is still required.
- Universal Memory v2 cloud sync / ChatGPT bidirectional sync: **NOT EVIDENCED** in this Core file; do not infer the wider project has no other component.
- Separate protected Intimacy vault and per-vault key boundary: **NOT EVIDENCED** in this Core file.
- Authenticated Android client request envelope (device identity, timestamp, nonce, request ID, canonical request signature): **NOT EVIDENCED** by the inventory. The helper is not a complete security code audit.

## 4. Bridge v02 — observed structural surface

Bridge `server.py` contains path checks for:
- `GET /health`
- `GET /scheduled`
- `POST /chat`
- `POST /schedule`
- `POST /approve`
- `POST /discuss`
- A second `/chat` path check appears in the source.

`integration_engine.py` defines `process_chat(body, ask_gemini, discussion)`; the inventory sees calls to approval checking/requesting, dispatch, execution and task routing.

Bridge scheduler functions include `create_schedule`, `list_scheduled`, `run_due_tasks`, `resolve_schedule_approval`, and `start_scheduler`. Its SQL surface includes `scheduled_tasks`.

Bridge approval functions include `request_approval`, `approve_request`, and `check_approval`. Its SQL surface includes `approvals`.

Bridge task engine functions include `create_task`, `get_task`, `list_tasks`, `search_tasks`, `update_task`, and `delete_task`. Its SQL surface includes `tasks`.

**Initial contract assessment:**
- Bridge chat/discussion and task/schedule/approval compatibility paths: **PRESENT at structural level**.
- Bridge has separate task, schedule and approval persistence/execution modules: **PRESENT at structural level**.
- Under WRK-03 D-03, Core must be authoritative for task records, lifecycle, schedules and approval policy. Bridge-owned task/schedule/approval storage and worker execution are therefore an **ARCHITECTURAL CONFLICT / MIGRATION GAP**, not a feature to extend.
- Bridge must become a narrow adapter/transport path and must not independently decide or persist authoritative approvals or execute Core-owned task lifecycle.
- Exact data-flow and approval semantics require targeted source-line review before implementation.

## 5. Cross-system findings

| Target area | Evidence | Preliminary status |
|---|---|---|
| Core chat endpoint | `POST /chat`, `generate_reply`, message/history functions | PRESENT structurally |
| Core mode switching | `/mode/switch`, `switch_mode`, `current_mode`, `session_state` table | PARTIAL; per-conversation isolation not evidenced |
| Core basic memory | list/add/forget/pin paths and `memory_items` table | PRESENT structurally |
| Universal Memory v2 sync | Not visible in the six-file surface | NOT EVIDENCED |
| Intimacy vault separation | No vault-specific route/table/key evidence in inventory | NOT EVIDENCED |
| Gateway client-auth envelope | Not inspected in this source package | OPEN; no new conclusion |
| Core-owned task lifecycle | No task/schedule routes or task engine in Core v3 file inventory | NOT EVIDENCED |
| Bridge task/schedule/approval | Separate task engine, scheduler, approval workflow and tables | PRESENT structurally; conflicts with Core-authoritative D-03 |
| Android integration | Not part of this Termux source inventory | OPEN; no new conclusion |

## 6. What remains before final semantic sign-off

The inventory intentionally does not print source lines. To avoid exposing keys, prompts or user data, the next source review should retrieve only narrow line ranges from these functions:
1. Core `do_GET`, `do_POST`, `current_mode`, `switch_mode`, `recent_history`, `save_message`, `add_memory`, and database initialisation.
2. Bridge `do_POST`, `process_chat`, `create_schedule`, `run_due_tasks`, `resolve_schedule_approval`, `request_approval`, `approve_request`, and `check_approval`.
3. Inspect only code needed to establish request/response shapes, ownership and approval state transitions. Exclude API key loading, provider prompts, conversation text, DB contents and personal data.

The next implementation plan should be based on these narrow semantic checks, then map each verified gap to WRK-05A–E and the WRK-03 decisions. Do not implement from AST symbol names alone.

## 7. Decision / gate

**GO:** Continue read-only, line-scoped semantic contract verification and finalize the remediation plan.

**NO-GO:** Live integration pilot, service start, port reconfiguration, database migration, task/approval cutover, Android APK rollout, or production security sign-off.

Reason: source hashes and AST structure are verified, but semantic behaviour, client-auth, Core-owned task lifecycle, Android Keystore integration, and encrypted storage integration remain unproven.

## 8. Safety statement

The user ran this helper on the Motorola phone (not a tablet). The helper only read the six named source files and printed structural inventory. All source hashes matched the prior manifest before/after. No databases, secrets, .env files, services, ports, APKs or UI were touched.
