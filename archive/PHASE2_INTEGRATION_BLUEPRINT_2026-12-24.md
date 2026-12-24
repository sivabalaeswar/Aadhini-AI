# Aadhini OS — Phase 2 Integration Blueprint
Date: 2026-12-24
Status: Planning baseline only — no source or database changes authorized by this document.

## 1. Canonical system identity (locked)
- Aadhini OS is the Master System / Master Operating Intelligence.
- Aadhini Core is the intelligence, context, decision and governance engine.
- NiRa is Aadhini's virtual chat companion and conversational identity; it is not a separate OS or the Master OS.
- NiRa 3D Avatar is the visual/conversational presence layer.
- BIK-E is a connected Smart Bike subsystem in the Aadhini ecosystem.

## 2. Evidence baseline
The following is based on the Phase 1 Termux source audit and repository branch audit. Source-level presence is not proof of live runtime integration.

| Existing component | Observed responsibility | Current limitation |
|---|---|---|
| Aadhini Core Kotlin prototype | Modular core/platform/Android structure; Core client targets localhost:8766 | Inspected Android chat path used OfflineTamilProvider and did not use AadhiniCoreClient |
| Aadhini Core v3 Termux Python | Chat, modes, SQLite memory API; defaults to 8766 | Standalone; not connected to current NiRa/Agent chat path; direct memory mutation endpoints lack evident auth |
| NiRa Core Python | NiRa chat brain on localhost:8765; SQLite memory | Port collides with Bridge v02 default |
| Bridge v02 | HTTP routes, model provider, planning, approval workflow, scheduler | Also defaults to 8765; overlaps NiRa Core; generic tools mostly planning-only |
| NiRa Mobile Agent | Local API on 8767; approval-gated browser launch for validated YouTube/browser URL | Narrow browser-open executor only; not general device automation |
| Newavatar Android wrapper | WebView avatar UI, speech integration and local chat endpoint | Currently targets 8765; some JS libraries load from CDN; API key storage hardening needed |
| Seven SQLite DBs | Existing memory/session/agent/approval/task/scheduler records | Multiple overlapping stores; preserve all data pending consolidation design |

## 3. Target logical architecture
```text
User (voice / text / touch)
          |
          v
NiRa Companion UI + 3D Avatar
          |
          v
Aadhini Gateway / Request Contract
          |
          v
Aadhini Core (Master Intelligence)
  |       |        |          |
  |       |        |          +--> Governance / permissions / approvals
  |       |        +-------------> Agent router / task planner
  |       +----------------------> Memory service
  +------------------------------> Model provider adapter(s)
          |
          +--> approved capability adapters
                  |--> Android / Mobile Agent
                  |--> Files / local device
                  |--> Scheduler / tasks
                  |--> BIK-E subsystem (later, isolated adapter)
```

The avatar is a presentation surface. It must not own system memory, API secrets, permissions or decision authority. NiRa requests capabilities through Aadhini Core; agents do not bypass the Core governance boundary.

## 4. Proposed responsibility ownership
- Aadhini Core: canonical request lifecycle, context assembly, routing, policy decisions, memory access interface, provider selection and audit events.
- NiRa: conversation UX, persona, voice turn-taking, avatar state and user-facing explanation. It forwards requests and renders responses.
- Gateway/API contract: stable versioned interface between UI and Core. One documented contract, not multiple competing chat endpoints.
- Memory service: logical single source of truth, initially preserving existing SQLite databases. No physical DB consolidation until schema/data mapping and restore tests are approved.
- Agent/capability adapters: narrowly scoped operations; all mutations/external actions require policy evaluation and approval where applicable.
- Scheduler: records due events and requests approval. It must not imply a scheduled action ran until an executor reports completion.
- BIK-E: separate device adapter and safety boundary; no direct access to general assistant secrets or unrelated capabilities.

## 5. Port and endpoint reconciliation — allocation pending
Observed defaults: NiRa Core 8765; Bridge v02 8765 (collision); Aadhini Core v3 8766; Mobile Agent 8767; Newavatar calls 8765.
Do not change ports based on this proposal alone. First capture current start scripts, app base URLs, health payloads and actual listener state together. Then select one canonical gateway endpoint and update clients through a compatibility period. Avoid two servers binding the same host/port. Record any allocation as a decision before implementation.

## 6. Canonical request lifecycle (target)
1. UI sends a versioned request with request_id, conversation_id, mode, user text and client metadata.
2. Gateway validates size, schema, origin and caller identity.
3. Core loads only relevant context and memory.
4. Router selects model and/or agent; provider metadata must reflect the provider actually called.
5. Planner describes requested capability and risk.
6. Policy engine classifies read/create/modify/delete/execute/external operations.
7. Approval service binds approval to exact request, action, parameters, requester and expiry; approval is single-use.
8. Capability adapter executes only the approved, validated action.
9. Result and audit event are persisted; UI receives truthful status (planned, awaiting_approval, executing, succeeded, failed).
10. Memory extraction is a separate policy-controlled step; new facts start Temporary and are not silently promoted.

