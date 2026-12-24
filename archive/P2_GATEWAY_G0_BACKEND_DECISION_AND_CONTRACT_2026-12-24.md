# Aadhini OS — P2 Gateway G0 Backend Decision & API Contract Freeze
Date: 2026-12-24
Status: G0 DECISION RECORDED; contract baseline frozen for G1 mocked tests. No runtime/source/database/client/port changes.

## 1. Approved backend decision
The project owner selected **Aadhini Core v3 Python** as the initial transitional backend behind the compatibility-first Aadhini Gateway.

This is a transitional deployment decision, not a change to canonical ownership:
- Aadhini OS remains the Master System.
- Aadhini Core remains the Master Intelligence and governance boundary.
- NiRa remains the companion/UI/persona and 3D presence layer.
- Python is the initial runtime backend because the audited Aadhini Core v3 already provides a Termux Python + SQLite + Gemini chat/memory implementation.
- The Kotlin Core prototype remains part of the project and is not rejected; its inspected Android chat path was not yet wired to AadhiniCoreClient.

## 2. Backend adapter boundary
Gateway will call Aadhini Core v3 through a narrow internal adapter. Gateway must not access SQLite directly, merge memory stores, or bypass Core policy. The adapter must report provider/model only when the backend response proves which provider/model actually handled the request.

The current Aadhini Core v3 backend is a transitional choice. It does not imply that Universal Memory v2 cloud replication, ChatGPT sync, full capability execution, or production security are implemented.

## 3. Frozen G1 versioned chat contract

### POST /v1/chat — request
- request_id: optional string; if absent, Gateway generates one. It is a correlation/idempotency identifier, not proof that a request was safely executed exactly once.
- conversation_id: optional string; preserved when supplied, otherwise Gateway may issue one.
- message: required non-empty string; enforce configured maximum body/message size.
- mode: optional string; accept only modes explicitly supported by the selected backend/contract. Do not silently remap unknown values.
- client: optional string identifying the caller (e.g. nira_android or newavatar).
- locale: optional language/locale hint.

### POST /v1/chat — response
- request_id and conversation_id: correlation identifiers.
- status: one of response_only, awaiting_approval, executing, succeeded, failed.
- reply: user-facing text when available.
- mode: effective mode only when known.
- provider and model: include only when actually reported by the selected backend; never infer from configured preferences or router metadata.
- memory: optional non-sensitive metadata only; do not return private memory content by default.
- action: optional structured action/approval state. A plan or approval-ready record is not execution success.
- error: safe machine-readable code and user-safe message on failure; never expose keys, environment values, stack traces or raw provider errors.

### GET /health
Return service identity, API version and readiness state. Do not disclose secrets, environment variables, filesystem paths or raw provider diagnostics.

## 4. Legacy compatibility contract
- Existing POST /chat callers continue to receive the response fields and semantics they currently consume, especially data.reply.
- Existing /health checks remain compatible for current Android wrappers.
- Mobile Agent /brain continues forwarding the selected Core response unchanged until separately migrated and tested.
- Bridge /discuss, /schedule, /scheduled and /approve remain distinct compatibility endpoints; they are not silently redirected to /v1/chat.
- Do not translate planning_only, approval_ready, pending approval, or a queued schedule into succeeded.

## 5. Error and validation baseline for G1
- malformed JSON -> safe 400 response.
- missing/empty message -> safe 400 response.
- unsupported mode -> safe 422 response (or a documented compatible validation error if backend constraints require it).
- oversized request -> safe 413 response.
- upstream timeout -> safe 504 response.
- upstream unavailable/provider failure -> safe 502/503 response.
- unexpected internal error -> safe 500 response with opaque correlation id; no sensitive diagnostics in client response.
- Preserve legacy endpoint error behavior where changing it would break existing callers; versioned errors must not leak implementation details.

## 6. G0/G1 acceptance gates
G0 is complete when backend choice and this contract baseline are recorded, linked from the master index, and the design documents consistently identify Python as selected.
G1 may begin with mocked upstreams only:
1. Validate schema and response serialization.
2. Test each status and safe error mapping.
3. Assert legacy /chat and /health response compatibility from fixtures based on audited current contracts.
4. Assert Mobile Agent passthrough is unchanged.
5. Assert Bridge endpoints remain separate and no planning/approval state is reported as completed execution.
6. Assert provider/model fields are omitted when unknown.
7. No service start, socket bind, port allocation, Android edit, database access/migration or real provider call in G1.

## 7. Deferred gates / explicit non-actions
- G2 requires a fresh consolidated Termux listener/startup check before choosing a Gateway port.
- Existing NiRa Core and Bridge 8765 collision remains unresolved; no port changes now.
- No code, DB schema/data, memory stores, secrets, Android clients, APKs or running services were changed by this G0 decision.
- No cloud storage or bidirectional ChatGPT sync implementation is claimed.
- No general Android executor or scheduler executor is claimed.

## 8. Evidence and confidence
Backend selection is an explicit owner decision. Backend capabilities and integration gaps are based on the Phase 1 and P1.2 source audits. This document records a design/API contract baseline; it is not evidence of a running Gateway or end-to-end device integration.
