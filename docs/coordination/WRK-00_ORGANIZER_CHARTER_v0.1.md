# WRK-00 — Aadhini Multi-AI Organizer & Orchestration Framework

**Document:** Organizer Charter and Operating Protocol  
**Version:** 0.1  
**Snapshot date:** 28 December 2026  
**Status:** Initial coordination baseline committed; draft PR #1 open  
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

| Repository | Responsibility | Coordination rule |
|---|---|---|
| `Aadhini-OS` | Android master application and UI/Agents | Preserve frozen UI and existing product boundaries. Do not use it as a substitute for Core. |
| `Aadhini-AI` | Aadhini AI platform, Gateway/Core engineering and technical documentation | Current WRK-00 coordination documents are staged here under `docs/coordination/`. |
| `Newavatar` | Separate NiRa companion application repository | Treat as a separate client consuming shared Core services; do not merge it into Aadhini-OS. |
| Other adapters/subsystems | For example BIK-E | Keep behind documented contracts and separate ownership. |

Preserve the existing dependency direction: `aadhini-android → aadhini-platform → aadhini-core`. Inspect the latest repository state before relying on any older branch or handoff description.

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

## 5. Initial WRK allocation

| WRK | Current scope/status | Primary implementation | Independent review | Coordinator |
|---|---|---|---|---|
| **WRK-00** | Multi-AI Organizer and orchestration framework; active | ChatGPT Organizer; GitHub documentation workflow | Gemini Pro reviews the framework; Copilot may assist with small templates | ChatGPT |
| **WRK-03** | Architecture decision register; decision phase complete | No implementation assigned by this record | Existing decisions remain the governing contract | ChatGPT |
| **WRK-04** | Gateway G1 audit; initial read-only audit complete. Baseline tests and current Core/Bridge contract verification remain pending | Codex when repository workspace is available; otherwise assign implementation only after inspecting the real local baseline | Gemini Pro; Copilot only for small test suggestions | ChatGPT |
| **WRK-05** | Not formally scoped | Not assigned | Not assigned | ChatGPT |
| **WRK-06** | Not formally scoped | Not assigned | Not assigned | ChatGPT |

WRK-05 and WRK-06 must not be treated as confirmed names or scopes merely because earlier planning discussed possible Core/Memory and Android/Security themes. Inspect project state, dependencies and existing work before defining them.

### WRK-04 immediate next action

Collect the already-requested read-only Termux baseline from `~/Aadhini-AI`:
- current branch;
- current HEAD commit;
- working-tree status;
- Python version;
- Gateway unit-test output.

Then inspect the current checked-out Core and Bridge routes/contracts. Do not start source modifications until the actual baseline and contract mismatch are understood. Do not ask the user to repeat output already supplied.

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
