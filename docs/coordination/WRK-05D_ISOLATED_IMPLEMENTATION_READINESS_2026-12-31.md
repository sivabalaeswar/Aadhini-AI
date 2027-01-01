# WRK-05D — Isolated Implementation Readiness & Source Gate Checkpoint

**Date:** 31 December 2026 (Asia/Kolkata)  
**Workstream:** WRK-05D — Core-owned Tasks, Schedules & Approvals  
**Disposition:** Design and supplied-source review complete; isolated implementation readiness remains **BLOCKED pending a reproducible Core source/worktree mapping and WRK-06 security gate**. The fresh file-content hash gate passed on 1-Jan-2027. This is not an implementation completion report.

## 1. Authority and constraints

The canonical WRK-05 baseline and WRK-05D contract remain binding. Core is the sole authority for task/schedule/approval state, lifecycle, approval verification, idempotency and authoritative outcomes. Gateway is stateless; Bridge is advisory/legacy only; Android owns OS permission checks and allowlisted execution adapters.

The canonical baseline explicitly states that it is not implementation authorization and lists source/security evidence gates. The WRK-05F plan requires isolated branches, Tier 1 mocked tests, Tier 2 ephemeral loopback HTTP, Tier 3 disposable fixtures/copies and a separately approved Tier 4 physical-device pilot. No live services, production ports or live databases may be used in Tier 1–3.

## 2. Fresh owner-supplied source identity

The owner supplied read-only Termux metadata and hashes on 31-Dec-2026:

| Source | Path | SHA-256 |
|---|---|---|
| Gateway | `/data/data/com.termux/files/home/Aadhini-AI/gateway_server.py` | `b295ae53e70d4ec244739dab7c7ceb76b46b342cf6f6b9c7a6bdacbe8adb7d99` |
| Core v3 | `/data/data/com.termux/files/home/aadhini_core/app/aadhini_engine_v3.py` | `a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608` |
| Bridge task engine | `.../Aadhini_AI_Bridge_Termux_v02/tasks/task_engine.py` | `3383abf095c4c2b27c3954f55415d9d7ff47678b52b4ff362e3c45cc3643dfe9` |
| Bridge scheduler | `.../Aadhini_AI_Bridge_Termux_v02/tasks/scheduler.py` | `c408f11543d2ed7e3ef5d76ec762b5723b4491fb2d9bd87ed060148cebd0ed80` |
| Bridge approval | `.../Aadhini_AI_Bridge_Termux_v02/security/approval_workflow.py` | `ab75a84a02e3214e5f6feec1f1e7514268f2d73eef032441b710051233f1c818` |

Gateway checkout identity supplied: branch `engineering/aadhini-gateway-v1`, HEAD `c8180219c06ac41158e17f4b9d681e45fd4ec25d`. Core path is a device file path; a matching Git worktree/branch/commit identity has **not** yet been established. The Bridge files are in a downloads folder and are not established as the active live Bridge checkout. File hashes identify these exact files, not a complete source snapshot.

## 3. Source-derived review findings

### Core v3

Owner-supplied excerpt around lines 75–135 shows one SQLite connection context and schema declarations for `session_state`, `conversation_messages` and `memory_items`. The shown conversation schema has no `conversation_id`, `request_id`, actor, task or vault binding. The shown memory schema has no scope, conversation, vault or expiry fields.

Owner-supplied route grep and handler excerpt around lines 295–365 show:
- GET: `/health`, `/memory/list`
- POST: `/mode/switch`, `/memory/add`, `/memory/forget`, `/memory/pin`, `/chat`
- No task/schedule/approval route in the inspected handler.
- `/chat` reads global `current_mode()`, calls reply generation, and saves user and assistant messages through separate calls. No request ID, idempotency key, conversation ID or approval context is shown.

These are scoped findings from supplied source excerpts and grep, not a full source or runtime audit.

### Legacy Bridge

The supplied, hash-identified excerpts show three separate SQLite stores:
- Task engine: `nira_tasks.db`; simple pending/in_progress/completed/cancelled status; update/delete trust caller-supplied `approved=True`.
- Scheduler: `nira_scheduler.db`; one-shot `run_at`, a 15-second polling worker; approval creation and schedule state transition occur in separate DB transactions.
- Approval workflow: `nira_approvals.db`; approval binds task text and mode only; no actor/operation/parameter hash/conversation/request binding or expiry; atomic single-use consumption is not established.

These Bridge stores and workflows must not be promoted as Core authority or migrated from live data.

## 4. Readiness blockers

