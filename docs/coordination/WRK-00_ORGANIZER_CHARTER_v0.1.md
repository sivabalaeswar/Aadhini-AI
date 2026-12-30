# WRK-00 — Aadhini Multi-AI Organizer & Orchestration Framework

**Document:** Organizer Charter and Operating Protocol  
**Version:** 0.1 (continuity refresh)  
**Snapshot date:** 30 December 2026  
**Status:** Coordination baseline merged to main via PR #1 on 30 December 2026; consult CURRENT_STATUS.md and WRK_REGISTRY_v0.1.json for live state  
**Repository:** `sivabalaeswar/Aadhini-AI`  
**Branch:** `coordination/wrk-00-organizer`  
**Base:** `main`

---

## 1. Mission

Create one controlled coordination system that assigns suitable work to the available AI tools, tracks multiple Aadhini Work Packages (WRKs), collects implementation and review evidence, resolves conflicting outputs, and integrates verified changes into the existing Aadhini application ecosystem.

The purpose is to reduce repetitive user copy/paste and context loss. It is **not** to create a second product architecture or restart any existing repository.

## 2. Authority model

- **User / Product Owner:** Owns product priorities and materially consequential decisions.
- **ChatGPT / Aadhini Organizer:** Chief Coordinator, architecture and contract authority, WRK registry curator, reviewer synthesizer, troubleshooting lead, and final integration gatekeeper.
- **Specialist AI tools:** Contributors only. Their output is a proposal until independently verified.
- **GitHub:** Durable source of truth for committed project documents, code, branches, pull requests, and test workflows.
- **WRK documents:** Durable records of scope, decisions, assignments, risks, evidence, and completion status.
- **Chat history:** Working conversation only. It is not the sole project archive.

No specialist AI may silently override a confirmed architecture decision. Disagreements must be recorded and resolved against existing source, approved decisions, security requirements, and reproducible test evidence.

## 3. Repository boundaries

The machine-readable inventory and current WRK status are maintained in `docs/coordination/WRK_REGISTRY_v0.1.json`. This table records boundaries; it does not authorise code copying, merging or deletion.

| Repository | Responsibility | Coordination rule |
|---|---|---|
| `Aadhini-AI` | Platform architecture, Gateway/Core engineering, contracts, security and WRK coordination | Central home for the registry and first-read handoff. Not every prototype branch is production. |
| `Aadhini-OS` | Master Android app and modular Agents | Active branch is currently `develop`; inspect actual source rather than assuming architecture docs describe current runtime. |
| `Newavatar` | Separate NiRa companion / 3D avatar Android prototype | Separate app, not a module to merge into Aadhini-OS. Resolve WebView/cleartext/secret-handling blockers before live integration. |
| `NiRa-Android` | Earlier Freya/voice Android prototype | Preserve as legacy/reference; do not silently replace Newavatar or merge code. |
| `AaNira` | Private AmitAI-derived client and feature/bridge reference | Preserve; check upstream licensing and actual Core contract before code reuse. |
| `NiRa-2.0` | Modular NiRa architecture and migration planning | Planning/foundation only; its candidate-shell proposal does not silently supersede the current separate companion decision. |
| `Backup` | Git submodule index for selected legacy repositories | Submodule pointers are not a self-contained backup. |
| `Niraworld` | Separate Unity interactive NiRa world concept | Planning-only subsystem; not the Android companion app. |

**Accepted product boundary:** Aadhini-OS and NiRa are separate Android apps sharing one authenticated Aadhini Gateway/Core, identity, permission policy and canonical Universal Memory. Do not create competing brains or per-app canonical memory databases.

Preserve existing Core/platform/adapter boundaries. Before any change, refresh the active branch and commit and inspect actual code. A stale README, checkpoint or prototype does not override verified source state.

## 4. AI/tool capability and assignment matrix

Capacity labels are **operational planning estimates**, not published benchmark scores or guaranteed quota levels. Actual availability depends on account plan, model selection, context window, rate limits, connectors, and repository access.

