# Aadhini ThinkPad Central Host + Windows Agent Blueprint v0.1

**Status:** Draft engineering blueprint under architecture proposal PR #31.  
**Date:** 1 January 2027  
**Target host:** Lenovo ThinkPad E495, Windows 11, AMD Ryzen 5, 8 GB RAM (owner-reported; exact CPU SKU, disk layout, free space and Windows edition/build require inventory).  
**Authority:** Derived from the offline-first device mesh proposal and current mainline architecture/security constraints. This document does not approve production implementation, service installation, port changes, database/key changes, or remote-control capability.

## 1. Purpose and design rules

Define a practical, resource-aware software layout for the first Aadhini Central Host and its Windows Agent while keeping the host replaceable by a mini-PC or server.

1. Core owns canonical identity, policy, task lifecycle, schedules, approvals, authoritative outcomes and universal memory (D-01–D-04).
2. Gateway remains a stateless protocol/authentication boundary; it must not become a second task or memory authority.
3. Windows Agent owns local device execution, local safety checks, durable local execution journal and observed results.
4. Central Host and Windows Agent are logically separate even if initially installed on one physical ThinkPad.
5. Interactive desktop automation runs only in a signed-in user session through a restricted worker. Excel/GUI automation must not run inside a Windows Service session.
6. No arbitrary remote PowerShell, CMD, shell, process launch, registry editing or unrestricted filesystem access.
7. Every capability is explicitly registered, permissioned, parameter-validated, auditable and revocable.
8. No required local LLM on this 8 GB host. AI inference/provider calls remain Core/provider policy decisions and may be cloud-backed.
9. Offline continuation applies only to tasks already durably accepted by a target Agent. New offline task creation on mobile remains subject to bounded delegation and D-03 approval.
10. No live implementation or physical-device action is authorized by this blueprint.

## 2. Logical component map

    Browser / PWA / Android clients
                  |
           Authenticated API
                  |
          +-------v-------+
          | AADHINI       |
          | GATEWAY       |
          | stateless     |
          +-------+-------+
                  | versioned internal API
          +-------v------------------------------+
          | AADHINI CENTRAL CORE                 |
          | Identity / Policy / Memory           |
          | Task Authority / Approval / Schedule |
          | Device Registry / Router / Sync      |
          | Reconciliation / Metadata Audit      |
          +---------------+----------------------+
                          | authenticated task API
                  +-------v----------------------+
                  | WINDOWS AGENT                |
                  | Device Identity / Capability |
                  | Local Task Claim & Journal   |
                  | Policy Gate / Dispatcher     |
                  | Result Store / Sync Outbox   |
                  +---------------+--------------+
                                  |
                       +----------+----------+
                       |                     |
                 Session Worker       Non-interactive
                 Excel / GUI          local adapters
                 user session         health / metadata

The first deployment may co-locate these processes on the ThinkPad. Co-location does not remove API contracts, authentication, storage ownership or process isolation.

## 3. Process and runtime topology

### 3.1 Aadhini Core host process

Responsibilities:
- Own canonical domain services and policy decisions.
- Expose a versioned internal interface to Gateway and approved local components.
- Persist canonical tasks, conversations, memory, approvals, device registry and reconciliation state.
- Issue task assignments and validate Agent results.
- Maintain provider adapters and credential access under Core policy.
- Perform sync reconciliation and metadata-only audit.

Runtime recommendation:
- Preserve the existing Core implementation direction until its source/worktree and dependencies are verified. Do not rewrite the current Termux Core just to fit Windows.
- Package Core behind a host adapter so Windows startup, paths, secrets and health checks are replaceable.
- If current Core source cannot run safely/reliably on Windows, first build a documented compatibility shim or separately reviewed host port; do not silently fork canonical business logic.
- Core must be independently testable without Gateway, UI or Windows Agent.

### 3.2 Aadhini Gateway process

- Validate inbound framing, schema, body limits and caller identity.
- Enforce authenticated client boundary and correlate request IDs.
- Apply WRK-05E deadline/retry/error contract and forward to Core.
- Return Core's authoritative result without inventing success.
- Stay stateless for task, schedule, approval and memory records.

