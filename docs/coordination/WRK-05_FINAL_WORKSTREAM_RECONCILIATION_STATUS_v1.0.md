# WRK-05 — Final Workstream Reconciliation & Next-Stage Status v1.0

**Date:** 28 December 2026
**Coordinator:** Aadhini Organizer
**Product Owner:** SivA
**Branch:** `coordination/wrk-05-contract-remediation`
**Status:** All six workstream policy/design reconciliations completed; engineering evidence and implementation gates remain open.

## 1. Executive status

- Product Owner's 13 contract decisions: **13/13 approved**.
- Canonical policy baseline v1.0: recorded and verified.
- WRK-05A through WRK-05F: each has a final Organizer reconciliation artifact.
- Cross-workstream contradictions found in agent proposals have been resolved in the reconciliation artifacts.
- No runtime source, database, port, Termux service, Android UI, APK, deployment or live integration was changed.
- No new tests are claimed as run.

This means the **contract/design reconciliation stage is complete**. It does not mean Aadhini Gateway/Core integration is implemented or production-ready.

## 2. Final reconciliation documents

| Workstream | Final artifact | Final status |
|---|---|---|
| 05A — Gateway/Core API | [WRK-05A Final API Contract Reconciliation v1.0](WRK-05A_FINAL_API_CONTRACT_RECONCILIATION_v1.0.md) | Policy + target API reconciled; current Core schemas/source proof pending |
| 05B — Conversation modes | [WRK-05B Final Mode Isolation Reconciliation v1.0](WRK-05B_FINAL_MODE_ISOLATION_RECONCILIATION_v1.0.md) | Policy/design complete; source/schema/device proof pending |
| 05C — Unified memory | [WRK-05C Final Memory & Storage Reconciliation v1.0](WRK-05C_FINAL_MEMORY_STORAGE_RECONCILIATION_v1.0.md) | Policy + target API complete; DB/encryption/key proof pending |
| 05D — Tasks/schedules/approvals | [WRK-05D Final Task/Schedule/Approval Contract v1.0](WRK-05D_FINAL_TASK_SCHEDULE_APPROVAL_CONTRACT_v1.0.md) | Target API/lifecycle/approval decisions complete; Core/adapter proof pending |
| 05E — Reliability | [WRK-05E Final Reliability Contract v1.0](WRK-05E_FINAL_RELIABILITY_CONTRACT_v1.0.md) | ID, idempotency, error, retry and deadline policy complete; implementation/tests pending |
| 05F — Verification | [WRK-05F Final Integration Verification Plan v1.0](WRK-05F_FINAL_INTEGRATION_VERIFICATION_PLAN_v1.0.md) | Four-tier test plan final; execution pending |

Canonical baseline: [WRK-05 Canonical Contract Baseline v1.0](WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md).

## 3. Decisions finalised in Organizer reconciliation

In addition to the 13 explicit Product Owner decisions, the following technical defaults have now been selected to remove the remaining design-level ambiguity:

1. Ordinary chat `mode` is a one-turn hint only. Persistent conversation mode changes only through explicit mode-switch action.
2. Android generates/retains stable `conversation_id`; canonical `/v1/chat` requires it; Gateway forwards it unchanged. Legacy `/chat` uses a separate legacy slot.
3. Standard and Intimacy conversations have immutable vault scopes. Switching vaults creates/opens a separate conversation; no cross-vault history conversion.
4. Use two separately encrypted stores: main Core store and separate Intimacy vault with a distinct key. SQLCipher is preferred but target runtime support must be verified; no plaintext production fallback.
5. Adopt target memory/storage routes from WRK-05C and target task/schedule/approval routes from WRK-05D. These are target designs, not proof they exist today.
6. Task/schedule/approval API names, lifecycle, 10-minute default approval lifetime, actor binding and one-time consumption are fixed in WRK-05D.
7. Request IDs are high-entropy unique Android-generated identifiers; Core idempotency namespace is unique per Core installation and bound to operation, authenticated principal, target and canonical payload.
8. Use deterministic canonical JSON payload hashing; same-ID/same-payload replays; same-ID/different operation/principal/payload returns HTTP 409 `idempotency_conflict`.
9. Maximum two retry attempts after the initial request (three total), only for transient connection/network failures and within the 60-second end-to-end deadline.
10. Android HTTP read timeout target is at least 65 seconds so the 60-second Gateway deadline can return a controlled response.
11. Schedule timezone is explicit IANA TZID; Core reevaluates approval policy at each due occurrence.
12. Core records `succeeded` only after a correlated Android execution result; unknown outcomes remain unknown, never success.

These Organizer selections are target contract choices under the user's explicit authorization. They are not claims that code, schemas or target devices currently support them.

## 4. Cross-workstream conflicts resolved

- WRK-05B's sticky update from ordinary chat `mode` field is replaced by one-turn hint semantics; explicit switch changes sticky override.
- WRK-05B's mandatory Core-restart reset is removed as a Product Owner requirement; app full close/reopen resets Normal.
- WRK-05B migration now covers both conversation messages and `memory_items`.
- WRK-05C's proposed six mode enum is aligned to the six canonical tokens and legacy aliases.
- WRK-05C separate Intimacy vault is adopted as target physical boundary; actual SQLCipher/Keystore support remains unverified.
- WRK-05D task/schedule/approval authority remains Core; Bridge approval-ready/planning state can never imply execution.
- WRK-05E's 409 conflict, 30-day retention, 60-second deadline, two retries, 503 connection refusal and 504 timeout are now fixed.
- WRK-05F tests are updated to these policies, remove false Core-restart acceptance condition and include memory-item scope migration.