| Tool | Best-fit role | Suitable workload | Do not make it responsible for |
|---|---|---|---|
| **ChatGPT — Aadhini Organizer** | Central coordinator and acceptance authority | WRK planning, architecture consistency, cross-repo reasoning, output comparison, failure triage, evidence review, handoff generation, GitHub coordination through connected tools | Automatically reading unconnected AI chats or claiming tests passed without evidence |
| **Codex** | Primary implementation agent when a repository-connected Codex workspace is available | Multi-file code changes, refactoring, test creation/execution, bug fixes, build troubleshooting, branch-based implementation | Final architecture approval or merging its own unreviewed work |
| **Gemini Pro** | Independent technical reviewer and complex-analysis specialist | Long-context repository analysis, architecture review, debugging hypotheses, test design, code review, alternative implementation proposals | Uncoordinated writes to the same files being edited by Codex |
| **Google Antigravity** | Parallel development agent in an isolated workspace | Independent feature implementation, browser/IDE-assisted validation, multi-step engineering tasks, proof-of-concept branches | Editing the same files/branch as another active implementer |
| **GitHub Copilot Free** | Inline coding assistant | Autocomplete, small functions, boilerplate, focused unit-test suggestions, local explanations | Large unsupervised WRKs or being treated as an independent reviewer |
| **Google AI Studio** | Model/API experimentation and prototype bench | Gemini API request/response experiments, prompt evaluation, structured-output tests, UI or API prototypes | Production source-of-truth changes without a reviewed PR |
| **Microsoft Copilot Free** | Research and documentation assistant | Official documentation lookup, technical comparisons, concise explanations, troubleshooting research | Production code ownership or authoritative Aadhini decisions |
| **Meta AI** | Creative/UX ideation and secondary opinion | Naming, interaction ideas, visual/UX alternatives, plain-language explanations | Security sign-off, architecture authority, or production-code acceptance |

### Independence warning

Gemini Pro and Google AI Studio may use related Google model technology; their answers should not automatically count as two independent reviews. A second opinion is useful, but source-level inspection and tests remain decisive.

### Availability rule

The Organizer may directly operate only tools and accounts actually connected in the current environment. For unconnected services, the user may bring the output into the Organizer, or the team may use a shared GitHub artifact/PR. Never claim automatic cross-chat orchestration unless a real integration has been configured and tested.

## 5. Current WRK allocation

The live status is maintained in `docs/coordination/WRK_REGISTRY_v0.1.json` and the first-read `CURRENT_STATUS.md`. This section is a concise coordination snapshot dated 30 December 2026.

| WRK | Current scope/status | Evidence / next gate |
|---|---|---|
| **WRK-00** | IN_PROGRESS — Organizer and continuity | Existing charter, registry, task/evidence templates and handoff were developed on `coordination/wrk-00-organizer` and merged to `main` via PR #1 (merge `77e49027b3881de70f474a501ff1a709462f2178`). External AI dispatch is not connected. |
| **WRK-02** | DONE — Aadhini-OS mapping deliverable | Report committed on Aadhini-OS `develop` at `7082305735cc64c8500b46df2ae5bca70f1f6295`. Live app-to-Core integration remains pending. |
| **WRK-03** | REVIEW — Decision source reconciliation | Broad decision archive exists on `wrk-05a-contract-reconciliation`; the previously referenced WRK-03 register filename was not found in the organizer branch tree. |
| **WRK-04** | IN_PROGRESS — Gateway G1 complete; G2 pending | Actions run 51651595490 succeeded for G1 mocked tests. Fresh read-only Termux runtime evidence is still required. |
| **WRK-05** | IN_PROGRESS — Gateway/Core contract remediation | Parent issue #3 and children #5–#10 are open. Final contract docs exist on remediation branches but need source/evidence review and acceptance. |
| **WRK-06** | IN_PROGRESS — Security/authentication/Android transport | Parent #12 and child #14 remain open; #13 is a source-only audit. Android Keystore native POC remains required; no production security sign-off. |

Do not mark work complete solely because a document or AI response says 'done'. Require the live issue/PR state, exact commit, validation output and device evidence applicable to the work package. Detailed dependencies and next actions belong in the registry and scoped reports rather than duplicate plans here.

## 6. Standard AI task-delegation packet

Every delegated task must contain all applicable fields:

