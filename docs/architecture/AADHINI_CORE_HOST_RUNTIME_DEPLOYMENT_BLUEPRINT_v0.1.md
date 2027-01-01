# Aadhini Core Host Runtime & Deployment Blueprint v0.1

**Status:** Draft architecture/operations blueprint under PR #31.  
**Date:** 1 January 2027  
**Target:** Initial ThinkPad E495 Central Host, with later migration to a mini-PC/server.  
**Authority:** Subordinate to mainline D-01–D-04, WRK-05 contracts and WRK-06 security design. This document is not a production deployment authorization and does not claim current Windows-host compatibility.

## 1. Objective

Define how Aadhini Core, Gateway, Windows Agent, session worker, storage, and supporting services should be packaged, started, supervised, stopped, recovered, backed up, and migrated without changing the existing authority boundaries.

The design must:
- Preserve one canonical Core authority for memory, identity, policy, tasks, schedules, approvals and authoritative outcomes.
- Keep Gateway stateless and replaceable.
- Keep device execution on the relevant Agent, with a durable local journal.
- Support offline continuation for tasks already accepted by an Agent.
- Avoid making the ThinkPad a permanent single point of failure.
- Keep the host light enough for an 8 GB laptop.
- Make every deployment and recovery step observable, reversible and testable.

## 2. Current evidence and hard constraints

The current mainline documents establish:
- D-01: global default and per-conversation sticky mode override; ordinary chat mode is a one-turn hint.
- D-02: Core alone owns canonical unified memory; UI/Gateway do not access canonical SQLite.
- D-03: Core alone owns task records/lifecycle, schedules, approvals and authoritative outcomes. Gateway is stateless; Bridge is advisory/legacy only.
- D-04: Android owns Android runtime permissions; Core owns application-level approval; protected data/key custody and metadata-only audit are required.
- WRK-05E: one 60-second end-to-end request deadline; at most two retries after the initial attempt; same request ID for retries; durable Core-owned idempotency; same ID/different operation or payload conflicts with HTTP 409; 30-day completed mutation record retention; refusal/unavailable maps to 503 and actual timeout to 504.
- WRK-06: production authentication, transport, protected storage and key lifecycle sign-off are not complete. Existing Android Keystore/SQLCipher/IPC results are bounded POC evidence, not production approval.

**Runtime reality:** prior source audits found the Termux Core source outside the GitHub repository and no verified authenticated Android GatewayClient/live Gateway path. The Core source/worktree identity and actual runtime portability must be re-established before implementation. Do not assume the Core can already run on Windows.

## 3. Runtime topology

Logical deployment units:

    CLIENTS (Android / NiRa / Web PWA)
                 |
          authenticated transport
                 |
          AADHINI GATEWAY
          stateless boundary
                 |
          versioned Core API
                 |
          AADHINI CORE HOST
          +-----------------------------+
          | Core Domain                 |
          | Identity / Policy           |
          | Conversation & Memory       |
          | Task / Schedule / Approval  |
          | Provider Orchestration      |
          | Device Registry / Router    |
          | Sync / Reconciliation       |
          | Audit Metadata              |
          +-----------------------------+
             |                 |
       canonical store     Agent control plane
                               |
                      Device Agents / journals

On the ThinkPad, these may be separate processes. They must remain separate deployable modules and trust boundaries. Do not create a second Core inside Gateway or Windows Agent.

## 4. Deployment profiles

### Profile A — Development workstation

- Core, Gateway and Agent simulators run as manually started developer processes.
- Bind only to ephemeral loopback ports for tests.
- Use synthetic data, disposable databases and test credentials.
- No startup registration, firewall change, LAN binding or production provider keys.
- Tests must clean up child processes and temporary directories.

### Profile B — Owner-controlled local host (future pilot)

- Core host, Gateway and Windows Agent run under distinct least-privilege identities where platform support permits.
- Services start only after explicit pilot approval and successful security gates.
- Network exposure is disabled by default; loopback-only is the initial candidate for same-host components.
- Any Android-to-host or device-mesh link requires an approved authenticated transport, pairing, Origin/Host rules and encrypted channel.
- Manual owner-visible health and stop controls remain available.

### Profile C — Replaceable mini-PC/server

- Same Core API, data schema, task IDs, Agent protocol and deployment manifests.
- Host-specific service manager, paths, hardware key provider and monitoring are adapters.
- Migration is a controlled restore/re-enrol procedure, not an informal folder copy.
- The old host is fenced from accepting new writes before authority transfers.

No profile is currently deployed by this document.