The existing Gateway source and WRK-05 implementation are not yet accepted for live integration. This blueprint does not authorize starting a Gateway or assigning a port. Transport, Origin/Host, TLS/pinning and authentication remain WRK-06 gates.

### 3.3 Windows Agent service host

Prefer a non-interactive Windows Service only for capabilities that need machine-lifetime availability and can run safely without a desktop:
- Device identity and secure local API endpoint (after transport approval).
- Local task journal and recovery coordinator.
- Health/heartbeat and capability manifest.
- Non-interactive, allowlisted file/metadata adapters.
- Task lease/expiry checks, watchdog and sync outbox.
- Controlled launch/monitoring of the user-session worker.

Service identity:
- Use a dedicated least-privilege service identity, not LocalSystem by default.
- Grant access only to Agent-owned directories, named IPC endpoint and required device resources.
- No interactive logon, broad administrator membership or shared user password.
- Service installation, startup mode and firewall rules are a later explicit deployment gate.

### 3.4 Windows Session Worker

A separate process launched inside the currently signed-in Windows user session handles:
- Excel workbook automation and Office COM.
- UI automation, visible dialogs and user-confirmed desktop interactions.
- Per-user app integration and session-bound file access.

Service-to-worker communication should use local IPC with:
- ACL restricted to the service identity and current user SID.
- Versioned, length-bounded messages.
- Request ID, task ID, capability ID, parameter hash and expiry.
- One-time task claim and replay protection.
- No arbitrary command string or executable path.
- User-visible consent for interactive or consequential actions.

If no eligible user session is active, the worker reports UNAVAILABLE_USER_SESSION; the task remains queued or fails according to policy. Do not run GUI automation in Session 0 or switch to a hidden desktop.

## 4. Module boundaries and dependencies

| Module | Owns | Must not own |
|---|---|---|
| Host Bootstrap | Config validation, process lifecycle, health | Business policy or secrets in logs |
| Gateway Adapter | HTTP boundary, auth, schemas, correlation | Canonical task/memory DB |
| Core Domain | Policy, task lifecycle, approvals, memory | Windows GUI implementation |
| Core Persistence | Canonical records and transactions | Agent-local execution journal |
| Device Registry | Paired identity, capability versions, health | Unverified device claims |
| Task Router | Capability match and dispatch | Local side effects |
| Sync/Reconciler | Event ingestion, dedupe, conflict quarantine | Silent result overwrite |
| Windows Agent Host | Local claims, watchdog, adapter dispatch | Global approval authority |
| Windows Capability Adapters | Narrow platform operations | Generic shell access |
| Session Worker | User-session Excel/GUI tasks | Core policy or canonical storage |
| Secret Provider | OS-backed credential retrieval | Secret values in config/logs |
| Audit Writer | Metadata-only security/operation events | Chat text, credentials, private file contents |

Dependency direction:

    UI/PWA -> Gateway -> Core Domain -> Core Persistence
                              |
                       Task Router / Sync
                              |
                      Windows Agent API
                              |
                     Adapter Dispatcher
                         /         \
               Noninteractive    Session Worker

Adapters depend on a small capability interface, not directly on Core database tables. Core must never import a Windows COM/UI automation package.

## 5. Data and storage boundaries

### 5.1 Canonical Core data

Core owns device identities, pairing/revocation, capability manifests, global task records, approvals, schedules, policy versions, authoritative outcomes, conversation history and Universal Memory under D-02 scopes, reconciliation checkpoints and metadata audit records.

Storage technology, encryption layout, key custody and backup format must be selected only after WRK-06 production security gates. SQLCipher and Keystore work already recorded is POC evidence, not approval for this Windows host. Do not create an unencrypted production DB or reuse POC keys/passphrases.

### 5.2 Windows Agent local data

Agent-owned store contains only what is needed to execute and recover local work:
- Device identity reference and non-exportable key handle.
- Accepted task envelope and validated capability parameters.
- Append-only event journal with sequence, hash, timestamps and state.
- Local execution progress and result evidence.
- Sync outbox and last Core-acknowledged sequence.

