# Aadhini Offline-First Distributed Device Mesh — Architecture Replan Proposal v0.1

**Status:** Owner-approved architecture direction; draft proposal for review. Not merged or adopted as a replacement for existing canonical decisions.
**Date:** 1 January 2027
**Repository:** `sivabalaeswar/Aadhini-AI`
**Scope:** Product architecture and device-agent boundaries only. No runtime, database, key, port, APK, or deployment changes are authorized by this document.

## 1. Executive decision

Aadhini should evolve into an **offline-first distributed Personal Operating Environment**. The ThinkPad is the initial primary Central Host, but it must not be a single point of failure. Each supported device has a local Agent and durable local execution journal so that an already accepted task can continue if the Central Host or Internet connection disappears.

The same responsive Web Control Center is available from laptop, phone, and tablet browsers/PWA. Native Agents provide device capabilities that a browser cannot safely or reliably access. A mobile native Agent also provides a limited local fallback task authority so the owner can submit eligible new tasks while the ThinkPad is offline.

This proposal does not silently replace the existing product boundary in `CURRENT_STATUS.md` (Aadhini OS master Android app + separate NiRa companion). Whether the Web Control Center becomes a first-class peer client and how it coexists with the current Android shell must be reconciled in a later explicit decision update.

## 2. Goals

1. A task already accepted by a target device continues locally without a live connection to the ThinkPad.
2. The target device durably records task state, progress, output, and errors before reporting completion.
3. On reconnection, the device synchronizes its event journal and result; retries cannot duplicate side effects.
4. The owner can use one common Web Control Center from laptop, mobile, or tablet.
5. When the ThinkPad is offline, the mobile can accept eligible new tasks using a bounded, authenticated offline delegation policy and communicate directly with reachable target devices.
6. Devices advertise capabilities; Core routes only to compatible, paired, authorized devices.
7. Devices and modules remain replaceable. A future mini-PC/server can replace the ThinkPad without redesigning the Core or Agent protocol.

## 3. Non-goals and safety boundaries

- No unrestricted control of Android, Windows, Linux, or TV operating systems. Each Agent uses supported APIs and explicitly granted permissions.
- No browser-only promise of background execution, Bluetooth access, file-system access, or persistent work. Those require native Agent support and platform permission.
- No initial write/control path to motorcycle throttle, braking, steering, ECU calibration, or other safety-critical vehicle systems. Initial Bike Agent scope is read-only telemetry, diagnostics, and recording.
- No LAN listener, public endpoint, port reassignment, production DB migration, secret/key migration, service startup, or APK rollout is authorized by this design.
- A local Agent may continue a previously authorized task, but it cannot invent a new approval or expand its permission scope.

## 4. Logical architecture

```text
                  COMMON WEB CONTROL CENTER
             Laptop Browser / Mobile PWA / Tablet
                              |
                    Authenticated API boundary
                              |
                  AADHINI CENTRAL CORE (initially
                     hosted on ThinkPad E495)
             Identity | Policy | Memory | Task Registry
              Device Registry | Router | Sync | Audit
                              |
                  Device Mesh / Secure Transport
             +----------------+------------------+
             |                |                  |
         Bike Agent       Mobile Agent       Tablet Agent
         local queue      local fallback     local queue
         local journal    local journal      local journal
             |                |                  |
          Sensors         Android APIs        Android APIs

             +----------------------+----------------+
                                    |
                              Windows Agent
                              TV Agent
```

The Central Core is the primary coordinator and canonical shared-state authority when reachable. Each Agent is an edge execution node with durable local state. The mobile additionally hosts a constrained fallback task-intake component.

## 5. Authority model — required reconciliation with WRK-03 D-03

Existing D-03 says Core is the sole authority for task records, lifecycle, schedules, approval policy, and authoritative outcomes. The distributed model must preserve the intent of D-03 while adding offline execution:

