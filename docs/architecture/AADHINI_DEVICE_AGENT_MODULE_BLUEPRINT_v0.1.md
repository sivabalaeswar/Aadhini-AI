# Aadhini Device Agent & Module Blueprint v0.1

**Status:** Draft engineering blueprint under architecture proposal PR #31.
**Date:** 1 January 2027
**Parent:** AADHINI_OFFLINE_FIRST_DEVICE_MESH_REPLAN_v0.1.md
**Scope:** Logical modules, interface boundaries, provisional hardware classes and validation gates. Not a purchase list, wiring diagram, or authorization to connect hardware to a vehicle.

## 1. Design rules

1. Each device runs a platform-appropriate Agent; the shared task and capability protocol remains platform-neutral.
2. Separate Agent runtime, device adapters, hardware drivers, local journal, and transport. A failure in one sensor or adapter must not crash the Agent supervisor.
3. Local task state is durable before acknowledgement. An accepted task continues locally if Central Core/network connectivity disappears.
4. Commands are typed, allowlisted, parameter-bounded and permission-checked. No arbitrary shell or unrestricted OS control API.
5. Offline execution requires a valid signed delegation grant. No grant means draft/queue/refuse, not silent authorization.
6. Device-reported completion is evidence from the target Agent; Central Core reconciles it into canonical history.
7. Begin with read-only and reversible operations. No safety-critical vehicle actuation.
8. Exact module models are selected only after electrical, environmental, platform and supply compatibility checks.

## 2. Device overview

| Device | Planned role | Agent | First implementation scope |
|---|---|---|---|
| ThinkPad E495, Windows 11, Ryzen 5, 8 GB RAM | Initial Central Host + Windows endpoint | Aadhini Central Runtime + Windows Agent | Core services, local durable state, web UI hosting, approved Windows file/app workflows |
| Motorola Edge 60 Pro, Android 17 | Primary mobile Control Center + offline fallback | Native Android Agent | Pairing, local task intake, secure journal, notifications, supported Android/Bluetooth/USB operations |
| Realme Pad Mini | Secondary Android endpoint | Android Agent | Status, control UI and supported local tasks; no assumed 24/7 background guarantee |
| Hero Passion Pro (owner-described BS6; year/variant to verify) | Sensor/recording edge device | Bike Agent + optional camera controller | Read-only RPM/voltage/distance/sensor telemetry, alerts and recording |
| 50-inch Smart TV (currently reported broken) | Future display/media endpoint | TV Agent or vendor-supported adapter | Deferred until TV model, OS and repair state are known |

## 3. Shared Agent software modules

| Module | Responsibility | Must not do |
|---|---|---|
| Agent Supervisor | Start/stop modules, health, crash isolation, version negotiation | Run arbitrary network commands |
| Device Identity | Per-device identity, key access, pairing and revocation | Export private keys or share one global key |
| Capability Registry | Advertise typed operations, schemas, limits and permissions | Claim unsupported capabilities |
| Task Receiver | Validate envelope, grant, target, expiry and idempotency | Start operation before durable claim |
| Local Policy Gate | Check cached delegation, risk tier and local permission | Widen Core-issued authority |
| Execution Adapter | Invoke narrow OS/hardware API and collect result | Report success before verified result |
| Durable Journal | Persist task state/events/result metadata and resume cursor | Store secrets or private content in logs |
| Sync Manager | Resume upload/download, acknowledge events, quarantine conflicts | Overwrite conflicting evidence |
| Resource Manager | Storage quota, battery/thermal/network constraints | Continue outside declared resource limits |
| Diagnostics | Health, version, safe error codes, redacted logs | Include API keys, raw memory or sensitive payloads |

Suggested language-neutral interfaces: Agent start/stop/health; Identity getDeviceIdentity/verifyGrant; Capabilities list/describe; TaskReceiver accept/cancel; Executor execute/recover; Journal append/pendingSync/ack; Sync push/pull/reconcile. Transport must not change task semantics.

## 4. ThinkPad Central Host + Windows Agent

### Runtime modules
- Central API/Gateway: authenticated client API, schema validation, rate/deadline handling and routing.
- Core: identity, policy, canonical task registry, schedule/approval authority, memory and result reconciliation.
- Device Registry: paired devices, key fingerprints, Agent versions, capabilities, last-seen and revocation state.
- Task Router: capability matching, target selection, dispatch, lease/deadline and retry policy.
- Sync Service: durable event ingestion, per-device cursors, conflict quarantine and acknowledgements.
- Web Control Center: responsive UI/PWA assets; no direct DB access.
- Windows Agent: separate local worker for supported file, process, app and Office automation.
- Health/Recovery: startup checks, graceful shutdown, backup/restore and service recovery.