It is not a second canonical memory DB. Sensitive task payloads and outputs must be encrypted at rest after Windows key-storage design is approved. Keep logs metadata-only.

### 5.3 Session Worker transient data

- Receive only the minimum task payload needed for the active operation.
- Do not persist provider credentials or duplicate canonical memory.
- Clear transient data after completion/timeout.
- For Excel, write only to the explicitly authorized workbook/path and return structured result with output hash/path metadata.
- Do not upload workbook contents automatically.

### 5.4 Paths

Do not hardcode user profile paths, drive letters or OneDrive paths. First-run inventory must resolve program binaries, machine/service data directory, per-user worker cache/temp directory, user-selected working folders and owner-selected backup destination.

Path canonicalization, reparse-point handling, file size limits and allowed-root checks are required before any file operation.

## 6. Task execution protocol

1. Core creates a task with globally unique task_id, request_id, principal, target device, capability/version, canonical parameter hash, policy version and approval/grant reference.
2. Gateway forwards the authenticated assignment; it does not own the task.
3. Windows Agent validates device identity, authentication, target, capability schema, expiry, policy/grant reference and local OS permissions.
4. Agent writes a durable claim and ACCEPTED_BY_AGENT event before acknowledging.
5. Dispatcher selects only the registered adapter for the exact capability.
6. Adapter revalidates parameters and allowed roots immediately before side effect.
7. Agent records RUNNING, progress and terminal evidence in its journal.
8. If host/network is lost after acceptance, Agent continues only if local policy and lease permit it.
9. On restart, Agent recovers the last committed event. If side-effect completion is uncertain, it records NEEDS_REVIEW; it must not blindly rerun.
10. Core ingests events idempotently and acknowledges the highest durable sequence. Only Core reconciles authoritative task outcome.

Duplicate delivery with the same task/execution identity returns the existing claim/result. Same identity with different canonical parameters is rejected as a conflict. WRK-05E request-level rules (60-second deadline, maximum two retries after initial attempt, same request ID, 409 mismatch) remain applicable at the API boundary; the Agent task protocol needs its own explicit retry/lease contract before implementation.

## 7. Initial Windows capability catalogue

Start with read-only, low-risk capabilities. Each capability requires a versioned schema, explicit permission declaration, timeout/resource limits, idempotency classification and test fixture.

| Capability ID (proposed) | Initial behavior | Execution context | Guardrail |
|---|---|---|---|
| windows.health.read | OS/build, uptime, disk and memory summary | Service | Redact identifiers; no file contents |
| windows.agent.status | Agent version, queue depth, last sync | Service | Metadata only |
| windows.file.metadata.read | Metadata for owner-approved path | Service/worker | Allowed roots; no content read |
| windows.file.hash.read | Hash a selected file | Worker | Explicit path, size/time limits |
| windows.excel.workbook.inspect | Read workbook structure/metadata | Session worker | User-selected file; no write |
| windows.excel.range.read | Read explicitly selected range | Session worker | Explicit workbook/sheet/range |
| windows.excel.range.write | Write specified range | Session worker | Later gate; preview + approval + backup |
| windows.desktop.observe | Capture limited UI state | Session worker | User visible; sensitive-screen restrictions |
| windows.desktop.click | Click allowlisted UI target | Session worker | Later gate; no general arbitrary-coordinate control |

No windows.shell.exec, powershell.exec, cmd.exec, arbitrary process launch, registry write, driver install or remote admin capability is included. Any future privileged capability requires a separate threat model and explicit Product Owner approval.

## 8. Startup, shutdown and recovery

### Startup sequence

1. Windows starts; service may start only after a future approved installation.
2. Validate signed binaries/config schema and protected data directory ACLs.
3. Load device key handle from approved OS key store; fail closed if unavailable or invalid.
4. Open encrypted Agent journal and run integrity/recovery checks.
5. Recover pending tasks without repeating uncertain side effects.
6. Publish local health/capability state.
7. Attempt authenticated Core sync with bounded backoff; no open listener until transport/security is approved.
8. Start Session Worker only when a user logs in and policy allows it.