A model response is not an execution result. A plan is not an execution result. A queued approval is not a completed scheduled task.

## 7. Memory integration strategy
Approved design intent: cloud storage plus two-way ChatGPT synchronization, continuing the existing Aadhini Core + Termux + SQLite foundation. This remains a design decision, not a verified implementation.
Before implementation: inventory each DB schema, row counts, timestamps and restore evidence; map duplicate concepts; define memory identity, lifecycle (Temporary, Permanent, Archive), pin/review, provenance and deletion tombstones; define conflict policy, idempotency, encryption/key ownership, offline queue and recovery; specify supported ChatGPT sync scope; preserve all seven DBs as read-only legacy sources until migration tests and rollback are proven.

## 8. Security and reliability gates
- Keep local services bound to 127.0.0.1 unless authenticated transport is separately reviewed.
- Never expose provider keys to WebView/localStorage or client-side JavaScript. Keep secrets behind protected backend/Android secure storage boundaries.
- Add caller authentication where needed; Origin validation is supplemental, not authentication.
- Enforce request size, schema validation, rate limits, timeouts and safe error redaction.
- Approval must bind exact operation and parameters, expire, be single-use, and reject replay or task/mode mismatch.
- Scheduler approval is permission to proceed, not proof of execution; add an explicit executor and completion state.
- Unknown actions deny by default. Audit logs must not contain secrets or unnecessary personal content.

## 9. Integration sequence (proposed; no implementation performed)
**P0 — Contract and baseline:** freeze a versioned Core API contract; capture start scripts, app URLs, endpoint payloads and health responses; resolve the 8765 collision with an explicit compatibility plan.
**P1 — One chat path:** connect NiRa UI to one Aadhini-owned gateway/Core path; keep avatar and voice as presentation adapters; test typed and voice conversations on Motorola.
**P2 — Governance and capabilities:** consolidate permission/approval checks behind Core policy interface; keep browser launch narrow; add truthful task execution states and scheduler executor design.
**P3 — Memory facade:** expose one Core memory API over existing DBs using read-only adapters first; verify parity and rollback before migrations; then implement lifecycle.
**P4 — Cloud and ChatGPT sync:** select cloud provider and encryption/key model; implement idempotent bidirectional replication, conflict handling, deletion propagation and restore; test with non-personal data first.
**P5 — Ecosystem adapters:** integrate BIK-E and other devices through isolated capability adapters and explicit safety policies.

## 10. Acceptance criteria
- One authoritative Core request path; no competing chat brains silently active.
- NiRa UI uses Core without owning intelligence, memory or secrets.
- Every action has a policy decision and auditable approval where required.
- No action is reported successful without executor confirmation.
- Existing memory/task/approval data remains intact and restorable.
- Memory sync is idempotent, conflict-aware, encrypted and deletion-aware.
- Motorola tests cover offline, provider failure, approval denial, replay, timeout and recovery.
- CI build success is reported separately from device install/runtime test success.

## 11. Decisions and remaining gates
1. **Transitional Gateway backend — APPROVED:** Aadhini Core v3 Python, selected by the project owner on 2026-12-24. Kotlin Core remains part of the project and is not rejected.
2. **G0 API contract baseline — FROZEN for G1 mocked tests:** see `P2_GATEWAY_G0_BACKEND_DECISION_AND_CONTRACT_2026-12-24.md`.
3. Cloud provider and encryption/key ownership for Universal Memory v2 remain open.
4. Exact ChatGPT sync mechanism and scope within supported interfaces remain open.
5. Gateway/backend port allocation remains open until a fresh consolidated listener/startup check before G2.

## 12. Current phase status
- Phase 1 source/runtime audit: documented.
- Phase 2 P1.2 memory/provider audit: documented; seven DB integrity checks passed.
- P2-A/P2-B compatibility-first Gateway design: documented in `P2A_P2B_COMPATIBILITY_FIRST_GATEWAY_DESIGN_2026-12-24.md`.
- Source code changes: none.
- Database migrations: none.
- Port changes: none.
- Live end-to-end Motorola integration: not yet verified.

G0 backend decision is recorded: Aadhini Core v3 Python. G0 API contract baseline is frozen for G1 mocked tests. Next safe action: implement/run G1 mocked contract tests without starting services or binding ports. Before G2, perform one fresh consolidated Termux listener/startup check and record port allocation. Do not change ports or clients before that gate.