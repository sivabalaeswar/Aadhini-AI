# WRK-05D — Core-Owned Tasks, Schedules, and Approvals

**Status:** Final evidence-based documentation specification; no runtime implementation in this assignment  
**Evidence baseline:** Aadhini-AI commit c8180219c06ac41158e17f4b9d681e45fd4ec25d, branch engineering/aadhini-gateway-v1  
**Related work:** WRK-05 parent issue #3, WRK-05A issue #5, WRK-05D issue #8  
**Scope:** Ownership, lifecycle semantics, approval verification boundary, and Android execution-adapter contract. This specification defines no new HTTP route or live capability.

## 1. Authority and locked decisions

The Gateway is an adapter. Aadhini Core is the sole authority for task records, task lifecycle, schedule definitions, approval policy, approval records, and approval verification. The Gateway translates and routes calls; it does not own state or policy. AI Bridge is advisory/collaboration only and must not be an authoritative task database or execution authority. Android provides runtime permission handling and platform notification, wake-up, and execution adapters under Core policy.

WRK-03 D-01–D-04 remain locked and binding. D-04 is explicit:

- Android owns runtime permission handling.
- Core owns approval verification authority.
- Storage must be encrypted.
- Audit logging must contain metadata only.

Other locked WRK-05 constraints relevant here:

- Task, schedule, and approval authority stays in Core; planning, approval-ready, or queued state is never execution success.
- Gateway/Core contracts and legacy compatibility must be preserved by an adapter. Existing legacy Bridge routes may remain during transition, but they cannot make Bridge authoritative or bypass Core approval verification.
- Duplicate protection and safe retry boundaries are required; do not blindly retry non-idempotent task/approval operations.
- Full live/device integration is a separate gate and is not claimed by this specification.

**Evidence labels:** Observed = present in G1 source or recorded by the cited source audit. Locked = an approved decision above. Proposed = target semantic behavior recommended here, not a claim about current code. Unresolved = the exact detail cannot be established without source or an additional approved technical choice.

## 2. Existing behavior and evidence

| Component / operation | Observed behavior | Evidence limit |
|---|---|---|
| Gateway POST /schedule | Raw request is forwarded to the configured Bridge URL. Upstream status/body are passed through, subject to the Gateway response-size limit. | No current Core schedule route is used by this Gateway route. The exact Bridge request/response fields and status codes are not captured in repository sources. |
| Gateway GET /scheduled | Raw Bridge response/status is passed through. | No authority or state normalization in Gateway. |
| Gateway POST /approve | Raw request is forwarded to Bridge and response/status passed through. | Gateway does not perform Core approval verification or add replay protection. |
| Bridge approval records | Audit reports persistent UUID approval records bound to the exact task and mode; pending decisions can transition to approved or rejected. | This is audit-recorded Bridge behavior, not proof of Core-owned approval records or a current wire schema. |
| Bridge scheduler | Audit reports timezone-aware scheduled rows; due scheduled tasks move to awaiting_approval and create an approval request. Approval resolution moves the schedule to approved_ready; rejection moves it to rejected. | No post-approval executor was found in the inspected scheduler source. approved_ready does not prove execution. |
| Bridge task engine | Audit reports SQLite task CRUD; update/delete functions require approved=True. The audited chat path did not show direct dispatch to those CRUD functions. | This does not make Bridge task state authoritative under WRK-05D. |
| Bridge permissions and tools | Audit reports a permission catalogue and registered tools; those components classify permissions and return plans, not general capability execution. | A permission result or tool registry entry is not execution evidence. |
| G1 action status helper | The current contract helper names response_only, awaiting_approval, executing, succeeded, and failed, with executor confirmation required for succeeded. | These are observed G1/G0 values, not an approved final WRK-05D task/approval state enum. |

The audited external source locations are recorded as:

- Core v3: aadhini_core/app/aadhini_engine_v3.py
- Bridge v02: historical Termux package ~/downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02, including server.py, integration_engine.py, security/approval_workflow.py, tasks/task_engine.py, and tasks/scheduler.py.

