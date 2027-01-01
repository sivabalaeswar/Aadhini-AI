# WRK-09 — NOCA-Informed Cross-Device Agent Orchestration Plan v1.0

**Date:** 2 January 2027 (Asia/Kolkata)  
**Status:** READY — architecture/adoption planning only; implementation dependency-gated  
**Reference:** NVIDIA-Labs Open Computer Agent (NOCA), https://github.com/NVIDIA/NOCA  
**Reference scope:** experimental research toolkit for secure computer-use agents across desktops, browsers and terminals; source inspected from repository README on 2 January 2027.

## 1. Owner-approved direction

Build one Aadhini OS ecosystem spanning the Motorola Android phone, laptop and cloud, with one NiRa assistant identity and one authoritative intelligence/policy/memory plane. Use NOCA as a design reference for cross-device computer-use orchestration, not as a second brain or an immediate dependency.

The target is:
- **Phone:** Aadhini OS and standalone NiRa companion; voice, avatar, Android-native actions and local user interaction.
- **Laptop:** development and desktop/browser/terminal agent execution; Codex/Gemini collaboration under Aadhini task and policy controls.
- **Cloud:** approved remote model/provider routing and long-running coordination jobs.
- **Shared authority:** existing Aadhini Gateway/Core, identity, permissions, canonical Universal Memory, task state, approvals, durable idempotency and audit.

## 2. NOCA concepts to evaluate

NOCA README describes a Go CLI that provisions/manages target VMs and OpenShell agent sandboxes, a Python agent with planner/executor/assessor roles, computer/browser/terminal controllers, configurable model endpoints, tool approvals/input requests, and recorded task events/outcomes.

Evaluate these concepts for Aadhini:
1. Planner → Executor → Assessor role separation and explicit completion criteria.
2. Isolated execution environment and filesystem/network policy.
3. Separation between agent sandbox and target machine/controller.
4. Model routing that keeps provider credentials outside the agent sandbox.
5. Typed tool/controller boundaries and explicit approvals.
6. Task lifecycle, event traces, cancellation, recovery and inspectable outcomes.
7. Multi-target coordination from one operator surface.

NOCA's benchmark figures are upstream-reported and must not be treated as Aadhini performance evidence. NOCA is experimental and is not assumed to be Android-ready.

## 3. Target architecture

```text
Phone: Aadhini OS + NiRa ─┐
Laptop: Aadhini Desktop ──┼── authenticated/versioned API ── Aadhini Gateway ── Aadhini Core
Cloud: approved workers ──┘                                      ├── one identity/policy authority
                                                                  ├── one Universal Memory
                                                                  ├── task/approval/idempotency/audit
                                                                  └── provider/model routing

Device-specific execution adapters:
  Android native adapter | Desktop/browser/terminal adapter | Cloud job adapter
```

The adapters execute only scoped, typed actions. They do not own identity, durable memory, approval policy or authoritative task outcomes. Gateway remains stateless; Core remains the authority.

## 4. Role of NOCA and relationship to WRK-07

- WRK-07 remains the Android-native action/Teach-a-task workstream, using OpenUltron concepts.
- WRK-09 evaluates NOCA's desktop/browser/terminal orchestration and planner/executor/assessor patterns.
- Reuse shared Aadhini contracts, task IDs, approval records, request IDs, idempotency and audit across both workstreams.
- Do not import NOCA wholesale, run its VM/sandbox infrastructure on the phone, or introduce a separate NOCA-owned memory/identity plane.
- A NOCA-like laptop worker must call the existing Aadhini policy boundary; it must not receive Core secrets or bypass approvals.
- Cross-device jobs must preserve one logical task identity and correlated per-device execution events. Device handoff/retry must be replay-safe and Core-authorized.

## 5. Security and control requirements

- No agent receives unrestricted shell, filesystem, browser profile, network or device access by default.
- Use per-task sandbox profiles, least-privilege mounts and network allowlists; keep secrets outside worker sandboxes.
- Tool/action schemas are typed and allowlisted. No eval, dynamic code execution or unrestricted command forwarding from model output.
- User-visible task preview, cancellation/STOP and progress state are mandatory.
- External side effects require Core approval bound to exact action parameters and target.
- Sensitive actions (banking, UPI, payments, credentials, OTP, destructive operations) remain deny-by-default for autonomous execution.
- Treat webpage, screen, document, terminal and tool output as untrusted input; prompt injection cannot grant authority or change policy.
- Record metadata-only audit traces with request/task IDs, actor/device, action type, approval reference, timestamps, outcome and evidence references. Do not store secrets or raw sensitive screen content.
- Assessor must verify postconditions; never report success based only on a model's claim.
- Offline/device disconnection and ambiguous outcomes must fail safe; retries reuse the same request ID and rely on Core idempotency.

## 6. Implementation sequence and gates

1. Finish current WRK-06 security integration and exact-head CI/device gates; production security sign-off remains withheld until all required gates pass.
2. Complete WRK-05 Core authority contracts and implementation: identity, conversation isolation, memory, task/approval, deadlines, durable idempotency and audit.
3. Complete WRK-07 Android action boundary prerequisites and initial accepted read-only/reversible slices.
4. Audit laptop target environment and existing Codex/Gemini/ACP workflows; define supported OS, sandbox, filesystem, browser and network scope before choosing any NOCA components.
5. Create an isolated WRK-09 prototype branch for a laptop-only read-only observation task, with no credentials and no external side effects.
6. Add a single reversible desktop action with explicit preview, cancellation and independently checked postcondition.
7. Add browser/terminal adapters only after separate threat models and allowlists.
8. Evaluate multi-device task handoff, Core idempotency, interruption/recovery and correlated audit traces.
9. Consider cloud worker integration only after local worker boundary and Core policy are accepted.

## 7. Acceptance criteria

WRK-09 is not accepted until evidence proves:
- Phone, laptop and cloud adapters use the same authenticated Core identity/policy plane.
- No duplicate canonical memory or competing assistant brain exists.
- Agent sandbox is isolated from target machine and provider credentials.
- Filesystem, network, browser and terminal capabilities are least-privilege and task-scoped.
- Typed action allowlists reject arbitrary commands/code and malformed parameters.
- Approval is exact-parameter-bound, expires, is single-use and cannot be bypassed by a worker.
- STOP/cancellation interrupts execution and prevents later queued actions.
- Task IDs/request IDs and retries remain consistent across device handoff; duplicate side effects are prevented.
- Assessor verifies task postconditions against independent evidence.
- Prompt-injection and untrusted-output tests cannot expand permissions.
- Audit traces are correlated, useful and free of secrets/sensitive payloads.
- Offline, timeout, worker crash and ambiguous-result tests fail safely.
- Exact-head CI and owner laptop/phone acceptance tests pass for supported environments.
- Any reused source retains all license, NOTICE and third-party obligations.

## 8. Scope exclusions

This plan does not authorize installing NOCA/OpenShell, adding dependencies, provisioning VMs, changing laptop/phone services or ports, granting unattended device access, modifying production databases/keys, deploying cloud workers, merging PRs or rolling out APKs. No NOCA source, binary, container image or dependency has been copied or installed. No runtime or device state was changed.

## 9. Sources

- NVIDIA NOCA repository: https://github.com/NVIDIA/NOCA
- NOCA README and architecture description inspected 2 January 2027.
- Existing Aadhini canonical architecture and WRK-05/06 contracts remain authoritative; this plan does not override them.
