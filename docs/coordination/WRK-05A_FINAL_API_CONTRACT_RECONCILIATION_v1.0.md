# WRK-05A — Final API Contract Reconciliation Addendum v1.0

**Status:** Organizer reconciliation artifact; Product Owner policy decisions incorporated. Exact runtime route/schema conformance remains evidence-gated. Documentation-only; no runtime implementation authorization.
**Date:** 28 December 2026
**Canonical policy baseline:** [WRK-05 Canonical Contract Baseline v1.0](WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md)
**Existing source contract:** [WRK-05A Gateway/Core API Contract Reconciliation](../contracts/WRK-05A_GATEWAY_CORE_API_CONTRACT.md)
**Engineering evidence baseline:** `engineering/aadhini-gateway-v1` @ `c8180219c06ac41158e17f4b9d681e45fd4ec25d`

## 1. Purpose

This addendum reconciles the previously reviewed WRK-05A route and error audit with the Product Owner-approved WRK-05 Canonical Contract Baseline v1.0. It supersedes conflicting *target-policy statements* in the earlier WRK-05A document, but does not erase its observations of existing G1 behaviour.

The distinction is mandatory:
- **Observed** = verified in the G1 Gateway source or a cited audit.
- **Approved target** = Product Owner decision recorded in canonical baseline v1.0.
- **Unresolved** = exact route, schema, status behaviour or runtime capability cannot be established from available source.
- **Not authorized** = runtime change, migration, live test, deployment or merge.

No current Core v3 / Bridge v02 runtime route is invented by this addendum.

## 2. Authority and route ownership

| Layer | Contract responsibility | Must not do |
|---|---|---|
| Android frontend | Generate a unique `request_id` for each logical request; reuse it for retries; supply conversation identity; handle Android runtime permissions; present Core outcomes. | Treat Gateway echo as proof of Core persistence; embed API keys in APK; claim success without Core-authoritative result. |
| Gateway | Stateless request validation, safe correlation, compatibility translation, routing and deadline propagation. | Own SQLite, memory/task/approval policy, authoritative idempotency records, approval verification or capability execution. |
| Aadhini Core | Resolve global/per-conversation modes; own memory scopes and retention; own task/schedule/approval records and policy; verify approvals; own durable mutation idempotency and authoritative outcomes. | Accept duplicate side effects or allow Bridge to supersede Core authority. |
| AI Bridge | Advisory/legacy compatibility only. | Become authoritative task/schedule/approval storage, scheduler, approval verifier or execution authority. |
| Android/cloud adapters | Supported notification/wake-up/execution adapters under Core policy; Android runtime permission checks. | Treat wake-up, notification, dispatch acknowledgement or approval-ready as execution success. |

## 3. Canonical API surface and observed routes

### 3.1 New Android client

**Approved:** New Android app uses canonical `/v1/*` APIs only.

**Observed:** G1 currently implements `POST /v1/chat` and `GET /health`; the historical Android source inspected in the G1 evidence baseline uses an in-process Kotlin Core path. A current Android-to-Gateway production path is not proven.

**Unresolved:** The complete future `/v1/*` route inventory and exact Core route names/methods/payloads. In particular, do not infer or publish memory, task, schedule, approval, mode-switch or idempotency-status route names until source-backed Core contracts and approved API design are available.

### 3.2 Legacy compatibility

Existing route identities may remain temporarily:
- `POST /chat`
- `POST /discuss`
- `POST /schedule`
- `POST /approve`
- `GET /scheduled`

They must not bypass Core authority, security, validation or idempotency. Legacy task/schedule/approval requests must delegate to Core or be rejected/disabled truthfully; Bridge cannot own the authoritative effect. Legacy removal requires a separate deprecation decision.

Existing G1 behaviour remains documented as observation, not target permission:
- `/chat` currently forwards to Core.
- `/discuss`, `/schedule`, `/approve`, and `/scheduled` currently forward to Bridge.
- Exact historical caller fixtures and response compatibility requirements must be captured before changing legacy behaviour.

## 4. Canonical request identity and idempotency

### 4.1 Request identity

1. Android generates `request_id` before sending each logical request.
2. The same ID is reused for all retries of that logical request.
3. For authoritative mutations, the ID is both correlation ID and idempotency key.
4. Gateway forwards the supplied ID unchanged and has no authoritative idempotency store.
5. Gateway attempts to extract the ID before parsing/validation where possible.
6. If no usable ID is available, Gateway generates a temporary diagnostic correlation ID.
7. Every error response includes a correlation ID. A temporary diagnostic ID is not an authoritative mutation idempotency key unless safely bound to a valid logical request.

### 4.2 Core idempotency

- Core stores durable idempotency records for authoritative mutations, including task creation, schedule changes, approval decisions and memory writes.
- Ordinary read/chat requests use the ID for correlation only unless they cause a side effect.
- Same ID + same canonical payload returns the previous outcome without repeating side effects.
- Same ID + different payload is rejected with HTTP 409 and `idempotency_conflict`.
- Completed mutation records are retained for 30 days.
- Pending task/approval records do not expire while the operation remains pending.
- Key namespace, canonical payload representation/hash and persistence schema must be specified from implementation evidence. These internal details must not weaken the approved replay/conflict behaviour.

