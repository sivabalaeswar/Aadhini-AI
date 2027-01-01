# WRK-05A — Gateway ↔ Core API Contract Reconciliation

**Status:** Final evidence-based documentation specification; runtime implementation is outside this assignment  
**Evidence baseline:** Aadhini-AI commit `c8180219c06ac41158e17f4b9d681e45fd4ec25d`, branch `engineering/aadhini-gateway-v1`  
**Review branch:** `wrk-05a-contract-reconciliation`  
**Scope:** Reconcile observable Gateway behavior and audit-recorded Core v3 / Bridge behavior. This document does not change runtime code, database state, ports, clients, or UI. It does not assert live integration.

**Related work:** [WRK-05 parent issue #3](https://github.com/sivabalaeswar/Aadhini-AI/issues/3), [WRK-05A issue #5](https://github.com/sivabalaeswar/Aadhini-AI/issues/5), and [WRK-05D specification](WRK-05D_CORE_OWNED_TASKS_SCHEDULES_APPROVALS.md) / [issue #8](https://github.com/sivabalaeswar/Aadhini-AI/issues/8).

## 1. Authority and decisions

The Gateway is a translation and compatibility adapter. Aadhini Core owns business logic, policy, and authoritative state. The Gateway must not access SQLite directly or make Bridge state authoritative. The AI Bridge is advisory/collaboration functionality; task, schedule, and approval authority belongs to Core. Android may provide notification, wake-up, and execution adapters under Core policy.

The following WRK-05 decisions are locked and constrain this contract:

1. **Gateway/Core boundary:** Gateway is an adapter; Core is the authority. Gateway translates frontend requests to Core-compatible formats.
2. **Modes:** support Normal, Work, Task, Emotional, Guardian, and Intimacy. There is a global default plus a per-conversation override; an unset conversation inherits the current default. A change to one conversation does not change another. App close/reopen resets active mode to Normal/General Chat and does not resume Intimacy.
3. **Memory:** Core owns memory. The request path is UI → Gateway → Core → Storage. WRK-05C locks logical scopes, promotion, retention, isolation, and user-controlled cleanup. Do not assume one physical database per mode.
4. **Tasks, schedules, approvals:** Core is the single authority for records, lifecycle, and approval policy/verification. Gateway routes. Bridge is advisory only and is neither authoritative task storage nor execution authority.
5. **Reliability:** validate requests, track request IDs, use controlled timeout/retry, return a standard response/error format, protect against duplicates, and report Core unavailability honestly. Never blindly retry non-idempotent task/approval writes.
6. **Integration:** eventual end-to-end path is Android frontend → Gateway → Core → provider → Core → Gateway → frontend. Mocked tests are distinct from live/device verification; live pilot and deployment are out of scope here.

WRK-03 D-01–D-04 are locked and binding decisions confirmed by the Product Owner and Organizer. This contract preserves them and does not reinterpret or supersede them. The exact D-01–D-03 wording is not reproduced in this document; this is an evidence limitation, not a pending decision or approval.

- **D-04 — permission, approval, storage, and audit boundary:** Android owns runtime permission handling. Core owns approval verification authority. Storage must be encrypted. Audit logging must contain metadata only.

Throughout this document, **Observed** describes behavior found in G1 source or existing audit records; **Locked** describes an approved decision; **Proposed** describes a candidate technical detail that is not established as current behavior or a locked decision; **Unresolved** describes a fact or implementation detail not established by available source evidence.

## 2. Existing contract matrix

“Observed” means present in the Gateway source. “Audit-recorded” means stated in the existing source/runtime audits; the Termux runtime source itself is not part of this repository checkout. A question mark marks behavior not established by available source.

| Owner / route | Method and path | Request | Response and status behavior | Evidence / gap |
|---|---|---|---|---|
| Gateway → Core health | GET /health → GET Core /health | No body | For a 2xx Core response containing a JSON object, returns that status and body with a Gateway identity field added. Non-2xx or non-object JSON becomes Gateway 503. Transport failure becomes 504. | Gateway source. Exact Core health schema/readiness semantics are not established. |
| Gateway → Core legacy chat | POST /chat → POST Core /chat | Raw request body forwarded unchanged | Core status and body are passed through; only Content-Type is forwarded. | Gateway source and G0 compatibility baseline. No exact current caller fixture is included in this checkout. |
| Gateway → Core versioned chat | POST /v1/chat | JSON object: required non-empty message; optional request_id, conversation_id, mode, client, locale. Body max 65,536 bytes; message max 12,000 characters. | On valid Core response returns Gateway 200 JSON with request_id, conversation_id, status, reply and optional mode/provider/model/memory/action. | Gateway and contract helper. G1 accepts ten legacy mode tokens listed below, not the six locked WRK-05 modes. |
| Gateway → Core mode | POST Core /mode/switch, only when /v1/chat includes mode | JSON body containing mode | A non-2xx mode response becomes Gateway 422. A 2xx body must parse as JSON; its shape is not otherwise validated. Then Gateway sends chat. | Gateway source. This mutates Core’s session-level mode; it is not conversation-isolated. |
| Gateway → Bridge legacy routes | POST /discuss, POST /schedule, POST /approve | Raw body forwarded unchanged | Upstream status/body passed through; only Content-Type is forwarded. Transport failure maps to Gateway 504 envelope. | Gateway source. Audited Bridge paths exist; exact request/response schemas and status sets are not captured in the repository. |
| Gateway → Bridge scheduled list | GET /scheduled | No body | Upstream status/body passed through; only Content-Type is forwarded. | Gateway source; Bridge response schema is not specified here. |
| Core v3 (audit-recorded) | GET /health; POST /chat; POST /mode/switch | Chat accepts message according to Gateway/G0 path. Exact full Core schemas are not in this repository. | Audit records chat, mode, health and SQLite-backed memory behavior. Exact per-route status codes are unavailable here. | Runtime path recorded as `aadhini_core/app/aadhini_engine_v3.py`; source not checked into this repository branch. |
| Core v3 memory (audit-recorded) | Memory list/add/forget/pin endpoints; exact methods and paths not captured here | Exact fields unavailable | SQLite-backed memory and direct forget/pin mutations were observed in the audit; exact response and status contracts are unavailable. | Gateway exposes no memory routes. Do not infer an API path or expose these endpoints through Gateway based on the audit summary alone. |
| Bridge v02 (audit-recorded) | GET /health, GET /scheduled, POST /discuss, POST /chat, POST /approve, POST /schedule | Exact schemas unavailable | Planning, permission, approval, and scheduler state are documented. An approved/approval-ready state is not evidence of execution. No post-approval scheduler executor was found in the cited audit. | Historical Termux Bridge v02 package; source is not in this repository branch. Its default 8765 port conflicts with audited NiRa Core 8765. |

### Current G1 validation and error behavior

| Condition | Current Gateway result |
|---|---|
| Malformed JSON or non-object / missing / empty message | 400; safe error body |
| Request over 65,536 bytes or message over 12,000 characters | 413; safe error body |
| Unsupported mode token | 422; safe error body |
| Core mode switch non-2xx | 422; safe error body |
| Core chat non-2xx, 4xx | 502; safe error body |
| Core chat non-2xx, 5xx | 503; safe error body |
| Upstream transport failure/timeout | 504; safe error body |
| Invalid or oversized versioned Core response | 502; safe error body |
| Unexpected Gateway exception | 500; safe error body |
| Legacy /chat and Bridge pass-through upstream response | Upstream status/body preserved for a response within the Gateway size limit |
| Health upstream non-2xx or invalid JSON shape | 503; safe error body |

Current versioned safe error envelope is:

    {
      "request_id": "string or null",
      "status": "failed",
      "error": {
        "code": "status-derived code",
        "message": "user-safe message"
      }
    }

The implementation selects error code/message primarily by HTTP status; its supplied code argument does not select the emitted code. The current map uses invalid_request/400, request_too_large/413, unsupported_mode/422, upstream_error/502, upstream_unavailable/503, upstream_timeout/504, and internal_error/500. Legacy routes do not normalize errors and retain upstream response behavior.

## 3. Canonical contract boundary for review

This section records semantics supported by locked decisions and the existing G1 contract. It does not fabricate missing Core or Bridge endpoints.

### Versioned chat

- **Request identity — observed:** G1 accepts optional request_id and conversation_id, generates either when omitted, and echoes them in the versioned response. G1 does not forward them to Core. **Proposed/unresolved:** Gateway generation of conversation_id is not a locked canonical requirement; Core persistence and idempotency/replay semantics are not evidenced. Do not treat a generated ID as duplicate protection.
- **Input — observed:** message is required and non-empty. G1 accepts the request key mode, plus optional client and locale. G1 retains client/locale in its local validated request but does not forward them to Core. **Proposed/unresolved:** canonical forwarding and field/alias policy for metadata and mode.
- **Mode resolution — locked semantics, proposed wire details:** Core owns the global default and per-conversation override. Unset conversation inherits the current default; changing one conversation does not change another. Effective mode is Core-resolved state and must not be inferred by Gateway. G1 currently serializes Core-reported `mode`; response naming as `effective_mode` is proposed and unresolved.
- **Modes — locked values, unresolved migration mapping:** the canonical set is exactly Normal, Work, Task, Emotional, Guardian, Intimacy. G1 currently accepts companion, task, work, emotional, guardian, bike, tv_kids, tv_entertainment, tv_work, avita_work; it rejects Normal and Intimacy and accepts extra values. Case and legacy alias mappings are not established.
- **Response/action state — observed versus proposed:** G1 currently uses response_only, awaiting_approval, executing, succeeded, failed as its status vocabulary. That vocabulary and its field name are not a locked canonical contract. The locked safety invariant is that planning, approval-ready, pending, or queued work is not succeeded; a success claim requires Core-authoritative executor confirmation. Provider/model is included only when Core reports what actually handled the request. Memory metadata is non-sensitive; private memory content is not returned by default.

### Ownership and route compatibility

- Keep legacy POST /chat routed to Core and preserve upstream body/status compatibility.
- Keep the legacy Bridge endpoints distinct at the Gateway boundary. Their eventual task/schedule/approval effects must be Core-authoritative under WRK-05D; this contract does not invent new Core paths or claim current Bridge routes already delegate.
- Memory is Core-owned. G1 currently has no Gateway memory API. WRK-05C owns the unified memory API design; its method/path/schema must be incorporated after that contract is available. Do not add direct Gateway SQLite access or treat Bridge memory as authoritative.
- request_id duplicate handling, replay window, conflict response and persistence are not implemented by G1. The canonical behavior is subject to WRK-05E’s reliability decision and must be explicitly resolved before non-idempotent route retries are enabled.

## 4. Incompatibilities and compatibility notes

1. **Mode set/state:** G1’s accepted mode set differs from the six locked modes, and its mode switch is session-level. The module-level lock serializes only this Gateway process; it cannot isolate direct Core clients or another Gateway process.
2. **Conversation context:** G1 accepts and echoes conversation_id but does not pass it to Core. It is correlation metadata today, not proof of Core conversation isolation.
3. **Metadata:** client and locale are accepted by G1 but dropped before the Core chat call.
4. **Memory:** audited Core has memory operations, but G1 does not route them. Exact methods, paths, schemas, and status codes are not in this checkout. WRK-05C supplies the future Core-owned contract.
5. **Task/schedule/approval authority:** G1 currently forwards /schedule, /scheduled, and /approve to Bridge. WRK-05D locks Core authority and specifies the target ownership and lifecycle semantics. The existing route delegation/compatibility mapping remains unverified; any retained Bridge route must not create Bridge-owned authoritative state or bypass Core approval verification. See WRK-05D specification in docs/contracts/WRK-05D_CORE_OWNED_TASKS_SCHEDULES_APPROVALS.md.
6. **Approval/execution:** G1 has no approval verification or replay-protection layer. Bridge audit found approval state handling but no scheduler executor after approved_ready. Do not treat approval as execution or claim action completion without Core-authoritative confirmation.
7. **Errors:** /v1/chat uses a normalized Gateway error envelope; legacy /chat and Bridge routes pass through upstream error bodies/statuses. This difference is intentional compatibility behavior in G1, not a uniform envelope across every route.
8. **Android/live integration:** current G1 report says no Android base URL was changed and no live service was started. The historical Android source path instantiates an in-process Kotlin AadhiniCore; repository evidence does not establish an Android client using this Gateway. Loopback defaults and the 8765 collision require a separately approved integration/port check.
9. **Security:** Gateway binds loopback and uses localhost HTTP upstreams, but no Gateway authentication/authorization is implemented. The prior Bridge audit found no distinct authentication check on /approve. This contract does not define a security retrofit; WRK-06 is the security workstream. No live exposure is asserted.

Legacy compatibility means retaining existing response fields and semantics for existing /chat and /health callers and retaining Bridge route identities during transition. It does not grant Bridge authority over Core-owned state.

## 5. Acceptance-test requirements

These are required tests for a later implementation/contract conformance stage; they were not run to produce this document.

| Area | Required acceptance cases |
|---|---|
| Request validation | Valid/minimal requests; missing, empty, non-string, oversized messages; malformed JSON; body size limit; wrong types for IDs and metadata; request ID generated when absent and preserved when supplied. |
| Mode contract | All six canonical mode values; unsupported values rejected; global-default inheritance; changing one conversation override leaves another unchanged; effective mode returned from Core; app restart resets to Normal and does not resume Intimacy. Include concurrent requests and direct Core mode changes where supported by the Core API. |
| Correlation and idempotency | Same request_id duplicate produces the documented same outcome without duplicate effect; same ID with different payload follows an explicit conflict rule; retry after timeout is safe; Core receives conversation/request identity as contracted. |
| Metadata | client and locale are either forwarded unchanged under the canonical contract or explicitly documented as Gateway-only; response does not echo untrusted metadata as authoritative state. |
| Response translation | Provider/model included only when actually reported; memory metadata is non-sensitive; action/status mapping does not report planning, approval-ready, pending, or queued as succeeded; succeeded requires Core confirmation. |
| Error contract | Assert exact status and envelope for each documented validation, timeout, unavailable, invalid-upstream, oversized-upstream, and internal-error case; assert request_id propagation; no secrets, stack traces, raw provider diagnostics. |
| Legacy compatibility | Fixture-based byte/status compatibility for Core /chat and health fields; Bridge compatibility endpoint shapes/statuses; Mobile Agent /brain passthrough if present in the selected integration path. |
| Ownership boundaries | Core is authoritative for memory/task/schedule/approval; Gateway does not access SQLite; Bridge-only planning/approval state cannot mutate or claim Core state; task/approval writes are not retried absent idempotency protection. |
| Transport/integration | Dispatcher mocks remain unit/contract evidence only. Separately approved integration gate should verify exact selected Core/Bridge endpoints, listener ownership, Android client path, timeout/error behavior, and end-to-end response compatibility. Do not start services or perform device/live checks as part of this document task. |

The current G1 suites use an injected mock transport and dispatch calls directly; they do not start an HTTP listener or contact Core/Bridge. Existing suite evidence is not live integration evidence.

## 6. Unresolved technical evidence and decisions

The following items are not claims that locked WRK-03 or WRK-05 decisions are pending. They identify source-level details or technical choices that cannot be established from the available audit evidence and must not be invented as existing behavior.

1. **Core source revision and route schemas:** the exact authoritative Core v3 runtime revision, sanitized request/response schemas, and per-route status codes are not present in this repository.
2. **Identifier propagation:** G1 generates and echoes IDs, but does not forward them to Core. Whether Core currently accepts them and which component canonically generates conversation_id are unresolved technical details.
3. **Wire names and mode migration:** G1 request key is mode and response field is mode. Canonical effective-mode response naming, mode aliases/casing, and compatibility mapping to the six locked values are proposed/unresolved.
4. **Mode persistence implementation:** locked behavior is global default plus per-conversation override and reset to Normal on app reopen. Current storage owner, persistence mechanism, and lifecycle event wiring are not evidenced.
5. **Memory API:** exact Core-owned memory methods, paths, fields, response shapes, and status codes are not present in the Gateway baseline. WRK-05C decisions remain binding; no memory route is proposed here.
6. **Task/schedule/approval routes:** WRK-05D locks Core ownership and supplies target semantics. Exact Core method/path/payload/status contracts and legacy Bridge delegation mapping are not evidenced by current source.
7. **Idempotency implementation detail:** duplicate protection is locked by WRK-05E; exact retention window, payload-conflict response, persisted result replay, and retry boundaries are not present in G1 source.
8. **Action/status wire vocabulary:** G1 vocabulary is observed behavior only. The canonical field name and enum values remain proposed/unresolved.
9. **Error and health detail:** the exact Core and Bridge status/error schemas, upstream diagnostic mappings, and health readiness meanings are not present in the audited repository materials.
10. **Android integration target:** checked-in Android source has an in-process Kotlin Core path. A current Android client using this Gateway is not evidenced.
11. **Additional access controls:** D-04 assigns Android runtime permissions and Core approval verification. Other authentication/authorization protocol details are not defined here; WRK-06 remains the security workstream.
12. **Listener allocation:** the historical audit records a NiRa Core/Bridge 8765 collision. A future live pilot requires an owner-approved port/listener decision; this contract makes none.

## 7. Source evidence and hashes

Hashes below are SHA-256 of the exact files at the stated baseline. The four Gateway/test files and listed repository audit documents were checked against the c818021 commit tree before hashing. Git blob IDs are not SHA-256; these values are file-content SHA-256.

| Repository path at c818021 | Evidence role | SHA-256 |
|---|---|---|
| gateway_server.py | Gateway routes, translation, status handling, transport/listener defaults | 5806B3038F76734091309133DB537336665F952C710CCDC9281914A9F8AE27C6 |
| gateway_contract.py | G1 validation, response mapping, status and error helpers | C1AA504660AA91F180DB7398BE762BBC4863F2676125C1C88A4C7334820EC5C6 |
| tests/test_gateway_server.py | Mocked dispatcher tests | CECC4F84BB083666D0548E710BB308DEFAC46AD5ECE7B966727078D7C53753E0 |
| tests/test_gateway_contract.py | Contract helper tests | 3A410A87485ED64941151C94E94F54CACCF306DEA605D6C62FD8BFBCB0664DA5 |
| archive/P2_GATEWAY_G0_BACKEND_DECISION_AND_CONTRACT_2026-12-24.md | G0 decision and frozen G1 contract | 6EB4D4EE83B608A07273ADB47959C8DDE507C1DCBEEC1E53CBABD0FF30884D89 |
| archive/PHASE1_RUNTIME_INTEGRATION_AUDIT_2026-12-24.md | Audit-recorded Core v3/Bridge route and authority observations | 7839E1ADD84C2D5F2CC0F6397F85737041943FE437E8F9D572C63618FBF443EF |
| archive/PHASE2_P1.2_MEMORY_PROVIDER_AUDIT_2026-12-24.md | Memory ownership, Bridge approval/scheduler and missing-executor observations | C16C3BF52C8C1DC440184847DA16B78332FD04BAD2FB397C22FC3F22DD4C42B3 |
| engineering/DECISIONS.md | Frozen model/engine/adapter/Core principles | 43995A87389D63856F082192B76401FD75572421E96BEE8B5E989A40E56C1920 |
| archive/DECISION_REGISTER.md | Recorded architecture and continuation decisions; WRK-03 D-01–D-04 remain binding | 2CD998810F6A860EECEDB9816868B5BDBDC2368CA43CFB1C1010803A8EE5C9E1 |
| archive/P2_GATEWAY_G1_IMPLEMENTATION_REPORT_2026-12-25.md | G1 implementation scope and mocked/live evidence limits | 433183B19FB378E9012F1508F4F6237C9010A49CD91D4DE43C9A3EBC7BEE198B |
| aadhini-android/src/main/kotlin/ai/aadhini/android/core/AadhiniCore.kt | Current repository Kotlin Core wiring evidence | 6B220D1ABEFB7197F3A95A17352B8CEC33130E40F1DAF182E9797CB989E64131 |
| aadhini-android/src/main/kotlin/ai/aadhini/android/ui/MainActivity.kt | Current repository Android chat path instantiates AadhiniCore | 937C0086B818B86ABC309D09B2E41CE68B2CDE0AD385D64FCF5C5F06823DFB59 |

External audit-recorded source paths (not source files in this repository checkout):
- Core v3: `aadhini_core/app/aadhini_engine_v3.py`
- Bridge v02: historical package `~/downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02`, including `server.py`, `integration_engine.py`, `tasks/scheduler.py`, and approval modules.

No SHA-256 is claimed for those external runtime files because their exact source bytes/revision were not present in the repository baseline. No secrets, .env values, database contents, or private memory were inspected.

## 8. Final documentation status

This is the final documentation-only WRK-05A contract reconciliation. Locked WRK-03 and WRK-05 decisions are recorded as binding; technical evidence gaps and proposed details remain labeled as such. No runtime change, live Core/Bridge integration, or implementation approval is claimed.