### Shutdown / suspend

- Stop accepting new work.
- Persist task state and journal sequence.
- Finish or safely checkpoint resumable tasks.
- Mark uncertain non-idempotent operations NEEDS_REVIEW.
- Close IPC handles and flush durable writes.
- Do not delete unsynced results.

### Recovery

- Service crash: Windows Service Control Manager may restart after an approved configuration; use capped restart/backoff.
- Worker crash: Agent marks current attempt interrupted; retry only if adapter declares safe idempotent recovery.
- Power loss: recover from last durable journal transaction; unknown external side effects require review.
- Core unavailable: retain local journal/results; continue only already accepted tasks permitted by policy.
- Key loss/corruption: fail closed; do not regenerate a key and pretend old data is readable.

## 9. Security model

- Per-device identity; Windows Agent key protected by Windows-supported hardware-backed or OS-protected key storage after compatibility testing.
- Do not assume TPM availability or hardware-backed key support until inventory and test.
- Mutual authentication and encrypted transport are required before remote commands; exact protocol and TLS/pinning remain WRK-06 decisions.
- Local IPC uses OS ACLs and authenticated peer identity.
- Capability allowlist, strict schemas, parameter bounds and per-capability policy.
- No shell interpreter or arbitrary command payload.
- Session worker is a separate boundary; verify caller SID and service identity on every IPC request.
- Least privilege; avoid LocalSystem and administrator elevation.
- Protect against path traversal, symlink/reparse-point escape, TOCTOU, DLL search-order hijack, untrusted plugin loading and log injection.
- Sign releases and verify integrity before launch.
- Store secrets in an approved OS-backed secret store; never in source, JSON config, browser storage or logs.
- Revocation blocks new task acceptance and sync authorization.
- Audit only event metadata, result status, policy IDs and hashes—not file contents, credentials or chat text.

## 10. Resource budget for the 8 GB ThinkPad

These are initial engineering budgets, not measured performance guarantees. Profile on the actual laptop before locking values.

| Component | Initial target |
|---|---:|
| Windows + normal background overhead | Measure; reserve at least 3 GB headroom where practical |
| Core + Gateway combined steady-state | 500–900 MB target |
| Windows Agent service | 100–200 MB target |
| Session Worker (idle) | 50–150 MB target |
| Session Worker (Excel/GUI active) | 300–800 MB target, workload-dependent |
| Local model inference | Not required; disabled by default |
| Background sync | Low CPU, bounded batches and backoff |

Resource controls:
- No always-on local embedding or large-model process in v1.
- Queue and batch sync; cap concurrent tasks (initially one interactive task, small bounded background concurrency).
- Bound log rotation, journal growth, media cache and temporary files.
- Use streaming for large files; do not load entire media files into RAM.
- Suspend nonessential sync during battery saver/low battery.
- Expose health metrics and memory pressure; shed optional work before core task recovery.
- Avoid multiple browsers, Electron shells or duplicate database engines unnecessarily.

## 11. Dependency and packaging strategy

Keep implementation language choices open until current Core source and Windows runtime requirements are inspected. A practical split may be:
- Existing Core language/runtime retained behind a stable API.
- Windows Agent implemented with a Windows-native runtime for service, ACL and session integration.
- Small adapter contracts and JSON schemas shared across platforms.
- Web Control Center served separately from Core business logic.

Packaging requirements:
- Versioned installer/package with signed binaries and explicit upgrade/rollback.
- Separate service and per-user worker components.
- Configuration schema migration with backup and rollback.
- No silent service installation, firewall opening, startup registration or privilege elevation during development.
- Reproducible dependency lockfiles and SBOM.
- Pin versions; no runtime dependency download from arbitrary URLs.
- Keep host-specific paths and service management behind a host adapter so future mini-PC migration does not alter Core domain logic.

Do not select a database, installer technology, service wrapper, IPC transport or programming language solely from this draft. Compare them in a small ADR after source inventory and security review.