1. **WRK ID and task ID**
2. **Objective and bounded scope**
3. **Source repository and exact base branch/commit**
4. **Required working branch**
5. **Allowed files/directories**
6. **Files/directories explicitly out of scope**
7. **Confirmed architecture decisions/contracts to preserve**
8. **Dependencies and assumptions that must be verified**
9. **Expected outputs** — code, tests, report, screenshots, logs, or PR
10. **Exact validation commands and acceptance criteria**
11. **Risk level and actions requiring approval**
12. **Handoff format** — changed-file list, diff/PR link, commit SHA, test results, known failures, unresolved questions

A task is not considered delivered when an AI merely says “done”. It is delivered when the expected artifacts and evidence are available.

## 7. Parallel-work and conflict-control rules

- Parallelize only tasks with independent file ownership or cleanly separated modules.
- Assign one active writer per file at a time.
- Every implementation agent works on its own named branch/worktree.
- Never ask two agents to independently commit changes to the same branch.
- Reviewers should normally inspect a snapshot/PR and return findings, not edit the same files.
- The Coordinator compares diffs, resolves conflicts, and controls integration order.
- Keep a dependency graph; do not start downstream work while required contracts are unresolved.
- Never merge directly to a protected/default branch as a shortcut.
- Keep existing UI freeze and repository boundaries intact.

## 8. Verification and integration gates

| Gate | Required evidence | Outcome |
|---|---|---|
| **G0 — Baseline** | Repository, branch, HEAD, clean/dirty state, runtime/tool versions | Baseline recorded |
| **G1 — Scope and contract** | Approved WRK scope, file ownership, API/data/security contracts | Task may be delegated |
| **G2 — Implementation review** | Diff, changed-file list, independent reviewer findings | Issues fixed or accepted with rationale |
| **G3 — Automated validation** | Exact test/build commands and raw pass/fail output | No unsupported pass claims |
| **G4 — Security/privacy** | Threat review, permission/approval checks, secret scan where relevant | No unresolved release-blocking security issue |
| **G5 — Integration/regression** | Integrated branch/commit, cross-module tests, compatibility evidence | Integration candidate |
| **G6 — Product Owner acceptance** | User-visible behavior and known limitations | WRK completed or explicitly deferred |

A failed gate returns the task to implementation/troubleshooting. A green unit test does not by itself prove live end-to-end or device integration.

## 9. Evidence record schema

For each task, record:

- WRK/task ID;
- assigned AI/tool and model/plan if known;
- repository, branch, base SHA and resulting SHA;
- files changed;
- PR/commit links;
- tests executed and raw results;
- build/device/runtime evidence where applicable;
- reviewer and findings;
- unresolved issues and risk;
- decision: accepted, changes requested, blocked, or deferred;
- next owner and next action.

Do not store API keys, passwords, tokens, private credentials, or sensitive personal data in WRK reports or GitHub.

## 10. WRK registry lifecycle

Permitted statuses:

- **PROPOSED** — discussed but not accepted into the active plan;
- **SCOPING** — source inspection and boundaries being established;
- **READY** — scope, dependencies and acceptance criteria agreed;
- **IN_PROGRESS** — assigned work underway;
- **REVIEW** — implementation submitted for review;
- **BLOCKED** — dependency, evidence, environment or decision prevents progress;
- **INTEGRATION** — approved changes being integrated and regression-tested;
- **DONE** — acceptance criteria and required evidence completed;
- **DEFERRED** — intentionally paused with reason and resume condition.

Each WRK must have one accountable coordinator, a current next action, and explicit blockers. “Done” means evidence-backed completion, not just completion of the AI conversation.

## 11. Chat continuity and recovery protocol

A new ChatGPT chat does not automatically inherit the entire prior chat or read unconnected AI sessions. Therefore:

1. Keep the WRK registry and approved decisions in version-controlled project documentation.
2. Update the handoff after each major milestone, architectural decision, integration, or blocker change.
3. Before a context transition, create a checkpoint containing current branch/commit, completed WRKs, active tasks, decisions, risks, pending user actions, and the exact next command/action.
4. Start the next Organizer chat with the latest handoff and supporting decision/audit records.
5. The new chat first verifies authoritative repository state; it must not assume a prior branch/commit is still current.
6. Resume from the latest incomplete action. Do not restart completed WRKs or ask for facts already in the handoff.

