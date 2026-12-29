# WRK-05 — Source Conformance Review & Final Gate
**Date:** 29 December 2026  
**Repository:** sivabalaeswar/Aadhini-AI  
**Evidence branch:** coordination/wrk-05-source-gap-audit  
**Engineering baseline:** engineering/aadhini-gateway-v1 @ c8180219c06ac41158e17f4b9d681e45fd4ec25d  
**Parent:** [WRK-05 #3](https://github.com/sivabalaeswar/Aadhini-AI/issues/3)  
**Canonical decisions:** [WRK-05 Canonical Contract Baseline v1.0](WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md)

## 1. Executive disposition

**WRK-05 policy/design reconciliation: COMPLETE.** The canonical baseline and final 05A–05F documents define the approved target behaviour.

**WRK-05.1 source identity capture: COMPLETE.**  
**WRK-05.2 structural inventory: COMPLETE.**  
**WRK-05.3 semantic source review: COMPLETE for the allowlisted functions extracted.**

**Engineering implementation, security proof, database/schema audit, test execution and end-to-end integration: NOT COMPLETE.**

**Final gate: NO-GO for live integration, production rollout, APK rollout or deployment.** The read-only source evidence confirms substantive mismatches in current Core v3 / Bridge v02 excerpts. This report closes the read-only evidence tasks only; it does not close parent issue #3 or the implementation child issues #5–#10.

No production source, database, APK, UI, service, port or deployment state was changed by the Termux inventory/extraction steps.

## 2. Evidence captured

User supplied the complete Termux output for the following read-only steps:

- WRK-05.2 inventory captured at 2026-12-29T11:11:28+05:30.
- WRK-05.3 semantic extraction captured at 2026-12-29T11:12:59+05:30.
- Python: 3.13.13; device environment: Termux on Motorola Edge 60 Pro.
- Six source files were present; all before/after SHA-256 values matched the WRK-05.1 manifest; all six AST parses succeeded.
- The semantic helper extracted 559 allowlisted source lines. It did not import or execute project code, read .env, open databases, or modify source/configuration.
- The helper explicitly excluded provider request functions, API-key loading and system-prompt/chat generation functions.

### Source identity verified

| Component | SHA-256 |
|---|---|
| Core v3 app/aadhini_engine_v3.py | a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608 |
| Bridge v02 server.py | 731db5c20d702946f89e41c07320dcee8199f0e858ac0aeab7867230cac01700 |
| Bridge integration_engine.py | 0b75980936b188ed4e8aa496532598ca82b05eb618dd16965e0d1df5cf5e498a |
| Bridge tasks/scheduler.py | c408f11543d2ed7e3ef5d76ec762b5723b4491fb2d9bd87ed060148cebd0ed80 |
| Bridge security/approval_workflow.py | ab75a84a02e3214e5f6feec1f1e7514268f2d73eef032441b710051233f1c818 |
| Bridge tasks/task_engine.py | 3383abf095c4c2b27c3954f55415d9d7ff47678b52b4ff362e3c45cc3643dfe9 |

The Termux source paths are outside the GitHub repository worktree; no Git commit/branch identity is asserted for these six device-side files.

## 3. Source findings — Core v3

The following statements are limited to the exact functions and schema declarations extracted from aadhini_engine_v3.py.

### 3.1 Conversation and mode isolation

- init_db() creates session_state with a single-row constraint id=1; current_mode() reads that row. This is a process-wide/global mode state in the inspected implementation (source lines 89–109).
- conversation_messages is created with role, content, mode and created_at; no conversation_id or vault scope appears in this table definition (lines 96–99).
- recent_history() selects the most recent messages by ID only. It has no mode or conversation filter (lines 120–125).
- /chat reads the current global mode and calls generate_reply(message, mode); the handler does not resolve a conversation ID or per-conversation override (lines 345–360).
- /mode/switch writes the single session_state row (lines 318–321 and 112–117).

**Assessment:** Target conversation-scoped mode overrides and conversation-isolated history are **ABSENT from the inspected Core v3 path**. This is a direct mismatch with WRK-03 D-01 and WRK-05B.

### 3.2 Memory ownership and privacy scope

- memory_items is created with category, content, pinned and created_at fields; no conversation identity, scope ID, vault scope or expiry field appears in the extracted declaration (lines 100–103).
- relevant_memories() reads a shared set of up to 250 records from memory_items, ranking pinned and matching entries without conversation/mode scope filters (lines 128–141).
- /memory/list returns memory content, not metadata-only output (lines 306–311).
- /memory/add, /memory/forget and /memory/pin directly insert/delete/update records through the selected handlers (lines 322–343).

**Assessment:** Basic memory CRUD/retrieval exists, but the approved Global Personal Memory, Conversation Context, mode partition, 7-day retrieval expiry, promotion and Intimacy isolation rules are **not evidenced and are materially absent from the inspected schema/functions**. The /memory/list content response also differs from the target's privacy-minimised default.

**Encryption limitation:** The extracted init_db() shows WAL mode and table declarations. The connect() implementation and database files were not inspected/opened in this task. Therefore this report does **not** conclude that the current database is plaintext or unencrypted; encryption-at-rest remains **unverified**.

### 3.3 Core handler and error behaviour

- The selected Core handlers contain no visible signed-client verification or owner approval check. This is limited to the extracted handler functions; it is not a claim that every possible outer runtime layer was exhaustively inspected.
- Runtime errors are logged with exception representations. A caught RuntimeError is returned to the caller as an error string with status 503; unhandled exceptions are logged and converted to a generic 500 response (lines 363–370).
- The extracted Core routes do not show canonical request_id propagation, conversation identity, durable idempotency or the approved standard error envelope.

**Assessment:** Canonical correlation/idempotency/error semantics and authenticated Android request proof are **not evidenced in the inspected Core path**. WRK-06 remains the security verification owner.

## 4. Source findings — Bridge v02

### 4.1 Separate task/schedule/approval persistence

- Bridge scheduler creates and queries its own scheduled_tasks table (lines 17–29, 31–55).
- When a schedule becomes due, run_due_tasks() creates a Bridge approval request and changes the Bridge schedule row to awaiting_approval (lines 57–85).
- resolve_schedule_approval() changes Bridge schedule state to approved_ready or rejected (lines 87–94).
- start_scheduler() starts a daemon worker (lines 104–113). This extract confirms the function's capability; it does not by itself prove whether or when a running server invokes it.
- Bridge approval module creates its own approvals table with approval ID, task, mode, status and timestamps. No expiry, authenticated actor, operation/parameter hash or consumed-at field appears in the extracted table declaration (lines 13–24).
- check_approval() checks approved status and exact task/mode equality, but the extracted function does not consume the approval atomically or enforce one-time use at dispatch (lines 54–65).
- Bridge task engine creates its own tasks table (lines 28–41). Its update/delete functions accept a boolean approved=True argument; they do not themselves verify an authenticated actor or Core-issued approval identity (lines 111–170).
- process_chat() calls Bridge check_approval(), requests a new Bridge approval when needed, then calls execute_plan() with a boolean approval_granted flag (lines 9–46).

**Assessment:** The selected Bridge v02 modules implement independent task, schedule and approval persistence/decision paths. This is a direct ownership conflict with WRK-03 D-03 and WRK-05D, which require Core to be the sole authority. Bridge must be de-authorised or retained only as an advisory/compatibility adapter. Do not simply expose these legacy stores through Gateway.

### 4.2 Bridge HTTP handlers and error disclosure

- Bridge exposes GET /scheduled (lines 168–172) and POST /schedule, /approve, /chat, and /discuss (lines 177–273).
- POST /approve calls Bridge approve_request() and resolve_schedule_approval() (lines 216–235).
- Generic exceptions are returned to the caller as detail, truncated to 1,800 characters (lines 549–553).
- The selected do_OPTIONS() merely returns a JSON success response. The excerpt does not establish an approved Origin/CORS/Host policy (lines 153–154).

**Assessment:** Legacy Bridge authority and raw exception detail exposure are confirmed in the selected code. Authentication, Host/Origin, CORS and transport must be verified in WRK-06; absence from this narrow extract is not a full-server security audit.

## 5. Conformance matrix against approved target contracts

| Contract area | Source evidence classification | Result |
|---|---|---|
| WRK-05A — Core/Gateway request identity and route contract | PARTIAL / NOT EVIDENCED | Selected Core handlers do not show canonical request ID, conversation ID or standard error envelope. Exact full runtime route matrix remains incomplete. |
| WRK-05B — conversation mode isolation | ABSENT in inspected Core path | Single global mode row; history query is not conversation- or mode-filtered. |
| WRK-05C — unified scoped memory/storage | PARTIAL basic CRUD; target scope ABSENT in inspected schema/functions | Shared memory retrieval; no conversation/vault/expiry fields shown; memory list returns content. Encryption status unknown. |
| WRK-05D — Core-owned tasks/schedules/approvals | ABSENT in inspected Core path; Bridge-owned pathways PRESENT | Separate Bridge task, schedule and approval tables/functions. Approval expiry, actor binding and atomic one-time consumption not evidenced. |
| WRK-05E — reliability/idempotency | NOT EVIDENCED in selected Core/Bridge functions | No durable request ledger or replay/conflict behaviour shown. Bridge returns exception details. |
| WRK-05F — integration verification | PENDING | No tests executed by this read-only review; no Tier 2/3/4 evidence. |
| WRK-06 — authentication, encryption and Android transport | UNVERIFIED here | Separate WRK-06 workstream and actual-device proof are still required. |

### Important distinction

The above is a semantic assessment of six hash-identified Termux files and selected function bodies. It does not prove runtime reachability, current listener ownership, the full Android app's production request path, uninspected middleware, database contents/encryption, or provider behaviour. The existing G1 Gateway source audit is a separate evidence set at commit c818021; its findings must not be misattributed to the Termux Core/Bridge files.

## 6. Consolidated remediation order

1. **Freeze the canonical contract.** Keep WRK-05 baseline v1.0 and final 05A–05F documents as the target. Any policy deviation returns to the Product Owner.
2. **Close source uncertainty before editing.** Preserve the six verified hashes; capture any additional source required by a narrowly scoped follow-up. Read-only DB/schema/encryption audit is a separate step and must not expose rows or private memory.
3. **Complete WRK-06 prerequisites.** Verify authenticated Android client identity, Host/Origin/CSRF/Content-Type controls, approval actor binding/replay protection, API-key handling, and target-device secure key/storage capability. Do not use plaintext fallback.
4. **Implement Core authority on an isolated engineering branch.** Core must own conversations/mode resolution, memory scopes and retention, tasks/schedules/approvals, durable idempotency, approval consumption and authoritative outcomes. Plan additive/non-destructive schema migration; do not modify live DBs.
5. **Make Gateway a stateless adapter.** Forward Android request/conversation IDs unchanged; validate canonical schemas; preserve a stable error envelope and shared deadline; never use Gateway or Bridge databases for authority.
6. **De-authorise Bridge legacy mutations.** Preserve caller compatibility only through Core delegation. If safe delegation is unavailable, reject/disable truthfully. Bridge planning or approval-ready states must never mean execution success.
7. **Run verification in four distinct tiers:**
   - Tier 1: unit, mocked provider/adapter and contract tests.
   - Tier 2: local ephemeral loopback HTTP, malformed-input, concurrency, idempotency and deadline tests.
   - Tier 3: disposable-copy schema/migration, backup/hash/integrity and rollback tests. Never test migrations on live databases.
   - Tier 4: separately approved manual Motorola/Termux physical-device pilot, with named services manually started and stopped immediately after the test.

## 7. Minimum final acceptance checklist

- [ ] Canonical six modes and legacy mapping; global default plus independent conversation overrides.
- [ ] Ordinary chat mode hint does not mutate stored override; explicit mode-switch + first chat is atomic.
- [ ] Cross-conversation and cross-vault history/memory isolation, including both messages and memory items.
- [ ] Intimacy explicitly activated, non-resumable on app cold start, separately encrypted, inaccessible to standard modes; approved abstract trait promotion only.
- [ ] 7-day temporary-memory retrieval expiry without automatic deletion; permanent history unaffected.
- [ ] Cleanup is select → exact preview → explicit confirmation; one-time selection token; Intimacy excluded.
- [ ] Core-only tasks/schedules/approvals; authenticated actor + operation/parameter binding; 10-minute default approval expiry; atomic one-time consumption and replay rejection.
- [ ] Core idempotency: same ID/same payload replays prior result; changed payload/operation/principal returns 409; completed records retained 30 days; pending operations protected.
- [ ] 60-second end-to-end deadline; at most two retry attempts after initial attempt, only for safe transient failures; Android read timeout at least 65 seconds.
- [ ] Canonical error envelope on all versioned routes; connection refusal 503 vs actual timeout 504; every error has correlation ID; no raw exception detail.
- [ ] Android authenticated local-client request envelope; API keys absent from APK/localStorage; metadata-only logs.
- [ ] Legacy Bridge endpoints delegate to Core or fail safely; no Bridge-owned authoritative effect.
- [ ] Tier 1, Tier 2 and Tier 3 raw evidence reviewed; Tier 4 separate go/no-go approved.
- [ ] No P0/P1 security defect; backup, rollback and key-loss fail-closed behaviour demonstrated.

## 8. Work-item closure and remaining open work

- WRK-05.1 #11: already closed for source identity manifest.
- WRK-05.2 #15: complete — structural inventory output received and documented.
- WRK-05.3 #16: complete — allowlisted semantic review complete and documented.
- WRK-05 parent #3: **remain OPEN**. Design and read-only review are complete, but implementation, security verification and test gates are not.
- WRK-05A–F #5–#10: remain OPEN for implementation/evidence as applicable.
- WRK-06 #12 and WRK-06B #14: remain OPEN; actual Android Keystore/SQLCipher and transport proof is not complete.

## 9. Final decision

**Read-only source review: COMPLETE.**  
**WRK-05 design baseline: COMPLETE.**  
**WRK-05 engineering and integration: INCOMPLETE.**  
**Live pilot / production readiness: NO-GO.**

No source, database, APK, service, port, UI, migration or deployment change is authorized by this report. Any such action must follow its own isolated work package, backup/evidence gate and explicit approval.
