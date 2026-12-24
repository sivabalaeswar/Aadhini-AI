# Aadhini OS — Phase 2 P1.2 Memory & Provider Audit
Date: 2026-12-24
Status: Source and database inspection complete; documentation only. No application source or database was changed.

## 1. Scope and method
Read-only inspection of Motorola Edge 60 Pro Termux source trees: nira_core, aadhini_core, nira_mobile_agent and Bridge v02.
The audit inspected matching Python function bodies, call sites, SQLite table schemas/counts and database integrity. It did not inspect .env, API keys, secret files or memory row contents. SQLite databases were opened read-only.

## 2. SQLite evidence
| Database | Tables / rows | Integrity |
|---|---|---|
| nira_core/data/nira.db | memory_items: 43; session_state: 1 | ok |
| aadhini_core/data/aadhini.db | conversation_messages: 12; memory_items: 4; session_state: 1 | ok |
| nira_mobile_agent/data/agent.db | actions: 3 | ok |
| Bridge memory/nira_memory.db | memories: 0 | ok |
| Bridge security/nira_approvals.db | approvals: 2 | ok |
| Bridge tasks/nira_tasks.db | tasks: 0 | ok |
| Bridge tasks/nira_scheduler.db | scheduled_tasks: 1 | ok |

All seven databases passed PRAGMA integrity_check. No row content was printed. Existing records must be preserved; do not merge or migrate these databases in place.

### Schema observations
- NiRa memory: id, bucket, mode_scope, content, pinned, created_at; session_state stores active_mode, device_name and updated_at.
- Aadhini memory: id, category, content, pinned, created_at; conversation_messages stores role, content, mode and created_at.
- Bridge memory: id, category, content, created_at, updated_at.
- Agent actions: id, action, params, status, result, created_at.
- Bridge approvals and scheduler are separate SQLite stores.

## 3. NiRa Core memory/provider implementation
Source: nira_core/app/nira_engine.py.
- init_db() creates memory_items and session_state.
- save_memory_entry() inserts a memory with mode_scope and bucket. Intimacy mode redirects the bucket to intimacy_vault.
- generate_nira_reply() reads local context and up to six recent memories, then calls Gemini; if Gemini returns no answer it uses an offline fallback.
- call_gemini_cloud() loads its API key from the existing key loader and tries several Gemini model endpoints in sequence. The source includes a ChatGPT digest context helper.
- Chat routes save the user's message as a recent memory. This path does not use a shared Aadhini memory service.

## 4. Aadhini Core v3 memory/provider implementation
Source: aadhini_core/app/aadhini_engine_v3.py.
- SQLite persists conversation_messages, memory_items and session_state.
- Categories are limited to Recent, Important and Patterns.
- Explicit-memory extraction triggers on remember/save phrases; it filters several sensitive terms and deduplicates exact case-insensitive content before saving as Important.
- generate_reply() reads recent conversation history and relevant memories, then tries PRIMARY_MODEL followed by FALLBACK_MODEL through Gemini.
- Provider metadata in the API response is source-reported; provider code confirms Gemini calls in this runtime.
- The memory forget endpoint was previously observed to directly delete a row; no authentication/approval gate was evident in the inspected route. Keep this runtime localhost-only until security hardening is designed.

The v1/v2 backup files contain similar schema/provider code. They are historical copies, not candidates for automatic deletion.

## 5. Bridge memory/provider/governance findings
- memory/memory_engine.py implements save/search/get/update/delete against its own memories table. Update and delete require approved=True.
- integration_engine.process_chat() calls route_task, dispatch, approval checks and execute_plan(). It does not call Bridge memory save/search functions.
- Bridge server.py defines both OpenAI and Gemini provider functions. The active /chat route passes ask_gemini to process_chat() in the audited source. The health response previously observed reports Gemini as primary and OpenAI disabled. Do not infer OpenAI is active merely because an OpenAI function exists.
- agent_dispatcher.dispatch() returns planning-only for general routes; research/coding/file agents also produce plans rather than actual general-purpose execution.
- Permission engine and tool registry classify permissions; they are not capability executors.
- Scheduler approval resolution changes a due schedule to approved_ready or rejected. No post-approval executor was found in the inspected implementation.

## 6. Integration implications
1. There are three distinct memory stores (NiRa Core, Aadhini Core, Bridge) with different schemas and policies. Treat them as legacy data sources behind a future Memory Facade; do not merge tables or rewrite schemas now.
2. Aadhini Core is the selected architectural owner of the future memory contract, consistent with the locked system identity. This does not yet prove that the existing v3 runtime is the final selected deployment.
3. NiRa remains the conversational companion/UI. Its existing memory must remain readable during transition; preserve mode_scope, bucket, pinned state and provenance.
4. Bridge memory is currently empty and disconnected from the chat path. It should not become a competing source of truth.
5. Provider calls should eventually sit behind one Core-owned provider adapter. Provider identity must be based on the provider actually invoked, not route metadata.
6. Approval records must bind to exact action and parameters. An approval-ready scheduler row is not an executed task.
7. Before any migration: verify the existing Phase 1 backup manifest, perform a new timestamped backup, build a field-level mapping, test import/export on copies, verify row counts and content hashes, test restore, and retain rollback copies.

## 7. Recommended next implementation sequence
**P2-A — Freeze API compatibility contract:** preserve current Android /health and /chat response fields through an adapter; preserve Mobile Agent /brain forwarding behavior and Bridge-specific /chat, /discuss, /schedule, /scheduled, /approve contracts during cutover.

**P2-B — Implement a thin Aadhini Gateway:** one canonical client-facing entry point, initially delegating to existing runtimes without changing their DBs. Resolve the observed 8765 collision through a recorded port decision and compatibility routing; do not change ports until a tested cutover plan exists.

**P2-C — Add Core-owned Memory Facade in read-only mode:** read from existing stores with source labels and stable IDs; compare returned records and counts; no writes, deletion, or schema migration in this stage.

**P2-D — Unify provider adapter:** centralize provider selection, timeout/error handling, fallback and truthful provider metadata. Keep keys server-side; do not expose secrets to WebView/localStorage.

**P2-E — Governance/execution boundary:** make policy evaluation authoritative in Core; approvals bind to exact operations; add explicit executors only for individually tested capabilities. Scheduler completion must be recorded only after execution confirmation.

**P2-F — Memory write/migration plan:** after parity and restore tests, implement Temporary/Permanent/Archive lifecycle, provenance, pin/review, deduplication, deletion tombstones, conflict handling and cloud sync as a separately staged change.

## 8. Status and non-actions
- P1.2 memory/provider audit: complete.
- Seven DB integrity checks: 7/7 pass.
- Source changes: none.
- Database changes/migrations: none.
- Port changes: none.
- Services started: none.
- Cloud sync / ChatGPT sync: not implemented or verified.
- Device end-to-end gateway integration: not performed.

## 9. Next checkpoint
The next work item is to update the Phase 2 integration blueprint with these P1.2 findings and finalize the compatibility-first gateway plan. Implementation should begin with a reversible gateway/adapter layer, not a memory migration or rewrite.