Suggested checkpoint command:

`Aadhini Organizer — Create Continuity Checkpoint`

Suggested new-chat instruction:

> Continue the existing Aadhini OS project as Aadhini Organizer. Read the latest WRK Master Handoff and the referenced decision/audit documents completely. Verify current GitHub repository and branch state before acting. Do not restart or redesign the project. Resume from the recorded next action, preserve repository boundaries and confirmed architecture decisions, and update the WRK registry and handoff after each significant milestone.

## 12. Automation maturity — honest capability levels

| Level | Capability | Current status |
|---|---|---|
| **L0 — Manual coordination** | User brings specialist outputs to Organizer; Organizer compares and records them | Available now |
| **L1 — Shared GitHub evidence** | Agents submit reports/PRs/branches; Organizer reviews through connected GitHub tools | GitHub connection verified; WRK-00 branch created |
| **L2 — Assisted orchestration** | Standard task packets, reusable prompts, issue/PR templates, automated CI evidence | Defined as next implementation target |
| **L3 — Automated multi-agent routing** | Tasks dispatched to multiple connected agents and results collected automatically | Not implemented or verified |
| **L4 — Continuous integration governance** | Automated policy gates, cross-repo compatibility checks and release evidence | Future target; requires implementation and testing |

Do not describe L2, L3 or L4 as operational until the corresponding integrations, workflows and tests are demonstrably live.

## 13. WRK-00 work breakdown and initial status

| Sub-WRK | Deliverable | Initial status |
|---|---|---|
| WRK-00.1 | AI capability matrix and tool allocation | **Baseline drafted** |
| WRK-00.2 | Shared WRK registry and lifecycle | **Schema defined; registry file to be maintained** |
| WRK-00.3 | AI task-delegation packet | **Baseline defined** |
| WRK-00.4 | Shared report/evidence format | **Baseline defined** |
| WRK-00.5 | Verification and acceptance gates | **Baseline defined** |
| WRK-00.6 | GitHub coordination workflow | **Connection verified; coordination branch created; charter, registry and templates committed; draft PR #1 open** |
| WRK-00.7 | Multi-WRK integration gate | **Baseline defined; automation not implemented** |
| WRK-00.8 | New-chat recovery and checkpoints | **Baseline defined; handoff update process remains operationally manual** |

## 14. Guardrails and explicit limitations

- Do not restart or redesign Aadhini OS, Aadhini Core, NiRa or BIK-E.
- Preserve the confirmed WRK-03 decisions and existing master handoffs.
- No assumption that separate consumer AI products share memory, credentials, sessions, repositories or hidden context.
- No unsupported claims that an AI ran tests, changed code, committed files or integrated an APK.
- No production secret exposure.
- No destructive data changes, production release, account/billing changes, sensitive automation, or consequential external actions without explicit user confirmation.
- Routine, low-risk, reversible documentation and test work may proceed within existing project boundaries.
- Continue one user-facing command batch at a time when direct device/Termux access is required. Prefer connected GitHub/IDE workflows when they are actually available.

---

## Current WRK-00 checkpoint

**Completed in this initialization step**
- Verified GitHub access and repository permissions for `sivabalaeswar/Aadhini-AI` and `sivabalaeswar/Aadhini-OS`.
- Confirmed `Aadhini-AI` default branch is `main` and its README provides a `docs/` documentation structure.
- Created isolated documentation branch `coordination/wrk-00-organizer` from `main`.
- Committed the Organizer charter, machine-readable WRK registry, AI task packet template, and work evidence template. These are documentation-only changes and do not modify application source code.

**Still pending**
- Review draft PR #1 and confirm the long-term home for cross-repository coordination documentation.
- Confirm practical access/quota for Codex and Antigravity in the user's working setup before assigning implementation tasks.
- Complete WRK-00 verification/acceptance-gate operationalization and integration-gate workflow.
- Continue WRK-04 baseline and Core/Bridge verification.
- Define WRK-05 and WRK-06 only after inspecting authoritative project state.

**Next action**
Review draft PR #1. Then use the shared registry and task/evidence templates to coordinate WRK-04 and assess safe automation options.