### Deployment and resources
- ThinkPad E495 is the initial host, not a permanent architectural dependency. Package the Central Runtime so a future Mini PC/server can replace it.
- Detect Windows sleep, lid-close, update/reboot, battery and network changes. A host outage must not cancel tasks already accepted by another Agent.
- Do not make a local LLM mandatory on the E495. Keep Core/API, persistence, web serving and Agent workers lightweight.
- Measure actual RAM, CPU, disk free space, thermal behaviour and idle/load power before setting service limits.
- Treat 8 GB RAM as a constraint; do not promise multiple heavy models or large local inference.
- Windows capability groups: file operations within approved roots; Excel/workbook workflows with backup-copy tests; app automation through documented APIs; system diagnostics. No arbitrary remote PowerShell/cmd execution in the normal Agent API.

## 5. Motorola Android Agent + local fallback

Native modules:
- Android Identity: Keystore-backed device key, pairing and revocation state.
- Task Store: encrypted app-private durable database for claims, events, pending results and offline grants.
- Task Intake: accepts authenticated owner actions and valid offline grant scope.
- Android Capability Adapters: notifications, intents, supported file picker/SAF, Bluetooth, USB and approved app integrations.
- Execution Worker: WorkManager for deferrable work; foreground service only when Android policy and user-visible notification requirements allow it.
- Sync Client: authenticated Core sync, retry-safe upload and conflict state.
- Local UI Bridge: narrowly scoped native interface; no broad JavaScript bridge or arbitrary method invocation.

Offline limits:
- New offline tasks must fit a valid signed grant and local permission.
- If the phone cannot reach the target device, queue as pending and clearly show that it has not been accepted.
- Android may stop background work; do not promise uninterrupted execution for arbitrary apps.
- Mobile storage is a journal/cache, not a second unrestricted canonical memory database.
- The Realme Pad Mini uses the same Agent design, but Bluetooth, USB host, GPS, Android version, background limits and storage must be checked on the actual tablet.

## 6. Bike Agent hardware architecture

Logical blocks:

    Bike 12V system
       -> fuse + reverse-polarity + transient protection
       -> automotive-tolerant DC/DC regulator
       -> controller/MCU + watchdog + local storage
       -> sensor input conditioning/isolation
       -> BLE/Wi-Fi link to paired phone
    RPM Hall sensor / ultrasonic / INA219 / optocoupler -> conditioned inputs
    Front/rear cameras -> preferably a separate dashcam/SoC recorder

### Existing candidate sensors

| Candidate | Intended use | Interface | Required validation |
|---|---|---|---|
| Linear Hall-effect sensor | Non-contact RPM pulse pickup | Digital pulse input with filtering | Safe mounting, trigger geometry, max pulse rate, noise and weather protection |
| Waterproof ultrasonic sensor | Nearby obstacle/distance alert | Trigger/echo or model-specific | Exact voltage, echo level, range, rain/spray, vibration and false triggers |
| INA219 | Auxiliary voltage/current telemetry | I2C | Bus-voltage rating, shunt placement, low-side impact, transient protection and calibration |
| PC817 optocoupler | Isolated detection of a suitable switched signal | Digital input | Input resistor/current, isolation, response time and source voltage |
| ADS1115 ADC | Optional analogue inputs | I2C | Deferred until analogue sensor needs and sampling rate are known |

These are candidates, not confirmed compatible installations. INA219 and hobby ultrasonic boards are not automotive transient-protection devices. Never connect a raw module directly to an unknown bike circuit.

### Controller and camera selection
- ESP32-S3 class controller is one candidate for BLE/Wi-Fi, GPIO and low-cost local control. It is not an automotive-qualified ECU; protect it from supply transients, heat, moisture and vibration.
- A dedicated dashcam/camera SoC is preferred for front/rear video encoding and storage. Do not assume the sensor MCU can reliably encode two camera streams.
- Select the controller only after documenting GPIO, ADC, interfaces, low-power mode, temperature range, watchdog, supply and software support.
- Camera subsystem should own its power, storage, timestamps, loop recording and safe file finalization. Bike Agent receives clip metadata, hashes, health and event markers.
- Define retention, overwrite policy, storage health and owner-controlled export before continuous recording.

### Electrical safety gate
Before any bike wiring:
1. Confirm exact model/year/variant and obtain reliable service wiring documentation.
2. Measure battery voltage at rest, during cranking and while charging; record ignition-off current and accessory current budget.
3. Identify a safe fused accessory feed. Do not tap ECU, ignition coil, ABS, brake or other safety-critical circuits.
4. Design reverse-polarity, transient/load-dump, overcurrent, undervoltage and thermal protection.
5. Use sealed connectors, strain relief, abrasion protection, vibration-resistant mounting and suitable enclosure.
6. Add brownout detection and controlled shutdown; avoid draining the starter battery when parked.
7. Bench-test with a current-limited supply before installation.
8. Keep initial vehicle operations read-only. No throttle, brake, steering, ECU write or engine control.

