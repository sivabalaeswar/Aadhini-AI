# WRK-04 G2 — Fresh Termux Runtime Audit Result

**Date:** 28 December 2026  
**Device evidence timestamp:** 2026-12-28T17:37:43+0530  
**Audit type:** Read-only device/runtime inventory and startup-configuration inspection  
**Repository:** `sivabalaeswar/Aadhini-AI`  
**Termux checkout:** `~/Aadhini-AI`  
**Status:** Runtime inventory complete; live integration pilot NO-GO

## 1. Scope and safety

The reviewed diagnostic helper was run on the Motorola/Termux environment. Follow-up commands inspected only directory/file names, selected source configuration lines, route-handler code and backup inventory metadata.

No services were started, stopped or restarted. No port, source, database, APK, environment file or secret was changed. No database was opened. No API key, token, environment-file value, memory row or process command-line argument was read or printed.

The absence of running services is expected under the owner's workflow: services are started manually only for a specific test and Termux is closed after that test. It is not a fault by itself.

## 2. Device and checkout

- Host: Android 14 / Linux aarch64, Termux.
- Python: 3.13.13.
- Checkout: `~/Aadhini-AI`.
- Branch: `engineering/aadhini-gateway-v1`.
- HEAD: `c818021` (full SHA recorded in the helper context: `c8180219c06ac41158e17f4b9d681e45fd4ec25d`).
- Working tree: two untracked generated cache directories only: `__pycache__/` and `tests/__pycache__/`.

## 3. Runtime directories and entrypoints

Present:
- `~/Aadhini-AI`
- `~/aadhini_core`
- `~/nira_core`
- `~/nira_mobile_agent`
- `~/NiRa_Backups/Aadhini_Phase1_20261224_225854`
- Bridge v02: `~/downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02`

Bridge files found:
- `server.py`
- `start.sh`
- `integration_engine.py`

Known Python entrypoints:
- `~/aadhini_core/app/aadhini_engine_v3.py`
- `~/nira_core/app/nira_engine.py`

## 4. Listener and source-config findings

The helper reported no listeners and no matching Python/Uvicorn/Termux service processes at the audit timestamp on the inspected ports 8765–8768. Therefore no live process currently owns any of those ports; source-level defaults must not be mistaken for active listeners.

Read-only source inspection established:
| Runtime | Bind host | Default port | Evidence |
|---|---|---:|---|
| NiRa Core | `127.0.0.1` | 8765 | `ThreadingHTTPServer(("127.0.0.1", 8765), NiRaHandler)` |
| Bridge v02 | `127.0.0.1` | 8765 | `HOST = "127.0.0.1"`; `PORT = int(os.getenv("PORT", "8765"))` |
| Aadhini Core v3 | `127.0.0.1` by default | 8766 | `AADHINI_HOST` and `AADHINI_PORT` environment defaults |
| Mobile Agent | Not re-established in this command set | Historical 8767 | Historical audit only |
| Gateway | Not running; no fresh live bind test | Historical candidate 8768 | Not approved or allocated |

**Conclusion:** NiRa Core and Bridge v02 have a configuration-level default collision at 8765 if both are started on the same loopback address. There is no live collision while both are stopped. No port allocation or reconfiguration is approved by this audit.

## 5. Bridge v02 route/startup inspection

Observed route surface:
- `GET /health`
- `GET /scheduled`
- `POST /chat`
- `POST /discuss`
- `POST /schedule`
- `POST /approve`
- `OPTIONS`

Observed startup behavior:
- `start.sh` requires a local `.env` file to exist, applies mode 600 to it, then runs `python server.py`.
- `server.py` calls `start_scheduler()` before binding the HTTP server.
- `/schedule` writes via Bridge scheduler functions.
- `/approve` calls Bridge approval workflow functions and resolves Bridge schedule approval.
- `/chat` calls `process_chat(body, ask_gemini, discussion)`.
- `/discuss` uses the legacy discussion function.
- `do_OPTIONS` exists, but its presence alone does not prove complete Android WebView CORS compatibility.

These findings confirm that Bridge v02 contains its own schedule/approval pathway. Under WRK-03 D-03, this pathway cannot remain authoritative in the final architecture; Core owns task records, lifecycle, schedules and approval policy. No Bridge code was changed.

## 6. Backup inventory

The existing backup directory contains:
- `nira.db` — 24,576 bytes
- `aadhini.db` — 28,672 bytes
- `agent.db` — 12,288 bytes
- `nira_memory.db` — 12,288 bytes
- `nira_approvals.db` — 12,288 bytes
- `nira_tasks.db` — 12,288 bytes
- `nira_scheduler.db` — 12,288 bytes
- `BACKUP_MANIFEST.json` — 2,923 bytes
- `aadhini.db-wal` — 0 bytes
- `aadhini.db-shm` — 32,768 bytes

The earlier 24 December report states that all seven database backups passed integrity checks and that a SHA-256 manifest was verified. This G2 inventory did not reopen databases or re-run checksum/integrity verification; it confirms only file presence and sizes.

## 7. G2 decision

**GO:** Continue read-only contract reconciliation and documentation/remediation planning.

**NO-GO:** Do not start a live Gateway/Core/Bridge integration pilot yet.

Reasons:
1. 8765 has conflicting NiRa Core and Bridge v02 defaults.
2. 8768 remains only a historical Gateway candidate; no allocation has been approved.
3. Current listeners are absent by design, so live port ownership/availability has not been exercised.
4. Exact current Core v3 request/response schemas and conversation/mode semantics have not yet been captured with source hashes.
5. Gateway G1 still forwards only the message to Core after a global mode switch; it does not yet implement the WRK-03 conversation-isolated mode contract.
6. Gateway task/schedule/approval compatibility paths currently proxy Bridge, conflicting with Core-authoritative D-03.

## 8. Remaining source-contract evidence

This device audit does not claim a complete Core v3 + Bridge v02 source-contract audit. The exact Core v3 route handlers, message persistence/session semantics, memory request/response schemas and current auth/approval behavior still require a redacted source snapshot with SHA-256 hashes. The historical/partial audit on branch `audit/wrk-04-core-v3-bridge-v02-contracts` is retained as evidence, not treated as fresh proof.

## 9. Result

The read-only G2 runtime inventory is complete. The outcome is **NO-GO for live integration / GO for contract remediation planning**. No runtime or application changes were made.