1. **Core source checkout/worktree is unverified.** The Core source is currently represented by a Termux path and hash plus excerpts. The Aadhini-AI GitHub tree does not contain the Core v3 runtime source. A separate isolated source checkout/branch and exact commit-to-device-file correspondence must be established before implementation.
2. **Security integration gate remains open.** WRK-06 authenticated IPC is still a draft POC and production security sign-off is not granted. Approval actor authentication, transport boundary, encrypted persistence/key custody and adapter authentication are not production-proven.
3. **No actual Core adapter contract exists in the inspected source.** The target adapter dispatch/result protocol is specified in WRK-05D but not evidenced as implemented.
4. **No task/schedule/approval storage exists in the inspected Core schema/handler.** Do not write into Bridge DBs or live Core DB.
5. **Current downloaded Bridge files are not proven to be the active runtime checkout.** Treat them as legacy source evidence only.

## 5. Safe next stage

Before any code implementation:
1. Capture read-only Git identity for the Core directory and confirm whether it is a Git worktree; record `git rev-parse --show-toplevel`, branch, HEAD and tracked-file status without dumping config, remotes with embedded credentials, environment or secrets.
2. If it is not a Git worktree, obtain an owner-approved source snapshot or repository/worktree mapping. Do not invent a new repository or copy incomplete excerpts into a fake Core.
3. Establish an isolated branch/worktree from the verified Core source baseline, with a disposable test database only.
4. Complete WRK-06 prerequisites for authenticated actor and protected persistence before implementing approval/dispatch paths.
5. Start Tier 1 tests using in-memory/disposable storage. Proceed to Tier 2 ephemeral loopback only after Tier 1 passes. Tier 3 must use synthetic fixtures/verified backup copies only. Tier 4 remains separately approved.

## 6. Explicit non-actions

No Core or Bridge source was edited. No database, WAL/SHM, private memory, secret, key or environment file was opened. No migration, test, build, service start/stop, port change, APK operation, live integration or deployment was performed. No production or physical-device execution was attempted.

## 7. Final disposition

**WRK-05D design: complete.**  
**Supplied Core/Bridge source review: complete within the excerpts provided.**  
**Isolated implementation readiness: blocked pending verified Core Git worktree/source baseline and WRK-06 security prerequisites.**  
**Implementation/tests/device integration/production acceptance: not complete.**

This checkpoint records the exact evidence boundary and next safe action; it does not claim WRK-05D implementation has started or passed tests.

## 8. Follow-up Core Git identity result — owner-supplied, 31-Dec-2026

The owner ran the requested read-only Git identity command from Termux against `$HOME/aadhini_core`.

Observed output:
- `git rev-parse --show-toplevel`: fatal — not a Git repository.
- `git branch --show-current`: fatal — not a Git repository.
- `git rev-parse HEAD`: fatal — not a Git repository.
- `git status --short --untracked-files=no`: fatal — not a Git repository.
- `sha256sum app/aadhini_engine_v3.py`: still `a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608`.

This confirms that `$HOME/aadhini_core` is a plain directory/source tree rather than a Git worktree. It does not establish whether another existing repository contains the exact source. No attempt was made to initialise Git, clone a repository, move files, or create a new repository.

**Updated blocker:** the source must be mapped to an existing authoritative repository/worktree or supplied as an owner-approved, complete source snapshot with provenance before implementation. Do not initialise Git inside the live Termux directory or invent a new repository. The WRK-06 security gate remains independently open.


## 9. Fresh Core v3 file-content identity confirmation — 1-Jan-2027

The owner supplied the result of this read-only Termux command from the Motorola Edge 60 Pro:

```bash
sha256sum "$HOME/aadhini_core/app/aadhini_engine_v3.py"
```

Returned file:
`/data/data/com.termux/files/home/aadhini_core/app/aadhini_engine_v3.py`

Returned SHA-256:
`a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608`

This exactly matches the SHA-256 in the preserved GitHub source provenance for `backend/python-core/app/aadhini_engine_v3.py`. The current device file content therefore matches the preserved source snapshot at the time of this owner-supplied check.

**Gate update:** source file-content identity = PASS. Git worktree/branch/commit identity = still NOT ESTABLISHED. The previous read-only Git checks showed that `$HOME/aadhini_core` is not a Git worktree. The hash does not prove repository ownership, branch ancestry or a full source-tree identity. Do not initialize Git in the live Termux directory or create a new repository. A complete owner-approved snapshot/worktree mapping is still required before WRK-05D implementation.

WRK-06 authenticated transport, actor binding, encrypted persistence and key custody remain independently open. This hash check does not waive those gates. No source, database, WAL/SHM, private memory, secret, key, service, port, APK, migration or physical device state was changed.