## 12. Backup and portability

Back up canonical Core DB through its approved consistent-backup mechanism, protected configuration and key-recovery metadata (never private key material), device registry/capability schema versions, Agent journal and unsynced result evidence.

Do not back up transient UI caches or duplicate memory. A backup is not valid until integrity and restore tests pass. A future host migration must preserve Core identity, canonical records and task IDs; re-pair or rotate device credentials only under an approved migration procedure.

## 13. Verification plan

### Stage A — Host inventory (read-only)

Record exact Windows edition/build, CPU SKU, physical/logical cores, RAM configuration, disk type/capacity/free space, TPM status, Secure Boot, power profile, installed runtimes if relevant, user account type, and existing Aadhini process/service/listener state. Do not modify settings or start services.

### Stage B — Pure contract tests

- Capability schema validation and unknown capability rejection.
- Task identity and parameter-hash mismatch.
- Duplicate task claim and replay-safe result retrieval.
- Event journal sequence/hash validation.
- State-machine transition legality.
- Path allowlist and traversal/reparse-point rejection.
- Deadline, cancellation, timeout and NEEDS_REVIEW outcomes.

### Stage C — Local process simulation

- Core stub + Gateway stub + Windows Agent simulator.
- Use ephemeral loopback ports only, synthetic data and disposable directories.
- Kill/restart Core, Agent and Worker at controlled points.
- Verify accepted task continuation, journal recovery, duplicate delivery, unknown side-effect handling and reconnect sync.
- No production ports 8765–8768, live DB, private files or real credentials.

### Stage D — Windows adapter tests

- Health and metadata adapters on disposable fixture paths.
- Excel read-only inspection with a synthetic workbook.
- Excel write test only after a separate approval gate, with a copy and rollback.
- User-session absent/locked/logged-out behavior.
- Low RAM, disk full, sleep/resume, network loss and service crash.
- Security negative tests for wrong SID, invalid signature, expired task, revoked device, path escape and malformed payload.

### Stage E — physical pilot (separate approval)

Only after architecture decisions, WRK-05 contracts, WRK-06 security and simulator gates pass. Requires explicit approval before installing a service, opening a listener, modifying startup/firewall, using personal workbooks or connecting to production Core. This document grants no such approval.

## 14. Open decisions / blockers

1. Confirm actual Windows edition/build, CPU SKU, disk and free-space profile.
2. Confirm TPM/Secure Boot and viable Windows key custody.
3. Establish whether current Core source/runtime can be hosted on Windows without forking domain logic.
4. Select Windows Agent language/runtime and packaging after dependency inventory.
5. Select local IPC and transport only after WRK-06 threat review.
6. Select canonical DB engine/encryption and backup/recovery strategy; SQLCipher POC does not prove Windows readiness.
7. Define per-capability task lease, retry and unknown-outcome semantics.
8. Resolve D-03 offline delegation and Web/PWA vs Android product boundary before implementation.
9. Decide first Windows capabilities; recommendation is health/status + read-only file metadata, then Excel read-only.
10. Obtain separate approval for any service installation, port/firewall change, production data access or interactive automation.

## 15. Acceptance criteria

- Core, Gateway, Windows Agent and Session Worker have separate documented ownership and testable interfaces.
- Gateway has no canonical state ownership.
- Windows Service never hosts Excel/GUI automation.
- No arbitrary shell/process execution capability exists.
- Accepted tasks are durably journaled before acknowledgement and recover without duplicate side effects.
- Uncertain side effects become NEEDS_REVIEW.
- Core remains canonical task and memory authority.
- Agent continues only policy-permitted accepted work during Core/network outage.
- A user-session task queues/fails clearly when no eligible session exists.
- Security, resource, backup and portability tests pass on the actual ThinkPad before pilot.
- No live integration, service deployment or production data change occurs without separate approval.

**Disposition:** Blueprint drafted for review under PR #31. It is architecture/design evidence only. No laptop inventory, Windows service, listener, database, key, firewall, APK, live integration or physical device action has been performed by this document.