These runtime sources are not part of the repository baseline used here. This specification does not inspect secrets, .env values, databases, or private memory.

## 3. Target responsibilities

| Responsibility | Core | Gateway | AI Bridge | Android |
|---|---|---|---|---|
| Task record and lifecycle | Sole authoritative owner; validates and persists state | Translates/routes only | May advise or produce a plan; no authoritative task state | No authoritative task record |
| Schedule definition and lifecycle | Sole authoritative owner; determines due and policy state | Translates/routes only | May provide advisory planning; no authoritative schedule state | Notification/wake-up adapter only; a wake-up does not change Core state |
| Approval policy and verification | Sole authority; creates/verifies/resolves approval | Carries request/response only; does not approve | No authority to verify or grant approval | No Core approval authority |
| Runtime permissions | Consumes execution outcome/policy signals as appropriate | No permission authority | No permission authority | Owns Android OS permission prompts and checks |
| Capability execution | Authorizes/coordinates eligible execution and records authoritative result | Does not execute capabilities | Does not claim general execution | Executes only through supported, permission-granted Android adapters |
| Storage | Owns authoritative encrypted storage | No SQLite/direct storage access | Must not become competing source of truth | Does not independently persist authoritative task/approval state |
| Audit | Owns authoritative metadata-only audit policy/records | May propagate correlation metadata | No private payload audit duplication | Returns execution outcome metadata; does not log full private payloads |

This responsibility split is locked. The exact transport between Core and Android and any Bridge compatibility delegation are not established by current source.

## 4. Proposed lifecycle semantics

The following lifecycle is a semantic proposal for implementation under the locked authority boundary. State labels in this section are descriptive; exact wire enum values remain unresolved until agreed with the API/reliability work.

### Task

1. A task request reaches Core through the Gateway. A plan or proposed task is not execution.
2. Core validates the request and evaluates policy. If approval is required, Core records an approval-pending state bound to the exact operation. If approval is not required, Core may mark the task eligible for dispatch.
3. Core verifies an approval decision before marking the exact operation eligible. Approval must be bound to the task and exact action/parameters; changing the operation invalidates the prior approval. This binding is proposed from the audit recommendation and requires implementation evidence.
4. Core dispatches an eligible operation to a supported Android adapter. Android checks and handles OS runtime permissions before performing a platform action.
5. Android returns an execution result. Core validates correlation, records the authoritative result, and only then may report success. A dispatch acknowledgement, approval, notification, wake-up, or adapter start is not success.
6. Rejection, cancellation, permission denial, adapter failure, timeout, and expiry must remain distinguishable outcomes. Exact state labels and retry behavior are unresolved.

### Schedule

1. Core owns the schedule definition, time-zone interpretation, due state, cancellation, and associated task/approval relationship.
2. Android or another platform adapter may deliver a wake-up/notification. It is a trigger to ask Core to reevaluate due work, not an authoritative schedule transition or approval.
3. Core rechecks current task/schedule state and policy at the due boundary. It verifies approval for the exact operation before dispatch.
4. Core sends eligible work to the Android adapter; Android handles runtime permissions and reports an execution outcome; Core records terminal state.
5. The audited Bridge transition scheduled → awaiting_approval → approved_ready/rejected is historical behavior only. WRK-05D target ownership places equivalent authoritative state in Core. Exact approval timing (at schedule creation or when due) is unresolved.

### Approval

- Core creates and stores authoritative approval requests and decides whether approval is required.
- Core verifies the approving actor/decision, the exact action and parameters, and whether the approval is still valid before dispatch.
- Approval state is not execution state. Approval-ready only means Core may consider dispatch after current policy and Android permission checks.
- A stale, mismatched, rejected, replayed, or already-consumed approval must not authorize a different or duplicate operation.
- Android runtime permission is a separate platform gate. Android permission does not replace Core approval; Core approval does not grant Android OS permission.
- The exact user identity/authentication proof, approval expiry, one-time consumption rule, version binding, and replay response are unresolved protocol details.