## 5. Conversation mode API semantics

### 5.1 Canonical tokens

Only these six tokens are canonical in new APIs and database records:

| Display | Token |
|---|---|
| Normal | `normal` |
| Work | `work` |
| Task | `task` |
| Emotional | `emotional` |
| Guardian | `guardian` |
| Intimacy | `intimacy` |

Gateway-only legacy compatibility:
- `companion` → `normal`
- `bike`, `tv_kids`, `tv_entertainment`, `tv_work`, `avita_work` → environment/context metadata, not modes.

### 5.2 Stored override versus per-request mode

- Global default initially `normal`.
- Each conversation has an independent sticky override; unset conversations inherit the current global default.
- Only an explicit mode-switch action changes the stored conversation override.
- A `mode` field in an ordinary chat request must not itself change the stored override.
- Global-default changes affect only conversations without overrides.
- The effective mode is resolved by Core, not inferred or persisted by Gateway.
- Intimacy cannot be the global default and can be activated only by explicit user-initiated in-app action. Background, scheduler, notification, boot and classifier-triggered activation are prohibited.
- App fully closed/reopened resets active mode to `normal`; Intimacy must not auto-resume.
- Intimacy history remains isolated in a separate encrypted vault. Other modes cannot read raw Intimacy history. Abstracted, non-verbatim identity traits require explicit approval before promotion to main character identity.

**Wire gap:** The existing G1 `POST /v1/chat` accepts `mode` and currently invokes Core `/mode/switch` before chat. That behaviour conflicts with the approved target and must be changed in a later authorized implementation. The exact explicit mode-switch route/action and atomic mode-aware chat transport are not named here because the Core source contract does not establish them.

### 5.3 Atomicity

An explicit mode switch plus its associated chat is one logical atomic operation:
- both succeed or the logical operation fails;
- if chat fails, Core rolls back the mode update;
- the same `request_id` covers the logical operation and retries;
- Core owns transaction and idempotency;
- Gateway does not implement database rollback;
- retries must not duplicate the mode change or message.

## 6. Memory, task, schedule and approval API boundaries

### Memory
- Core owns memory read/write, scope enforcement, retention, promotion, encryption and deletion.
- Logical scopes: Global Personal Memory, Conversation Context/permanent chat history, mode-scoped memory and approved NiRa Character Identity traits.
- General/Normal temporary memory expires from retrieval after 7 days but is not automatically deleted; chat history remains permanent by default.
- Intimacy data is permanent and separately encrypted; ordinary cleanup cannot touch it. Intimacy deletion needs separate explicit confirmation.
- Cleanup is select → preview exact targets/counts/estimated bytes → explicit confirmation. No auto-delete.
- Exact memory routes and schemas proposed in WRK-05C remain unverified against current Core source; do not invent them.

### Tasks, schedules and approvals
- Core is sole authority for records, lifecycle, policy and approval verification.
- Approval-pending, approved-ready, queued, wake-up and dispatch acknowledgement are not execution success.
- Android checks runtime permissions and reports correlated adapter results; Core records authoritative outcomes.
- Exact Core routes, request/response fields, lifecycle enum strings, approval actor proof/expiry/one-time consumption/replay protocol and adapter transport remain source/evidence gates.
- Bridge legacy route compatibility cannot create or verify authoritative state.

## 7. Canonical error contract

### 7.1 Versioned error envelope

All canonical `/v1/*` errors use:

```json
{
  "ok": false,
  "request_id": "same-request-id",
  "error": {
    "code": "core_unavailable",
    "message": "Aadhini Core is temporarily unavailable.",
    "retryable": true
  }
}
```

The `request_id` value is the original ID where safely available, otherwise the temporary diagnostic correlation ID.

### 7.2 Approved baseline status mapping

| HTTP | Stable code | Meaning |
|---:|---|---|
| 400 | `invalid_request` | Invalid request/schema, including unsupported canonical mode |
| 401 | `authentication_failed` | Authentication failed |
| 403 | `permission_denied` | Permission denied |
| 404 | `resource_not_found` | Resource not found |
| 409 | `idempotency_conflict` | Same ID reused with different payload |
| 429 | `rate_limited` | Rate limit exceeded |
| 500 | `internal_error` | Unexpected internal error |
| 503 | `core_unavailable` | Core unavailable/connection refusal where distinguishable |
| 504 | `upstream_timeout` | Upstream deadline/timeout |

These baseline values must not be silently renamed. The complete error catalogue and precise mapping for additional upstream/legacy edge cases remain open for evidence-based clarification. `retryable` reflects the approved retry policy, not just the HTTP status.

### 7.3 Existing G1 incompatibility

G1 currently emits a different envelope (`status: failed`, status-derived codes), and uses 413/422/502 mappings. Its transport currently conflates connection refusal and timeout in some paths. Those are observed implementation facts, not the approved target contract.