## 7. Smart TV Agent

The TV is reported broken and its brand/model/OS are unknown. Keep this module DEFERRED. After repair/identification, inspect vendor-supported APIs such as Android TV/Google TV, Tizen, webOS, HDMI-CEC or documented local network control. Initial functions should be limited to supported status, power/media/volume and launch intents. Never assume unrestricted TV OS access.

## 8. Capability and permission manifest

Each Agent publishes a signed/versioned manifest containing device ID, Agent version, capability ID/version, parameter schema and bounds, risk tier, required local permission, supported offline grant class, resource constraints and result schema. Core routes only to compatible manifests. Unknown capability versions are rejected or negotiated down to a documented compatible version.

## 9. Local persistence and recovery

Minimum per-Agent records:
- device_state: device ID, Agent version, key reference, last health and revocation snapshot.
- offline_grants: signed grant, issuer, scope, expiry and revocation/version metadata.
- task_claims: task ID, request ID, capability, payload hash, target and durable acceptance state.
- task_events: append-only event ID, task ID, sequence, timestamp, state, result/error code and integrity hash.
- task_results: result metadata, content hashes and local artifact references.
- sync_cursor: last Core-acknowledged sequence and retry metadata.

Encrypt sensitive local records; use Android Keystore on Android. Windows key protection must be separately designed and verified. Bike storage needs a protected local key strategy; do not put reusable secrets in firmware plaintext. A corrupt journal enters recovery/quarantine, not silent reset.

## 10. Cross-device verification scenarios

1. Core online: task -> target Agent durably accepts -> executes -> journals result -> syncs -> Core acknowledges.
2. Core disconnects after target acceptance: target completes locally and retains result.
3. Core disconnects before target acceptance: sender shows pending dispatch; no fake running/success state.
4. Target restarts during safe resumable work: Agent resumes from durable checkpoint.
5. Target restarts after uncertain physical effect: mark NEEDS_REVIEW, do not blindly repeat.
6. Duplicate task delivery: same identity/payload replays stored state; same ID/different payload is rejected.
7. Offline mobile task with valid grant: dispatch only to permitted reachable target; journal and sync after Core returns.
8. Expired/revoked/out-of-scope grant: reject.
9. Sync response lost after Core commit: resend same event IDs and receive stable acknowledgement.
10. Revoked device: reject future authenticated operations and quarantine unsynced evidence according to recovery policy.
11. Low battery, thermal limit, storage full, clock drift and network loss: safe status/error, no false success.
12. Bike power interruption: protect starter battery; recording file is finalized or marked recoverable/corrupt, telemetry restarts safely.

## 11. Workstream decomposition proposal

Do not add these as canonical registry entries until architecture and authority decisions are accepted:
- AGENT-00: Shared Agent protocol, capability manifest and simulator.
- AGENT-01: ThinkPad Central Host runtime and Windows Agent.
- AGENT-02: Android Agent and constrained mobile offline fallback.
- AGENT-03: Durable task journal, event sync and conflict reconciliation.
- AGENT-04: Bike power/sensor bench prototype and read-only telemetry.
- AGENT-05: Separate camera recorder integration.
- AGENT-06: Tablet Agent validation.
- AGENT-07: TV adapter (deferred until TV identification/repair).
- AGENT-SEC: Pairing, revocation, offline delegation and cross-device transport security, coordinated with WRK-06.

## 12. Acceptance gates

- Every device has tested identity and capability manifest.
- No Agent acknowledges task acceptance before durable claim.
- Accepted tasks survive Central Host/network loss and safe restart.
- Offline mobile dispatch requires a valid signed scope-limited grant.
- Duplicate delivery cannot repeat a non-idempotent side effect.
- Event sync is resumable and conflict-safe.
- OS permissions are checked at the target device immediately before operation.
- Bike telemetry passes a bench test with protected power and no safety-critical wiring.
- Exact hardware models, wiring, power budget, storage and enclosure are documented before installation.
- UI clearly distinguishes queued, accepted, running, completed, failed and needs-review.

## 13. Open hardware facts

- Bike exact model/year/variant and wiring diagram.
- Bike battery and charging measurements, accessory power availability and safe mounting locations.
- Exact Hall, ultrasonic, INA219 and optocoupler board variants and supply/logic levels.
- Camera resolution/frame rate, retention days, storage medium and independent recorder selection.
- ThinkPad exact CPU SKU, RAM configuration/upgrade ceiling, disk capacity/health, battery and sleep configuration.
- Motorola and Realme tablet Android versions, supported Bluetooth/USB capabilities and background behaviour.
- TV make/model/OS and repair status.

**Disposition:** Blueprint draft only. No physical hardware has been ordered, wired, powered, flashed or installed. All bike operations remain read-only by design.