## 5. API and state contract boundary

No new method/path is defined here. Existing G1 paths are documented in Section 2; audited Core/Bridge source does not provide enough repository evidence to specify canonical methods, payload schemas, or HTTP status codes. New route names must be decided in the canonical API contract before runtime changes.

The following semantic information is required across the future interface, but exact JSON field names/types are proposed or unresolved:

- A request correlation/idempotency identifier and an authoritative task or schedule identity.
- The requested operation and the exact parameter set that approval covers.
- The current authoritative lifecycle/approval state as reported by Core.
- A schedule time with an explicit time-zone interpretation.
- An approval decision tied to its operation and approving actor.
- An Android adapter execution request and a correlated result containing outcome metadata.
- A Core-authoritative result before any response reports succeeded.

Proposed reliability behavior, subject to WRK-05E agreement: mutations use stable idempotency identity; a duplicate with the same request and payload does not repeat side effects; reusing an identity with a different payload is rejected; non-idempotent mutations are not blindly retried. Retention period, response replay, conflict status, and exact ID ownership remain unresolved.

## 6. Encryption and audit

**Locked:** persisted task, schedule, and approval storage must be encrypted. Audit logging contains metadata only.

**Proposed minimum audit metadata:** opaque record/request identifiers, event kind, timestamp, actor/component category, prior/new state labels, and a safe outcome code. Do not place user message content, private memory, secrets, full action parameters, or approval content in audit events. Exact allowed metadata fields and retention period are unresolved.

Encryption algorithm, key storage/rotation, backup/restore treatment, and database migration are not specified by this document. Existing databases must not be merged, rewritten, or migrated under this documentation-only assignment.

## 7. Compatibility and migration constraints

- Keep existing Gateway routes recognizable during transition: POST /schedule, GET /scheduled, and POST /approve. Their current Bridge pass-through behavior is observed, not the target authority model.
- A future implementation must preserve legacy request/response behavior for callers where required while making Core the source of truth. A compatibility facade may forward to Core; it must not independently create or verify authoritative Bridge records.
- Do not claim the existing Bridge scheduler executes approved tasks. The audit did not find a post-approval executor.
- Do not silently map Bridge states to Core success. Only a Core-recorded result based on an Android adapter execution outcome can support succeeded.
- Resolve the known 8765 NiRa Core/Bridge listener collision before any separately approved live pilot. This specification makes no port decision and starts no services.
- Existing G1 mocked tests do not establish live Core, Bridge, Android, permission, or execution behavior.

## 8. Required acceptance tests

These are documentation requirements for later implementation verification; they were not run for this specification.

| Area | Acceptance cases |
|---|---|
| Authority | Gateway cannot access SQLite; Bridge advisory/planning output cannot create authoritative task/schedule/approval state; Core remains the returned source of truth. |
| Task lifecycle | Core validation; policy requires/does not require approval; approval pending is not execution; only a correlated adapter result can produce success; reject/cancel/failure/timeout remain non-success. |
| Approval binding | Approval for one task/action/parameter set cannot authorize a changed task/action/parameters; wrong actor, rejected, expired, stale, replayed, or consumed approval is denied according to the agreed protocol. |
| Idempotency/retries | Duplicate task/schedule/approval mutation cannot cause duplicate side effects; same request identity with conflicting payload is handled per explicit contract; timeout retry does not duplicate a non-idempotent action. |
| Scheduling | Time-zone validation; due/not-due; cancel before due; approval timing; wake-up duplicate/missed/late delivery; Core rechecks state at dispatch; no execution from an approved_ready row alone. |
| Android adapter | OS permission granted, denied, revoked, and unavailable; adapter result success/failure/timeout; duplicate dispatch; Core approval granted while Android permission denied; Android permission granted while Core approval absent. |
| Encryption/audit | Persisted state is encrypted under the selected implementation; audit includes only approved metadata and excludes payload, secrets, message, memory, and full action parameters. |
| Compatibility | Legacy /schedule, /scheduled, /approve request/response fixtures remain compatible through the chosen Core delegation; planning/approval states are not translated to succeeded. |
| Live integration gate | Separately approved tests verify Core↔Gateway route contract, Core↔Android adapter behavior, actual listener ownership, and Android permission path. Mocked tests are reported separately and never as live evidence. |