- **Central Core:** canonical device registry, global task identity, policy, schedules, approvals, and reconciled authoritative task history.
- **Edge Agent:** authority over its local execution process, local safety checks, durable event journal, observed measurements, and whether its local work is still running. It must never claim that an unobserved or uncommitted central operation succeeded.
- **Offline delegation:** while online, Core may issue a signed, time-bounded, scope-limited delegation grant to a trusted device. The grant specifies permitted operation classes, target device/capability, limits, expiry, and revocation/version information. The mobile fallback may accept a new offline task only if it fits a valid cached grant and the owner is authenticated. No grant means queue as an unapproved draft or refuse dispatch.
- **Reconciliation:** when Core returns, it validates the grant, task identity, event chain, result hashes, and policy version before incorporating the offline task into canonical history. Conflicts are quarantined for review; never silently overwrite a result.

This is a proposed refinement to D-03, not an already accepted change. It requires explicit cross-reference and approval in the existing decision register before implementation.

## 6. Task lifecycle and offline behavior

Each logical task has a globally unique `task_id`, `origin_device_id`, `target_device_id`, `request_id`, capability identifier, policy/grant reference, and immutable creation metadata.

Suggested lifecycle:

```text
DRAFT
  -> AUTHORIZED (central approval or valid offline delegation)
  -> DISPATCHED
  -> ACCEPTED_BY_AGENT
  -> RUNNING
  -> COMPLETED | FAILED | CANCELLED | NEEDS_REVIEW
  -> SYNCED / RECONCILED
```

- Agent writes the task claim and accepted state to durable storage before acknowledging receipt.
- Agent appends state transitions and result metadata to a local journal. A power loss/restart must recover the last committed state.
- If the server disappears after `ACCEPTED_BY_AGENT`, the Agent continues independently.
- If the server disappears before the target has accepted the task, the sender must retain a pending dispatch and must not claim that execution started.
- The Agent stores the result locally until Core acknowledges durable ingestion.
- Transport is at-least-once; effects are idempotent by task/execution/request identity. Duplicate messages return the stored state/result.
- Cancellation is best-effort after dispatch. The UI must distinguish cancellation requested from cancellation confirmed.
- A task whose physical effect is uncertain after power loss is marked `NEEDS_REVIEW`, not automatically rerun.

## 7. Synchronization and conflict rules

1. Agents maintain an append-only, sequence-numbered local event journal with integrity hashes.
2. Sync resumes from the last Core-acknowledged sequence.
3. Core ingestion is idempotent; the same event ID and content is a replay, while the same ID with different content is a security conflict.
4. Agent measurements/results are immutable evidence. Corrections are appended as new events, not overwritten.
5. Core reconciles task state using the task state machine, grant/policy version, event sequence, and device identity.
6. Revoked or expired grants prevent new dispatch. They do not erase evidence from a task already running; Core applies the documented cancellation/safety policy.
7. Clock drift is handled using monotonic elapsed time for local durations plus signed server timestamps/uncertainty metadata. Device wall-clock alone is not sufficient for security expiry.
8. Large media (e.g., camera clips) may sync separately from task metadata using content hashes, resumable chunks, and explicit storage quotas.

## 8. Shared Agent contract

Every Agent should implement a common protocol independent of language/platform:

- Device identity, pairing, key lifecycle, revocation, and health.
- Capability manifest with schema/version, supported operations, permission requirements, and resource limits.
- Authenticated task receive/acknowledge and durable claim.
- Local policy/grant validation and platform permission checks.
- Execution adapter interface and watchdog/recovery.
- Durable state/event journal and result store.
- Idempotent retry, cancellation, and unknown-outcome handling.
- Secure sync, acknowledgements, conflict quarantine, and telemetry.
- Version compatibility and capability negotiation.

An Agent must fail closed if identity, integrity, policy, or required permission cannot be verified.

## 9. Device module plan

The table is a first-pass capability plan. It is not a final bill of materials; exact parts and APIs must be verified against the actual hardware and platform.

