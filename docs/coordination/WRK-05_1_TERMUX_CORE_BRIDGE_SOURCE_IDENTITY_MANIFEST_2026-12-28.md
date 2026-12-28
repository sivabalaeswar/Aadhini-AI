# WRK-05.1 — Termux Core v3 & Bridge v02 Source Identity Manifest (Initial)

**Date:** 28 December 2026  
**Evidence type:** Previously captured read-only Termux G2 inventory and source-file SHA-256 observations  
**Purpose:** Preserve known source identities for WRK-05 contract/evidence reconciliation.  
**Important:** This is an initial identity manifest, not a fresh recapture performed in this turn. Per-file modification timestamps and byte sizes were not present in the retained audit summary and are not invented.

## 1. Capture context

The retained Termux G2 inventory records:
- Device/runtime: Android 14, ARM64, Termux, Python 3.13.13.
- Inventory timestamp: `2026-12-28T17:37:43+0530`.
- Core v3 directory: `~/aadhini_core`.
- Bridge package directory: `~/downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02`.
- No listeners were present on ports 8765–8768 during that inventory. This is expected under the user's manual Termux service workflow; it is not a service failure.
- No Git commit SHA is recorded for these external Termux source files.

The user supplied fresh output below. All six required paths exist and have matching previously recorded SHA-256 values. Exact sizes and modification timestamps are now recorded.

## 2. Core v3 source identity

| Source path | Lines | SHA-256 | Evidence state |
|---|---:|---|---|
| `/data/data/com.termux/files/home/aadhini_core/app/aadhini_engine_v3.py` | 17,752 | 2026-11-22 11:11:58.702329260 +0530 | `a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608` | Fresh hash verified; matches prior evidence |

Known audit-recorded characteristics (not a substitute for re-reading source):
- Default bind: `127.0.0.1:8766`.
- Routes observed in prior audit: GET `/health`, GET `/memory/list`; POST `/mode/switch`, `/memory/add`, `/memory/forget`, `/memory/pin`, `/chat`.
- Earlier audit found global `session_state` mode and no conversation-level scope in the described prototype schema. The live source schema must be freshly inspected before implementation.

## 3. Bridge v02 source identity

Package root:
`~/downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02`

| Source path | Lines | SHA-256 | Evidence state |
|---|---:|---|---|
| `server.py` | 10,235 | 2026-12-17 16:59:27.568289945 +0530 | `731db5c20d702946f89e41c07320dcee8199f0e858ac0aeab7867230cac01700` | Fresh hash verified; matches prior evidence |
| `integration_engine.py` | 1,391 | 2026-12-17 16:32:31.210904312 +0530 | `0b75980936b188ed4e8aa496532598ca82b05eb618dd16965e0d1df5cf5e498a` | Fresh hash verified; matches prior evidence |
| `tasks/scheduler.py` | 3,420 | 2026-12-17 16:36:34.482904327 +0530 | `c408f11543d2ed7e3ef5d76ec762b5723b4491fb2d9bd87ed060148cebd0ed80` | Fresh hash verified; matches prior evidence |
| `security/approval_workflow.py` | 2,044 | 2026-12-17 16:36:34.482904327 +0530 | `ab75a84a02e3214e5f6feec1f1e7514268f2d73eef032441b710051233f1c818` | Fresh hash verified; matches prior evidence |
| `tasks/task_engine.py` | 4,620 | 2026-12-17 15:43:55.823888202 +0530 | `3383abf095c4c2b27c3954f55415d9d7ff47678b52b4ff362e3c45cc3643dfe9` | Fresh hash captured; new evidence |

Known audit-recorded characteristics (not a substitute for re-reading source):
- Bridge v02 default bind: `127.0.0.1:8765`.
- Routes previously recorded: GET `/health`, GET `/scheduled`; POST `/discuss`, `/chat`, `/approve`, `/schedule`.
- Scheduler used separate SQLite state; approval lifecycle included `awaiting_approval` and `approved_ready`. No post-approval executor was found in the earlier source review. This remains an audit finding, not proof of current behaviour until source is revalidated.

## 4. Related runtime inventory

| Component | Previously recorded path | Bind/default | Evidence |
|---|---|---|---|
| Aadhini Core v3 | `~/aadhini_core/app/aadhini_engine_v3.py` | `127.0.0.1:8766` | Source hash above |
| NiRa Core | `~/nira_core/app/nira_engine.py` | `127.0.0.1:8765` | Path/bind recorded; hash not present in retained evidence |
| Bridge v02 | Package root above, `server.py` | `127.0.0.1:8765` | Source hash above |

There is a historical 8765 bind collision between NiRa Core and Bridge v02 defaults. This manifest makes no port change or allocation recommendation and starts no service.

## 5. Exclusions and safety

This manifest contains no:
- `.env` contents, API keys, tokens, passwords or credentials;
- database files, SQLite rows, WAL/SHM contents or private memory;
- chat history or conversation payloads;
- source-file contents.

No Termux service was started. No source file or database was modified. No listener check was performed in this turn; the zero-listener result is from the prior G2 inventory only.

## 6. Remaining evidence action

Before runtime implementation:
1. Re-run a read-only SHA-256/size/mtime capture on the current Termux files listed above.
2. Capture `tasks/task_engine.py` hash if the path exists.
3. Record exact absolute paths and whether the directories are Git worktrees; if so, record branch and commit SHA.
4. Compare new hashes with this initial manifest and flag any changes.
5. Only after that, prepare sanitized source-contract excerpts and route/schema verification. Do not dump secrets or private data.

**Disposition:** Source identity capture is complete for all six required files. All previously known hashes match the fresh capture; `tasks/task_engine.py` now has its first recorded hash. File metadata and hashes are verified from user-supplied Termux output. Git branch/commit identity for these files was not established and is not inferred. This closes the WRK-05.1 source identity capture task; it does not by itself complete source-contract review, schema/security audit or authorize runtime implementation.
