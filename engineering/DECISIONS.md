# Frozen Decisions

- Models represent knowledge.
- Engines transform knowledge.
- Adapters translate.
- Decision decides WHAT.
- Execution decides HOW.
- Everything outside the Core is replaceable.
- Everything inside the Core is stable.
- Small interfaces.
- Clear responsibilities.
- Open for extension.
- Closed for modification.

## Locked architecture decisions — WRK-03 (canonical anchors)

These four decisions are the cross-workstream architecture anchors. They were previously referenced as D-01 through D-04 by the WRK-05 work packets. This file now records their canonical wording so new work can link to one durable source instead of referring to a missing `WRK-03_Architecture_Decision_Register_v1.0.md` path.

### D-01 — Conversation mode isolation

- One global default mode exists; a conversation without an explicit override inherits the current default.
- Each conversation may have an independent persistent mode override. Changing one override never changes another conversation or the global default.
- Ordinary chat `mode` metadata is a one-turn hint only; persistent mode changes require the explicit mode-switch operation.
- The six canonical modes and lifecycle/security constraints are specified in the WRK-05 Canonical Contract Baseline and WRK-05B final reconciliation. In particular, Intimacy must not be activated by background/classifier triggers and must not auto-resume after the Android app is fully closed and reopened.

### D-02 — Core-owned unified Memory API

- Memory operations flow through Android UI → Gateway → Aadhini Core → storage.
- Core is the sole authority for memory policy, scope, retention, promotion, encryption, retrieval and deletion. UI and Gateway do not access SQLite or own canonical memory records.
- Conversation history and memory records are distinct data classes; expiry of temporary memory must not delete its source conversation history.
- Mode scopes, separate Intimacy protection, explicit cross-scope promotion and user-confirmed cleanup follow the WRK-05C final reconciliation. Physical storage layout and encryption interoperability remain subject to WRK-06 evidence.

### D-03 — Core-owned tasks, schedules and approvals

- Aadhini Core is the sole authority for task records, task lifecycle, schedule definitions, approval policy/verification, and authoritative operation outcomes.
- Gateway validates, translates and routes; it does not keep authoritative task/schedule/approval state.
- AI Bridge is advisory/legacy compatibility only. A Bridge `approved_ready`, queued, planned or approval-pending state is never proof of execution success.
- Android retains OS runtime-permission responsibility and provides supported notification/wake-up/execution adapters; Core must correlate adapter results before marking an operation succeeded.

### D-04 — Runtime permissions, approval authority and protected audit/storage

- Android owns Android OS runtime permission prompts and device-level consent.
- Core owns application-level approval authority: actor identity, operation/parameter binding, expiry, one-time atomic consumption, current policy and replay/idempotency verification.
- Sensitive Core storage must be encrypted at rest, with protected key custody and a separately isolated Intimacy vault/key. No plaintext fallback is permitted. Actual Android Keystore/SQLCipher and cross-runtime support must be proven before production use.
- Audit records are metadata-only; conversation text, credentials, provider keys, private memory contents and action payloads must not be written to ordinary logs.

## Decision authority and evidence

- The four decisions above are architecture anchors, not proof that current Gateway/Core/Android code implements them.
- The current approved WRK-05 policy detail is in `docs/coordination/WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md` and its WRK-05A–05F reconciliation reports on the `coordination/wrk-05-contract-remediation` / `coordination/wrk-05-source-gap-audit` evidence branches. Those documents remain design evidence until integrated into `main` and implemented/tested.
- Source audit dated 29 December 2026 (`WRK-05_SOURCE_CONFORMANCE_AND_FINAL_GATE_2026-12-29.md`) explicitly found implementation gaps in the inspected Core v3, Bridge v02 and G1 Gateway paths. Do not mark implementation complete from these decisions alone.
- Any change to a locked decision requires an explicit Product Owner decision and a new dated record; implementation agents may not silently reinterpret it.