## 5. Current blockers — evidence, not undecided policy

| ID | Evidence needed | Gate |
|---|---|---|
| E-01 | Exact current Termux Core v3 and Bridge v02 source paths/revisions/SHA-256, sanitized only | WRK-05.1 |
| E-02 | Read-only Core DB paths/schema/WAL/encryption/row counts/integrity; no private memory content | WRK-05C migration |
| E-03 | Actual Android client path, Gateway base URL, request ID creation and network timeout from source | WRK-05A/05F |
| E-04 | Authenticated local caller, Origin/Host/CSRF, approval identity/expiry/replay, encrypted DB and secure key lifecycle | WRK-06 |
| E-05 | Implementation of Core mode isolation, unified memory, task ownership, idempotency, deadline/retry and atomic mode-aware chat | Implementation work packages |
| E-06 | Tier 1/2/3 test execution and evidence | WRK-05F |
| E-07 | Separately approved manual Termux + Motorola live pilot and teardown evidence | WRK-05F Tier 4 |

No item above requires another Product Owner policy clarification at this stage. They require code/source/device evidence and controlled implementation.

## 6. What remains prohibited until its own gate

This reconciliation does not itself perform or authorize:
- replacing runtime Gateway/Core/Bridge source;
- database DDL or migration on live databases;
- deleting old databases or user memory;
- changing port allocation;
- starting Termux services outside a named test;
- APK build/install or UI changes;
- live device test, deployment or production rollout;
- merging the coordination branch into engineering/main.

The next implementation work packages must be separately scoped, single-writer and tested. Any real-data migration or deletion continues to require a separate explicit confirmation after preview and verified backup.

## 7. Next stage

**Next stage: WRK-06 Security & Transport Implementation Planning + WRK-05.1 Source Evidence Capture.**

Execution order:
1. Capture sanitized Core v3/Bridge v02 source manifests and hashes, no secrets or DB/private memory.
2. Verify actual Android client/transport path.
3. Complete WRK-06 threat model and security acceptance criteria.
4. Prepare isolated implementation work packages for Core contracts and Gateway compatibility, one writer per file.
5. Run Tier 1–3 tests.
6. Request a separate go/no-go before Tier 4 live Motorola/Termux pilot.

**Organizer final status:** WRK-05 contract/design reconciliation COMPLETE. Engineering implementation, security verification and integration are the next stage; they are not yet complete.


## 8. Opened next-stage tracking issues

After the WRK-05 reconciliation pack was verified, the next stage was opened:

- [WRK-05.1 #11 — Core v3 & Bridge v02 Source Evidence Capture](https://github.com/sivabalaeswar/Aadhini-AI/issues/11). Read-only source path/size/timestamp/SHA-256 manifest; no service start, secrets, database contents or private-memory inspection.
- [WRK-06 #12 — Security, Authentication & Android Transport Hardening](https://github.com/sivabalaeswar/Aadhini-AI/issues/12). Threat model, local client authentication, Origin/Host/CSRF/CORS, approval actor/expiry/replay, encryption/key lifecycle and Android transport.

Both issues are open. Their opening does not authorize runtime edits, database migration/deletion, port allocation, APK rollout, live pilot or deployment.


## 9. Next-stage artifacts published

- [WRK-05.1 Initial Termux Core/Bridge source identity manifest](WRK-05_1_TERMUX_CORE_BRIDGE_SOURCE_IDENTITY_MANIFEST_2026-12-28.md) — preserves the previously recorded Core v3 hash and four Bridge v02 source hashes. It is intentionally marked **partial** because fresh per-file size/mtime/hash capture and `tasks/task_engine.py` hash are still required.
- [WRK-06 Security & Android Transport Design v0.1](WRK-06_SECURITY_TRANSPORT_DESIGN_v0.1.md) — selected design for Android Keystore-backed P-256 client signing, local Gateway request verification, Host/Origin/CSRF/CORS protections, approval replay controls, encrypted main/Intimacy stores, secret handling and acceptance tests.

The WRK-06 design references the official Android Keystore P-256 signing example and current SQLCipher Android compatibility material. Those sources support platform feasibility only; the actual Termux Python Core/key-broker integration remains unverified.

**Next executable action:** fresh read-only source metadata/hash capture on the user's Termux device. No server/service start is needed.


## 10. WRK-05.1 source identity capture — complete

User supplied fresh read-only `stat` and `sha256sum` output for all six required Termux source files on 28 December 2026. All six paths exist. The five previously recorded hashes match; `tasks/task_engine.py` now has its first recorded SHA-256. File sizes and modification timestamps are recorded in the [updated source identity manifest](WRK-05_1_TERMUX_CORE_BRIDGE_SOURCE_IDENTITY_MANIFEST_2026-12-28.md).

The source identity capture issue #11 is therefore complete and may be closed. This closes only the path/size/mtime/hash capture deliverable; it does not close source-contract review, database/schema audit, security verification or authorize runtime changes. No services were started and no source/database files were modified during capture.