For the canonical `/v1/*` interface:
- request/body size and schema failures map to 400/`invalid_request` under the approved baseline;
- unsupported mode maps to 400/`invalid_request`;
- Core unavailable maps to 503/`core_unavailable`;
- actual upstream timeout maps to 504/`upstream_timeout`;
- same-ID/different-payload maps to 409/`idempotency_conflict`.

Legacy routes retain required caller-compatible response shapes during transition, but cannot bypass the approved authority, security, validation and idempotency policies. Any legacy status/envelope exceptions must be documented per actual fixture; no blanket pass-through can override Core policy.

## 8. Retry and deadline

- Overall end-to-end deadline: 60 seconds for the logical request, including lock wait and all upstream hops.
- Maximum automatic network retry attempts: 2 retry attempts; document total attempts separately in implementation telemetry.
- Retry only explicitly classified transient network/connection failures.
- Do not retry validation, authentication or permission failures.
- Mutation retries use the same `request_id`.
- Do not retry a mutation until Core durable idempotency is implemented and tested.
- Pass remaining deadline budget across hops; do not reset per hop.
- Core unavailability returns an honest error, never fabricated success.
- Unknown outcomes are recovered by querying/replaying with the same request ID under Core idempotency rules.

## 9. Security constraints relevant to API

- Android-to-Gateway local access requires client authentication; loopback binding alone is insufficient.
- Core verifies approval actor/identity, expiry, one-time consumption and replay protection.
- Sensitive Core storage is encrypted at rest; key protection uses Android Keystore or an appropriate verified secure key-management mechanism.
- No API keys hardcoded in APK.
- Logs contain metadata only; no conversation text, private memory, passwords, API keys or sensitive action payloads.
- Production readiness cannot be claimed until target-device/runtime encryption, key lifecycle, client authentication and approval controls are verified under WRK-06.

## 10. Acceptance and evidence matrix

| Area | Required evidence/test | Current status |
|---|---|---|
| Exact Gateway/Core route schemas | Sanitized source-backed method/path/request/response/status matrix | Pending; Core v3 runtime source not in repo baseline |
| Android client path | Source proof of Gateway base URL, ID generation, timeout and actual request flow | Pending; checked-in G1-era path showed in-process Kotlin Core |
| Modes | All six tokens, sticky independent overrides, ordinary chat mode does not mutate override, Intimacy activation restrictions and app reopen reset | Policy approved; implementation/test pending |
| Atomic mode-aware chat | Core transaction and rollback test; same-ID replay test | Pending |
| Memory | Scope isolation, 7-day expiry, permanent history, cleanup confirmation, Intimacy vault isolation and migration of both chat messages and memory items | Policy approved; source/schema evidence pending |
| Idempotency | Same-ID/same-payload replay, same-ID/different-payload 409, 30-day completed retention, pending operation protection | Policy approved; implementation/test pending |
| Retry/deadline | 60-second end-to-end deadline, max 2 retry attempts, retry classification, same-ID mutation retry | Policy approved; implementation/test pending |
| Errors | Exact status/envelope/code/retryable tests including malformed JSON correlation ID, 503 refusal and 504 timeout | Policy approved; implementation/test pending |
| Task/schedule/approval | Core authority, actor binding, expiry/consumption/replay, adapter result and no fake success | Policy approved; Core API/evidence pending |
| Security | Authenticated local client, encryption/key lifecycle, approval controls, API key handling and metadata-only logs | WRK-06 verification pending |
| Legacy compatibility | Captured real caller fixtures and delegation to Core without Bridge authority | Pending |
| Test tiers | Mocked, ephemeral local HTTP, disposable-copy migration, separately approved physical-device pilot | Not run by this documentation addendum |

## 11. Source and revision gaps

The existing WRK-05A source contract identifies Gateway files and audit evidence at commit `c818021`. It does not include the exact current Core v3 or Bridge v02 runtime source bytes. Therefore:
1. no hashes are claimed for Core v3/Bridge v02;
2. no exact memory/task/schedule/approval Core route is asserted;
3. no live Core/Bridge/Android integration is claimed;
4. no service, port or database was inspected or changed in this documentation stage.

Before engineering freeze, capture the current Core v3 and Bridge v02 source paths/revisions and SHA-256 hashes without inspecting secrets, DB contents or private memory. Verify the actual Android client path and selected transport. Then reconcile exact schemas and run approved test tiers.

## 12. Status and non-authorization

**WRK-05A policy reconciliation:** completed against canonical baseline v1.0 at documentation level.

**Still pending:** source-backed route/schema verification, caller fixtures, Android transport evidence, Core idempotency/atomicity implementation, WRK-06 security verification, and test execution.

This addendum authorizes no runtime source changes, DB migration, deletion, port allocation, Termux service start, APK build, UI changes, live integration, merge or deployment. Existing UI remains frozen. Termux services remain manually started only for a named approved test and shut down immediately afterward.

**Next gate:** independent review of this addendum against the canonical baseline and source evidence; only after acceptance should WRK-05B/05C/05D/05E/05F be reconciled to the same baseline.