## 9. Unresolved implementation details

These evidence gaps do not change the locked ownership decisions:

1. Exact authoritative Core v3 source revision, task/schedule/approval endpoint methods, paths, payloads, response schemas, and status/error codes.
2. Legacy Bridge request/response fixtures and the exact compatibility delegation mapping from its routes to Core-owned operations.
3. Exact lifecycle enum names and state transition persistence model.
4. Approval identity proof, actor authentication, expiry, one-time consumption, version binding, and replay/conflict response.
5. Whether approval is requested at schedule creation, at due time, or according to a Core policy; recurring schedule and timezone/clock-change semantics.
6. Supported Android execution adapter capabilities, operation allowlist, notification/wake-up mechanism, and result evidence format.
7. Idempotency-key ownership, duplicate retention window, durable replay behavior, and exact conflict/error status.
8. Encryption implementation and key lifecycle; exact metadata whitelist and audit retention.
9. Canonical API field names/types and error envelope details for task/schedule/approval operations.
10. The historical 8765 collision’s current listener ownership. No runtime state was checked in this documentation pass.

## 10. Source evidence and hashes

SHA-256 values below identify repository files at the c818021 evidence baseline. Core v3 and Bridge runtime files are external audit-recorded paths; no hashes are claimed for unavailable source bytes.

| Repository path | Evidence | SHA-256 |
|---|---|---|
| gateway_server.py | G1 routes and current Core/Bridge forwarding boundary | 5806B3038F76734091309133DB537336665F952C710CCDC9281914A9F8AE27C6 |
| gateway_contract.py | G1 status/error helper behavior; not proof of Core-owned approval | C1AA504660AA91F180DB7398BE762BBC4863F2676125C1C88A4C7334820EC5C6 |
| archive/PHASE1_RUNTIME_INTEGRATION_AUDIT_2026-12-24.md | Bridge approval/scheduler/task source audit and missing executor evidence | 7839E1ADD84C2D5F2CC0F6397F85737041943FE437E8F9D572C63618FBF443EF |
| archive/PHASE2_P1.2_MEMORY_PROVIDER_AUDIT_2026-12-24.md | Core authority, approval binding and execution-boundary recommendations | C16C3BF52C8C1DC440184847DA16B78332FD04BAD2FB397C22FC3F22DD4C42B3 |
| archive/P2_GATEWAY_G0_BACKEND_DECISION_AND_CONTRACT_2026-12-24.md | Gateway/Core ownership, compatibility and no-fake-success baseline | 6EB4D4EE83B608A07273ADB47959C8DDE507C1DCBEEC1E53CBABD0FF30884D89 |
| archive/P2_GATEWAY_G1_IMPLEMENTATION_REPORT_2026-12-25.md | G1 scope, mocked evidence, deployment gates | 433183B19FB378E9012F1508F4F6237C9010A49CD91D4DE43C9A3EBC7BEE198B |
| archive/DECISION_REGISTER.md | Frozen architecture/continuation decisions; corrected SHA-256 | 2CD998810F6A860EECEDB9816868B5BDBDC2368CA43CFB1C1010803A8EE5C9E1 |

## 11. Final status

This is the final documentation-only WRK-05D specification under available evidence. It defines authority and target lifecycle semantics while leaving unsupported route names, schemas, status codes, and runtime capabilities explicitly unresolved. No runtime implementation, database change, test run, live service, or device integration is claimed.
