# WRK-05 — Gateway/Core Contract Remediation

**Version:** 0.1  
**Date:** 28 December 2026  
**Status:** SCOPING — contract remediation started; source implementation not yet authorized  
**Coordinator:** Aadhini Organizer (ChatGPT)  
**Repository:** `sivabalaeswar/Aadhini-AI`  
**Engineering baseline:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`  
**Related:** WRK-03 decisions D-01, D-02, D-03; WRK-04 G1/G2; issue #2

---

## 1. Objective

Make the existing Aadhini Gateway/Core API contract faithfully enforce the approved WRK-03 architecture, so the frozen Aadhini OS frontend can integrate through one stable path:

`Aadhini OS UI → Aadhini Gateway → Aadhini Core → Memory / Tasks / AI Providers`

This WRK continues the existing system. It does not restart Aadhini OS, redesign the UI, replace the selected transitional Python Core v3 backend, or absorb NiRa/Newavatar into the Master OS.

## 2. Why this WRK exists

Gateway G1 has a passing mocked test baseline, but source review shows contract/ownership gaps:
- `POST /v1/chat` performs a shared `/mode/switch` then sends only `{"message": ...}` to Core; request/conversation/client/locale context is not forwarded.
- Core's mode API was recorded as session/global in G1 evidence. Conversation-specific isolation is not established.
- Gateway has no unified Memory API facade.
- Gateway forwards `/schedule`, `/approve` and `/scheduled` to Bridge, while WRK-03 D-03 assigns task/schedule/approval authority to Core.
- Gateway error mapping has known defects, including status-only mapping that can discard a more specific safe error code and incorrect mapping of mode-switch failures.
- Existing tests mock upstream calls; they do not prove current device Core/Bridge behavior.

A separate branch, `audit/wrk-04-core-v3-bridge-v02-contracts`, contains a useful **partial** Core/Bridge audit report. It is three commits ahead of the Gateway engineering baseline and has no open PR. It is retained as prior evidence; its report explicitly requires fresh source-level verification. Do not duplicate that report or treat its historical findings as current source proof.

## 3. Confirmed decisions that govern this WRK

### D-01 — Conversation mode

- A global default mode exists.
- Each conversation may have its own mode override.
- A conversation without an override inherits the current global default.
- Updating one conversation's override must not affect any other conversation.
- Mode resolution must be request/conversation-scoped; a shared process-global mode switch is not an acceptable implementation.

### D-02 — Memory

- UI → Gateway → Core → Storage.
- Core owns memory records, scope and policy.
- Provide Global Personal Memory and Conversation Context scopes.
- UI/Gateway must not access Core SQLite directly.
- Memory content is not returned by default; only non-sensitive metadata is exposed unless a documented operation explicitly requests otherwise.
- This WRK defines the API boundary; encryption, authentication and detailed privacy enforcement are coordinated with WRK-06/D-04.

### D-03 — Tasks, schedules and approvals

- Core owns task records, lifecycle, schedule definitions and approval policy.
- Core owns the logical scheduler; Android/cloud adapters provide wake-up/execution mechanisms.
- Sensitive/consequential actions require explicit approval.
- Bridge is advisory/compatibility only; it is not the authoritative task database, schedule owner, approval authority or execution engine.
- A legacy endpoint may remain for compatibility only if it delegates to Core or is clearly non-authoritative/disabled. It must never imply that planning, queueing or approval is execution success.

## 4. Workstreams and scope

### WRK-05.1 — Fresh Core/Bridge source-contract capture

- Capture current Core v3 and Bridge v02 source files with relative paths and SHA-256 hashes.
- Exclude `.env`, secrets, databases, backups, memory data, generated caches and private user content.
- Document exact route methods, paths, request fields, response fields, status codes and state transitions.
- Prove current Core conversation/session/mode behavior and memory API shape.
- Confirm whether Bridge scheduler/approval code still writes to Bridge-owned stores and whether an executor exists.
- Treat the historical audit branch as a guide, not a substitute for current source.

### WRK-05.2 — Conversation/mode contract (D-01)

- Define and implement the request context passed from Gateway to Core: request_id, conversation_id, message, effective mode, client and locale where supported.
- Remove dependence on a shared mutable mode switch for per-conversation behavior.
- Specify global-default inheritance and isolated per-conversation overrides.
- Add tests proving conversation A's mode cannot leak into conversation B, including parallel/interleaved requests and conversations without overrides.

### WRK-05.3 — Unified Memory API (D-02)

- Define versioned Gateway memory operations for list/read metadata, add, forget and pin/unpin as supported by the verified Core.
- Preserve Global Personal Memory and Conversation Context scopes.
- Core is the only owner of persistence and policy; Gateway validates/routes and never opens the database.
- Define safe metadata-only responses and explicit deletion/forget semantics before implementation.
- Do not merge existing SQLite stores or perform migrations in this WRK without a separate approved migration plan.

### WRK-05.4 — Task/schedule/approval authority contract (D-03)

- Define Core-owned task, schedule and approval request/decision APIs.
- Define lifecycle states and status semantics, including awaiting approval versus executing/succeeded/failed.
- Keep Bridge compatibility endpoints separate from `/v1/chat`; any retained Bridge path must be delegated to Core or disabled as non-authoritative.
- Prevent Gateway from treating Bridge-owned `approved_ready`, queued schedule or planning-only output as successful execution.
- Approval identity, one-time use, expiry, replay protection and authorization controls are security work coordinated with WRK-06; no unsafe approval shortcut is permitted.

### WRK-05.5 — Response/error contract reliability

- Ensure safe error serialization preserves the intended stable machine-readable code for each HTTP status.
- Add explicit not-found and validation/upstream failure mappings.
- Distinguish Core validation errors, unavailable upstreams, timeouts and malformed upstream responses without leaking internals.
- Keep legacy `/chat` compatibility response fields stable.
- Add handler/transport tests for content length, malformed JSON, unsupported methods/routes and response-size handling. CORS/Origin/Host/CSRF/auth enforcement belongs to WRK-06.

## 5. Out of scope

- Any Aadhini OS UI/UX, layout, avatar, navigation or frontend redesign.
- Newavatar/NiRa companion visual implementation.
- BIK-E Smart Bike implementation.
- Android permissions UI or client base-URL migration.
- Authentication, authorization, CSRF, Origin/Host policy, approval replay/expiry implementation and encrypted-storage rollout (WRK-06), except that this WRK must not design contracts that bypass them.
- Port changes, server starts/stops, live pilot or continuous background-service setup.
- Database merges, schema migrations, destructive data operations or deleting existing memory/task records.
- APK builds/releases or production deployment.

## 6. Dependencies and blockers

1. WRK-04 fresh G2 runtime inventory is documented in `WRK-04_G2_DEVICE_AUDIT_RESULT_2026-12-28.md`. The runtime audit found no active listeners/processes (expected by the owner's manual service workflow), and a source-level default collision between NiRa Core and Bridge v02 on 8765. Live pilot remains NO-GO.
2. Exact Core v3 current route and persistence semantics still require a redacted, hash-verified source snapshot.
3. Bridge v02 current route/startup behavior has been inspected from device output; deeper imported task/scheduler/approval modules still need verification.
4. WRK-03 D-01 to D-04 are binding. Any proposed deviation must be raised to the Product Owner before implementation.
5. WRK-06 will own the security/Android transport workstream; define a stable contract here without assuming those controls already exist.

## 7. Allowed implementation boundary

Potential source files, only after the contract is confirmed:
- `gateway_server.py`
- `gateway_contract.py`
- `tests/test_gateway_server.py`
- `tests/test_gateway_contract.py`
- narrowly scoped Core v3 route/context/memory/task modules identified by fresh source inspection.

Do not modify Kotlin modules, Android app UI, Newavatar, databases, secrets or runtime environment files as part of this initial scoping phase.

Implementation must use a dedicated engineering branch based on the verified latest Gateway baseline. One active writer per file. No direct writes to the engineering baseline branch.

## 8. Verification and acceptance criteria

- [ ] Current Core/Bridge route/source inventory and SHA-256 manifest reviewed.
- [ ] Versioned contract document covers chat context, mode resolution, memory, task/schedule/approval and safe errors.
- [ ] D-01 tests prove independent conversation overrides and dynamic global-default inheritance.
- [ ] D-02 tests prove Core-only persistence boundary and both memory scopes without exposing content by default.
- [ ] D-03 tests prove Core authority and Bridge non-authoritative compatibility semantics.
- [ ] Legacy `/chat` and `/health` compatibility tests pass.
- [ ] Unit/contract/handler tests pass in GitHub Actions with raw evidence.
- [ ] No service start, port change, DB migration, secret edit, UI edit or APK build occurs during contract scoping.
- [ ] Independent review findings are resolved or explicitly accepted.
- [ ] Live integration remains blocked until WRK-06 security/transport and a separate approved integration pilot gate pass.

## 9. Immediate next action

Collect the **current Core v3 source route map** from Termux, read-only. Include line-numbered route declarations and the relevant handler bodies for:
- health;
- chat;
- mode switch or mode resolution;
- memory list/add/forget/pin;
- any conversation/session persistence;
- authentication/approval hooks if present.

Do not print environment variables or open `.env`/database files. After source review, define the exact Core adapter contract before touching application source.

## 10. Current decision

**WRK-05 is opened in SCOPING.** The task is active as contract capture and design work. No production code, runtime configuration, database, service, APK or UI has been changed by this scope document.