| Device | Agent/runtime | Local modules and storage | Initial capabilities / constraints |
|---|---|---|---|
| Bike | Embedded Bike Agent; candidate MCU/companion controller selected after power, IO, and enclosure audit | Protected power input (fuse, reverse-polarity/transient protection, regulated DC-DC), sensor interfaces, local flash/SD, watchdog, BLE/Wi-Fi link, optional camera storage/controller | Read-only RPM/telemetry, sensor scan, alerts, front/rear recording and diagnostic report. Existing candidate sensors: Hall-effect RPM, waterproof ultrasonic, INA219 current, PC817 optocoupler. No safety-critical vehicle actuation. |
| Motorola phone | Kotlin Android Agent + constrained local fallback task intake | Android Keystore-backed identity, encrypted app-private task DB/journal, WorkManager/foreground execution where permitted, BLE/Wi-Fi/USB adapters | Control Center, task submission, local device operations, direct paired-device dispatch, offline grant validation, notifications. Android background limits apply. |
| ThinkPad E495 | Windows Agent + Central Core host | Windows service/worker, local durable Agent journal, Core storage and policy services, secure credential store, web server/reverse proxy | Primary orchestration, browser UI hosting, Windows files/apps/Excel automation through supported interfaces, device registry, sync. Server runtime must be portable to a future host. |
| Android tablet | Android Agent | Keystore identity, encrypted local task store, BLE/Wi-Fi/USB adapters, Android permission adapters | Secondary control center and independent local executor for supported tablet capabilities. |
| Smart TV | TV Agent where platform permits; otherwise limited remote adapter | Platform-supported app/service integration, local status cache, network/CEC adapter where available | Media/app/status/display controls supported by the TV vendor/platform. No assumption of unrestricted app or OS control. |
| Future devices | Platform-specific Agent adapter | Device-appropriate secure storage and connectivity | Join by capability registration; no changes to Core task semantics. |

### 9.1 Bike module selection gate

Before selecting an exact MCU or ordering components, record:
- Bike make/model/year and available safe sensor points.
- 12V supply behavior, ignition state, cranking transients, idle/charging voltage, and maximum measured current.
- Required sensor count, voltage/current levels, connector type, cable routing, waterproofing, vibration and heat.
- Whether front/rear cameras use a dedicated camera/SoC module or a shared controller.
- Local storage capacity and expected recording retention.
- Safe power-off behavior and watchdog recovery.

The existing Hall RPM, ultrasonic, INA219 and PC817 candidates remain candidates, not proof of final compatibility. A protected automotive power stage and safe isolation are prerequisites.

## 10. Web Control Center and native clients

- Build one responsive Web Control Center for desktop, phone, and tablet.
- Deliver it as a normal website first, then installable PWA with cached app shell and carefully scoped offline UI.
- Browser storage may hold UI preferences and unsent drafts; it is not the authoritative task/result store.
- Mobile and tablet native Agents expose a narrowly scoped authenticated local API to the PWA/app. Do not add privileged JavaScript bridges to an untrusted or file-origin WebView.
- A native Android shell may reuse the same web frontend but owns Android permissions, background execution, secure identity, and device adapters.
- The existing Aadhini OS app and separate NiRa companion remain distinct clients until an explicit product-boundary decision is recorded. NiRa remains a presentation/companion client, not another Core or canonical memory owner.

## 11. Security and trust boundaries

- Pair devices using owner-controlled authenticated enrollment and per-device keys.
- Use mutually authenticated encrypted transport for remote/device-mesh links; no unauthenticated LAN control.
- Bind every task to principal, task/request ID, target device, capability, canonical parameter hash, policy version, and grant.
- Enforce both Core-level application approval and device-level OS/hardware permission where relevant.
- Persist only encrypted sensitive local state; keep logs metadata-only per D-04.
- Device revocation must prevent future task acceptance and sync authorization.
- Offline grants must be least-privilege, short-lived, scope-limited, replay-resistant, and auditable.
- Do not store provider API keys on edge devices unless a separately approved design requires it. Prefer Core-side provider credentials.
- Security POCs already completed under WRK-06 remain POC-scoped; they are not production mesh authentication or deployment proof.

## 12. Relationship to existing WRKs

- **WRK-03 D-01–D-04:** preserve existing decisions; D-03 delegation semantics and web/native client boundary need explicit reconciliation.
- **WRK-05A–F:** retain API, task authority, idempotency, deadline, retry, approval, and verification requirements. Extend contracts for device identity, task leases/delegations, event journals, offline state, and reconciliation.
- **WRK-06:** extend security design for multi-device pairing, revocation, delegated offline grants, device-to-device transport, secure local stores, and sync integrity. Existing Android↔Termux POCs do not satisfy these new gates.
- **WRK-07:** UI Studio remains a UI/tool workstream; do not treat its UI prototype as a production Control Center.
- **Aadhini-OS:** remains the current master Android app pending explicit decision on web-first client relationship.
- **Newavatar / NiRa:** keep separate companion boundary and remediate its known WebView/security blockers before private Core integration.

