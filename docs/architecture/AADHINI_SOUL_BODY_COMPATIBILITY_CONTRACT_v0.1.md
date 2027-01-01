# Aadhini Soul & Body Compatibility Contract v0.1

**Status:** Draft architecture contract under Aadhini-AI PR #31.  
**Date:** 1 January 2027  
**Purpose:** Keep Aadhini's intelligence and authority independent of any particular device, UI, operating system or host.  
**Authority:** Subordinate to mainline D-01–D-04, WRK-05 contracts and WRK-06 security design. This document does not override them or authorize runtime integration/deployment.

## 1. Core decision

Aadhini has one logical **Soul** and multiple replaceable **Bodies**.

- The Soul is the device-independent intelligence and authority plane: identity, policy, reasoning/orchestration, conversations, canonical memory, task/schedule/approval authority, provider routing, capability policy and audit metadata.
- A Body is a presentation and execution endpoint: Android phone, tablet, Windows laptop, browser/PWA, NiRa avatar client, TV or future vehicle/edge device.
- A Body may render, collect input, expose approved local capabilities and execute explicitly authorized local work. It does not become a second canonical brain or memory authority.
- A new Body must connect through a versioned contract and adapters; it must not require a fork of Soul logic.

## 2. Logical boundary

```text
                 BODY CLIENTS
 Android | Tablet | Windows | Web/PWA | NiRa Avatar | Edge/Bike
                         |
              Presentation + Input Adapter
                         |
              Device Capability Adapter
                         |
             Authenticated Versioned Gateway
                         |
                  AADHINI SOUL / CORE
       Identity | Policy | Reasoning | Providers
       Conversations | Universal Memory | Tasks
       Schedules | Approvals | Device Registry
       Idempotency | Reconciliation | Audit
                         |
             Canonical encrypted Core store
```

Gateway remains stateless. Core remains the sole canonical authority. Device adapters are not allowed to write the canonical store directly.

## 3. Stable Soul services

The following responsibilities are device-independent:

1. **Identity:** stable owner/account and device identities, scoped sessions and revocation.
2. **Conversation:** conversation IDs, history policy and one-turn/sticky mode semantics per D-01.
3. **Universal Memory:** canonical memory API, scope, provenance, expiry, promotion and deletion per D-02.
4. **Reasoning and provider orchestration:** model/provider selection, fallback and policy enforcement; provider credentials remain Core-side.
5. **Task authority:** global task IDs, lifecycle, schedules, approvals, policy and authoritative outcomes per D-03.
6. **Security:** authenticated requests, request IDs, idempotency, deadlines, replay prevention, key lifecycle and metadata-only audit per D-04/WRK-05/06.
7. **Capability policy:** decide whether a requested capability is permitted, whether local runtime permission is present, and whether owner approval is required.
8. **Reconciliation:** ingest durable device events and reconcile their evidence into canonical history.

These services expose contracts, not platform APIs. No Android Activity, Windows COM, browser DOM, bike GPIO or vendor SDK may be imported into the Soul domain layer.

## 4. Body contract

Every Body implements the applicable subset of these versioned interfaces:

- `SessionPort`: establish/end a scoped session; report authenticated principal and device identity.
- `ConversationPort`: submit user input, receive structured response/events, preserve conversation and request IDs.
- `MemoryPort`: read/write only through authorized Core APIs; expose provenance and scope; never use browser/local device storage as canonical memory.
- `CapabilityPort`: publish a signed/versioned capability manifest with capability IDs, schema versions, permission state and availability.
- `TaskPort`: receive only authorized typed task envelopes; persist local claim/journal before acknowledging acceptance; report progress and evidence.
- `ApprovalPort`: display Core-issued approval requests and return owner decisions without manufacturing approvals locally.
- `EventPort`: deliver correlated status/events with bounded buffering and replay-safe cursors.
- `HealthPort`: report liveness, readiness, degraded capabilities and explicit stop state.
- `PresentationPort`: render chat, voice, avatar, dashboard or device-specific controls without owning business policy.

A Body may omit unsupported ports. Unsupported capability means unavailable, not simulated success.

## 5. Capability model and permissions

Each capability declaration includes:
- stable capability ID and schema version;
- device ID, adapter name/version and platform build;
- input/output schema and parameter bounds;
- required OS permissions and current permission state;
- risk class (read-only, reversible, consequential, safety-critical);
- offline eligibility and delegation requirement;
- timeout, cancellation and recovery behavior;
- evidence fields and redaction rules.

Core policy and owner approval govern application authority. The OS governs platform runtime permissions. A local adapter cannot elevate either. No arbitrary shell/PowerShell/CMD/eval/exec capability is part of the contract. Safety-critical vehicle actuation is excluded.

## 6. Canonical request and event envelope