## 5. Process inventory and responsibility

| Process | Responsibility | Restart policy | Persistent state |
|---|---|---|---|
| Core Host | Canonical business authority and orchestration | Controlled restart after recovery checks | Core-owned encrypted store |
| Gateway | Stateless authenticated API boundary | Restartable; no business state loss | None authoritative |
| Windows Agent Service | Local device identity, task claims, journal and adapters | Restartable with task recovery | Agent-local journal/outbox |
| Session Worker | Excel/GUI and user-session capabilities | Restart only under session policy | Minimal transient state |
| Sync/Reconciler | Core-side journal ingestion and conflict resolution | Resume from durable cursor | Core sync checkpoints |
| Health Supervisor | Process health, dependency readiness and bounded restart | Supervisor policy | Metadata only |

The Sync/Reconciler and Health Supervisor may initially be modules within Core/Agent rather than separate processes. Split them only if resource, security or lifecycle needs justify it.

## 6. Startup dependency graph

    OS ready
      |
      v
  protected storage/key provider available?
      | no -> fail closed, show recovery status
      | yes
      v
  Core preflight: config/schema/integrity/migrations
      | fail -> read-only recovery mode; no mutation
      | pass
      v
  Core opens canonical store and local API
      |
      v
  Gateway starts after Core readiness
      |
      v
  Windows Agent validates identity + local journal
      |
      v
  Agent registers capabilities and syncs
      |
      v
  Session Worker starts only after eligible user login

Readiness is not equivalent to process existence. Each component exposes separate liveness and readiness checks. Gateway must not report ready until Core's required API version and dependencies are ready. Agent must not accept a task before local journal integrity and identity checks pass.

### 6.1 Startup gates

Core preflight:
- Verify signed application/package and configuration schema.
- Resolve paths and ACLs; reject writable binary/config locations.
- Validate key-provider availability without logging key material.
- Verify database header, schema version and integrity using approved safe checks.
- Refuse automatic destructive migration.
- Confirm enough free disk and safe storage headroom.
- Start read-only/recovery mode if integrity or migration state is uncertain.

Gateway preflight:
- Verify exact Core API version and health contract.
- Load only approved transport/auth configuration.
- Confirm listener bind policy; default no listener until approved.
- Reject weak or missing authentication configuration.

Agent preflight:
- Validate device identity and revocation state.
- Open encrypted journal and verify chain/sequence.
- Recover unfinished tasks before new acceptance.
- Validate adapter versions and capability manifests.
- Keep user-session capabilities unavailable until a valid interactive session exists.

## 7. Health model and observability

Use three states per component:
- **Liveness:** process is responsive and not deadlocked.
- **Readiness:** required dependencies, storage and security prerequisites are satisfied.
- **Degraded:** process is alive but one or more optional capabilities are unavailable.

Examples:
- Core storage unavailable: Core is not ready; no mutation accepted.
- Provider unavailable: Core can remain ready for local memory/task operations that do not require that provider; provider-specific tasks report dependency unavailable.
- Gateway unavailable: Core and local Agent work may continue; clients cannot submit remote requests.
- ThinkPad offline: already accepted Agent tasks continue under their existing task policy; no fake central acknowledgement.
- User logged out: Session Worker capabilities become unavailable; non-interactive Agent functions may remain available.
- Sync unavailable: retain durable outbox; do not discard results.

Metrics (metadata only):
- Process version/build and uptime.
- Liveness/readiness state and dependency reason code.
- Queue depth, oldest pending item age and sync cursor.
- Task counts by terminal/non-terminal status.
- Journal integrity and storage capacity.
- Restart count/backoff state.
- API latency buckets, timeout/refusal counts and correlation IDs.
- No prompts, conversation text, secrets, workbook contents, private memory or sensitive payloads in telemetry.

## 8. Request path and deadline contract

1. Client creates one cryptographically random request_id for a logical operation.
2. Gateway authenticates caller, validates schema and preserves request_id.
3. Core binds request_id to principal, operation, target resource and canonical payload hash.
4. Core atomically claims the request before performing an authoritative mutation.
5. Same ID and same binding returns the stored/pending result without repeating the side effect.
6. Same ID with a different binding returns HTTP 409.
7. A single 60-second deadline covers queue/lock wait and every hop; downstream calls receive only remaining budget.
8. At most two retry attempts after the initial attempt, and only for classified transient-safe operations. All retries reuse the same ID.
9. Connection refusal/unavailable is 503; actual timeout is 504.
10. Client read timeout is at least 65 seconds.
11. A timeout does not prove that the operation failed. Query/replay using the same request ID; never mint a new ID to blindly repeat a mutation.