No existing WRK is closed, merged, or re-scoped by this proposal. New WRK decomposition should follow review of this architecture and a source/branch/PR refresh.


## 12A. Soul and Body compatibility contract

The device-independent intelligence boundary is specified in [`AADHINI_SOUL_BODY_COMPATIBILITY_CONTRACT_v0.1.md`](AADHINI_SOUL_BODY_COMPATIBILITY_CONTRACT_v0.1.md). It defines one Aadhini Soul/Core, replaceable Body clients, versioned ports and capability manifests, authenticated request/event envelopes, offline journaling, compatibility negotiation and conformance tests. This contract is subordinate to D-01–D-04 and WRK-05/06; it is a draft design artifact and does not imply implementation or production acceptance. Body choice remains deferred.

## 13. Phased implementation proposal

**Phase 0 — Architecture and evidence**
- Review this proposal against mainline contracts and all open WRKs/PRs.
- Resolve D-03 delegation model, Web Control Center product boundary, device identity and offline sync semantics.
- Produce device capability schemas and threat model.
- Do not modify live runtime.

**Phase 1 — Core/Agent protocol proof**
- Implement an isolated simulator with laptop Core stub + two Agents.
- Prove server-loss continuation, durable task claim, restart recovery, duplicate delivery, result retention and reconnect sync.
- Use synthetic data and ephemeral local test ports only.

**Phase 2 — Windows host + mobile fallback**
- Build the portable Central Host package and Windows Agent on an isolated branch.
- Build the mobile local task intake and encrypted journal.
- Demonstrate mobile-created offline task dispatch to a reachable simulated/paired target under a valid offline grant.

**Phase 3 — First real device vertical slice**
- Start with a non-safety-critical device operation and the Motorola/ThinkPad pair.
- Complete pairing, revocation, local execution, offline result storage and sync security gates.
- No live bike actuation.

**Phase 4 — Bike read-only telemetry**
- Complete electrical/environmental survey and module selection.
- Prototype sensor acquisition, local journal, power-loss recovery, and result sync.
- Validate on a safe bench setup before installation on the motorcycle.

**Phase 5 — Tablet and TV adapters**
- Add only platform-supported capabilities and test per device.
- Expand capability registry without changing the shared task contract.

**Phase 6 — Product integration**
- Reconcile Web/PWA, Aadhini Android shell, and NiRa client roles.
- Physical-device validation, security review, migration and release gates remain separate.

## 14. Acceptance criteria for this architecture

- A target Agent continues an accepted task when Central Core/network connectivity is lost.
- A restart/power interruption recovers a safe resumable task or marks uncertain physical effects `NEEDS_REVIEW`.
- Results survive offline operation and are synced once without duplicate side effects.
- Mobile can create and dispatch a permitted offline task under a valid delegation grant when the ThinkPad is offline.
- An expired, revoked, out-of-scope, malformed, or replayed grant is rejected.
- A browser-only client cannot bypass native permissions or access privileged device functions.
- All task state transitions are auditable and reconcile with the canonical Core without silent overwrites.
- Device adapters can be replaced without changing the shared task protocol.
- Existing WRK-05/06 and D-01–D-04 acceptance requirements remain satisfied.

## 15. Open decisions before implementation

1. Exact D-03 offline delegation semantics: grant duration, operation classes, risk tiers, and owner confirmation requirements.
2. Whether Web Control Center becomes a first-class client alongside the current Aadhini OS Android app, or is initially only a shared UI embedded/hosted by it.
3. Whether mobile fallback Core is limited to task intake and dispatch, or also offers a defined subset of local memory/provider operations.
4. Exact first device vertical slice for integration testing.
5. Bike MCU/camera/controller selection after electrical and environmental survey.
6. Per-device local storage encryption and recovery/key-loss strategy.
7. Remote mesh transport and pairing topology after WRK-06 security review.

**Disposition:** Architecture direction approved by the Product Owner in conversation; this document is a draft proposal only. No canonical decision, WRK registry entry, implementation branch, production service, DB, key, port, or APK has been changed by this design text.