All cross-boundary messages are versioned and correlated.

Request minimum fields:
- `contract_version`
- `request_id` (stable across retries)
- `conversation_id` when conversational
- `device_id` and authenticated principal context
- `capability_id` and `schema_version` when invoking a capability
- `created_at`, deadline/remaining budget
- typed payload and canonical payload hash

Event minimum fields:
- `event_id`, `request_id`, `task_id` when applicable
- `device_id`, contract/schema version
- monotonic device sequence or durable cursor
- event type, timestamp, bounded payload and evidence hash

WRK-05E remains authoritative for the 60-second end-to-end deadline, at most two safe retries after the initial attempt, same request ID on retries, same ID/different binding -> HTTP 409, and Core-owned durable idempotency. This document does not relax those rules.

## 7. Offline behavior

- A Body may cache non-authoritative presentation state and unsent drafts.
- Canonical memory and global task authority remain in Core.
- An already accepted task may continue offline only with a valid bounded signed delegation/lease and local policy.
- The Body must durably journal acceptance before acknowledging it.
- Unknown side-effect outcome becomes `NEEDS_REVIEW`; never blindly replay.
- Events remain in a durable outbox until Core acknowledges ingestion.
- Reconnection uses authenticated sync, event IDs, hashes and conflict quarantine.
- Offline mode must visibly distinguish local draft, queued, delegated, accepted, running, completed and needs-review states.

## 8. Versioning and compatibility

- Soul API, Body contract, capability schemas and event schemas are versioned independently.
- Use explicit supported-version negotiation; unknown security-critical versions fail closed.
- Additive optional fields may be backward-compatible only when schema rules define them.
- Breaking changes require a new major contract version and a documented migration window.
- A Body must declare tested contract versions and capability versions at registration.
- Core may disable a stale or revoked adapter without disabling other Bodies.
- No adapter may silently reinterpret a capability or downgrade authentication.

## 9. Body-specific adapters

| Body | Presentation adapter | Capability adapter examples | Boundary |
|---|---|---|---|
| Motorola / Android | Native shell or WebView Control Center | Android permissions, notifications, sensors, local audio | Android runtime permissions remain OS-owned |
| ThinkPad / Windows | Browser/PWA or desktop shell | Approved files/apps, session worker, local device APIs | User-session GUI work stays outside privileged service context |
| Tablet | Same responsive Control Center | Tablet-supported Android capabilities | No assumption of 24/7 background execution |
| Browser/PWA | Shared responsive UI | Browser-supported, explicitly granted capabilities | No canonical memory or privileged OS access in UI storage |
| NiRa avatar | Separate 3D/voice presentation | Voice/avatar rendering and user input | Separate app, same Soul and canonical memory |
| Bike/edge | Minimal display/telemetry UI | Read-only sensors, recording/diagnostics | No throttle, brake, steering or ECU write authority |

## 10. Conformance test suite

A Body is not compatible merely because it can display a chat screen. It must pass the applicable tests:

1. contract-version negotiation and rejection of unsupported critical versions;
2. authenticated identity and device binding;
3. request ID preservation, duplicate replay and payload-conflict rejection;
4. deadline propagation and cancellation;
5. canonical memory access only through Core API;
6. capability manifest schema, permission denial and revocation;
7. approval required/denied/expired/replayed cases;
8. offline journal recovery, event deduplication and sync conflict quarantine;
9. stop/cancel behavior and unknown-outcome handling;
10. privacy redaction and no sensitive payload in telemetry;
11. accessibility and responsive presentation checks for UI Bodies;
12. adapter failure isolation and degraded health reporting.

The conformance suite must use synthetic data and disposable stores. Physical-device acceptance is separately recorded per device/runtime and is not implied by CI.

## 11. Current implementation disposition

- This is a design contract only; no runtime interface or adapter is claimed implemented by this document.
- Existing Aadhini-OS remains the master Android app; NiRa remains a separate companion app.
- WRK-05 Core authority and WRK-06 security gates remain prerequisites for protected runtime integration.
- PR #31 remains draft/open. No merge, deployment, host migration, service/port change, production DB/key change or APK rollout is authorized here.
- Body selection is intentionally deferred. The contract is the compatibility test that future candidate Bodies must satisfy.

## 12. Acceptance criteria

- One Soul owns identity, policy, reasoning orchestration and canonical memory.
- Bodies are replaceable clients/adapters, not independent brains.
- No Body writes canonical memory or authoritative task state directly.
- Capability permissions, approvals, delegation and audit remain explicit and enforceable.
- Request/event identity and versioning survive transport and device changes.
- Offline behavior is durable, bounded, visible and conflict-safe.
- A new Body can pass conformance without changing Soul domain logic.
- Security, runtime and physical-device evidence is separately classified; no design-only claim is reported as implementation complete.