The API contract above is inherited from WRK-05E; it is not yet proof that current source implements it.

## 9. Task durability and offline behavior

- Core remains authoritative for global task identity, approval, policy and reconciled outcome.
- Agent must commit task claim + ACCEPTED event durably before acknowledging acceptance.
- Agent records progress and terminal result in append-only local journal.
- If Core/network disappears after acceptance, Agent continues only if the task's local policy/lease permits.
- If acceptance was not committed, sender must not claim that execution began.
- On restart, recover from the last durable event. Unknown side-effect outcome becomes NEEDS_REVIEW, never automatic replay.
- Sync is at-least-once; Core deduplicates event IDs and verifies content hashes.
- Same event ID/different content is quarantined as a security conflict.
- Agent retains unsynced result until Core acknowledges durable ingestion.
- Offline mobile task creation requires the separate signed, bounded delegation design and explicit D-03 reconciliation. This blueprint does not grant a new mobile authority.

## 10. Storage, migrations and backup

### 10.1 Ownership

- Core store: canonical conversations, memory, task/schedule/approval records, device registry, policy, idempotency claims and reconciliation state.
- Agent store: local task claims, journal, progress, result evidence and sync outbox only.
- Gateway: no authoritative database.
- UI/PWA: preferences and unsent drafts only; never canonical task/memory records.

### 10.2 Migration policy

- Every schema change has a version, precondition checks, deterministic migration and rollback/restore plan.
- No automatic migration on a production store without a verified backup and an explicit migration gate.
- Migration runs first on synthetic fixtures, then on a verified disposable backup copy.
- Compare row counts, IDs, scope distributions, content hashes and integrity results without exposing private content.
- Keep a compatibility window for readers/writers only when contract specifies it.
- Never let two Core instances write the same canonical store concurrently.

### 10.3 Backup

- Use the database engine's consistent snapshot/backup API; do not copy a live DB file alone while WAL/SHM or transactions may be active.
- Back up canonical DB, schema/version manifest, non-secret config and protected key-recovery metadata.
- Never export private keys or store plaintext DB keys in backup.
- Back up Agent journals and unsynced result evidence separately.
- Encrypt backup at rest and verify checksum/integrity.
- Perform restore drills into an isolated location; a backup is not accepted until restore is proven.
- Define retention and owner-controlled deletion before pilot.

## 11. Configuration and secrets

- Separate public non-secret configuration from secret references.
- Configuration is schema-validated and versioned; unknown security-critical fields fail closed.
- Bind/listen addresses, ports, service identities and filesystem roots are explicit deployment inputs, never guessed.
- No production port is selected in this blueprint.
- Provider API keys remain in a Core-side OS-backed secret provider; no APK, browser localStorage, GitHub, logs or Agent payloads.
- Key rotation and recovery are explicit workflows with version IDs and audit metadata.
- Missing, invalidated or inaccessible key means protected storage remains unavailable; no plaintext fallback or silent re-key.

## 12. Supervisor, restart and shutdown policy

### Restart classes

- **Crash with no active mutation:** bounded restart with exponential backoff and jitter.
- **Crash during mutation:** recover durable idempotency claim and transaction outcome before accepting retries.
- **Core DB/integrity failure:** do not restart-loop; enter recovery/read-only state and alert owner.
- **Gateway crash:** restart is safe only because Gateway owns no authoritative state.
- **Agent crash:** recover journal and determine task outcome before resuming.
- **Session Worker crash:** stop current UI automation; mark unknown side effects NEEDS_REVIEW unless adapter-specific recovery proves safe.
- **Repeated crash:** trip circuit breaker and require owner review rather than infinite restart.

### Graceful shutdown

1. Mark component as draining and stop accepting new work.
2. Finish or checkpoint safe in-flight operations within a bounded grace period.
3. Persist idempotency state, journal events and sync cursors.
4. Mark unresolved non-idempotent effects as NEEDS_REVIEW.
5. Flush durable writes and close DB handles cleanly.
6. Stop child workers and close IPC/listeners.
7. Verify no orphan process or listener remains.

Do not kill a process mid-write as a normal shutdown mechanism. Forced termination is crash-recovery test input only.

## 13. Host migration and authority transfer

Migration from ThinkPad to mini-PC/server must be a controlled sequence:

1. Build and test the new host using synthetic data and matching software/API versions.
2. Verify key-provider support and approved secure restore path.
3. Create a consistent encrypted backup of the canonical store and metadata.
4. Put old Core into maintenance/read-only mode; stop accepting new mutations.
5. Drain/record outstanding task claims and sync events; reconcile all reachable Agents.
6. Snapshot the final store and verify backup hash/integrity.
7. Restore to the new host in isolation and run schema, integrity and identity checks.
8. Transfer Core authority through a single-owner cutover record; fence old host from writes.
9. Reconnect Agents using authenticated host identity and approved endpoint configuration.
10. Run read-only health and sync checks; then open the approved write path.
11. Keep a rollback window. Rollback must fence the new host before re-enabling the old one.
12. Revoke/rotate host credentials only under the approved key lifecycle.

Never run old and new Core as simultaneous writers. Never use DNS/port switching alone as proof of authority transfer.

## 14. Security and deployment gates

Before any owner-controlled pilot:
- WRK-05A–F implementation and tests must satisfy canonical contracts.
- WRK-06 authenticated client, Origin/Host, transport, approval replay, encrypted storage and key lifecycle gates must pass.
- Core source identity, repository/worktree, build provenance and dependencies must be captured.
- Windows host key custody and encrypted DB implementation must be independently validated.
- Device pairing, revocation, task delegation and Agent journal integrity must be tested.
- Least-privilege service identities and ACLs must be reviewed.
- Threat model and negative-test matrix must have no unresolved critical/high finding.
- Backup restore and rollback must pass.
- Physical pilot requires a separately scoped go/no-go decision with exact host, version, ports, data scope, time window and rollback plan.

## 15. Verification plan

### Tier 1 — Pure contract tests
- Startup/readiness state machine.
- Config schema and fail-closed behavior.
- Request ID replay and conflict.
- 60-second shared deadline and retry classification.
- Task state transition and journal recovery.
- Migration precondition and rollback logic.
- Secret redaction and metadata-only logging.

### Tier 2 — Local process simulation
- Core stub, Gateway stub, Agent simulator and disposable store.
- Ephemeral loopback ports only.
- Core/Gateway/Agent crash and restart at every transition boundary.
- Client disconnect, timeout, duplicate delivery and delayed sync.
- No production ports 8765–8768 or real credentials.

### Tier 3 — Fixture and restore tests
- Synthetic schema fixtures and disposable backup copies.
- Consistent backup while transactions/WAL are active.
- Restore, integrity, identity and hash verification.
- Host migration dry-run with old-host fencing simulation.
- No live Termux DB, WAL/SHM, private memory or secrets.

### Tier 4 — Physical pilot
Separate gate only after prior tiers and WRK-06. Manual owner-visible test window, exact services/ports, synthetic or specifically approved data, explicit rollback and teardown verification. No pilot is authorized by this document.

## 16. Open decisions and prerequisites

1. Establish reproducible Git source/worktree identity for current Core v3 and dependencies.
2. Decide whether Core remains on Termux/mobile for the first pilot or is ported/hosted on ThinkPad; compare compatibility and operational risk before choosing.
3. Select Windows runtime/service manager and packaging.
4. Select canonical DB engine and Windows key custody after security proof.
5. Define Core API version negotiation and upgrade compatibility.
6. Define service accounts, filesystem ACLs and IPC mechanism.
7. Define backup destination, retention, recovery point and recovery time objectives.
8. Resolve D-03 offline delegation and Web/PWA product boundary.
9. Select first real-device vertical slice only after simulator gates.
10. Confirm ThinkPad inventory before any host-specific sizing or install decision.

## 17. Acceptance criteria

- Core, Gateway, Windows Agent and Session Worker have separate deployable responsibilities and explicit readiness checks.
- Core is the sole canonical authority; Gateway has no authoritative business state.
- Startup fails closed on missing keys, corrupt storage, invalid config or unverified identity.
- Request IDs, deadlines, retries, errors and idempotency follow WRK-05E.
- Agent-accepted tasks survive Core/network outage and restart without duplicate side effects.
- Uncertain operations become NEEDS_REVIEW.
- Backup/restore and host migration are reproducible and fence single-writer authority.
- No secrets or private content appear in logs or artifacts.
- Development and integration tests use synthetic data and ephemeral ports.
- No production deployment, live service/port change, key/DB migration or APK rollout occurs without a separate scoped gate.

**Disposition:** Draft design blueprint only. It does not assert that any Windows runtime, service, database, transport or deployment currently exists or has been installed. No live service, port, database, key, firewall, APK, personal file or physical device was changed by this document.
