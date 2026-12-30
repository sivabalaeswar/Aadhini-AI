# WRK-05.2 — Read-only Core v3 / Bridge v02 source-contract inventory package
**Date:** 29 December 2026  
**Parent:** WRK-05 #3  
**Tracking:** WRK-05.2 #15  
**Branch:** `coordination/wrk-05-source-gap-audit`

## 1. Package prepared

A standalone standard-library Python helper is committed at:

`tools/diagnostics/wrk05_source_contract_inventory.py`

Latest helper commit: `a7aec8945716839830ff565074dcd5eb6bc06944`  
Latest helper blob SHA-256: `82c5f09ec6d722afe810b909e065e80c856c6b1c`

It reads only the six fixed Python source files under Termux `$HOME`. It does not import or execute application code. It reports file presence, path, size, mtime, SHA-256 before/after, match against the 28-Dec manifest hashes, AST parse result, function names/signatures, route/method literals, allowlisted request field names, mode tokens, SQL table identifiers, selected call names and state identifiers.

It intentionally does not print source lines or arbitrary string constants.

## 2. Six expected source identities

| Component | Relative path | Expected SHA-256 from WRK-05.1 |
|---|---|---|
| Core v3 | `aadhini_core/app/aadhini_engine_v3.py` | `a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608` |
| Bridge server | `downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/server.py` | `731db5c20d702946f89e41c07320dcee8199f0e858ac0aeab7867230cac01700` |
| Bridge integration | `downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/integration_engine.py` | `0b75980936b188ed4e8aa496532598ca82b05eb618dd16965e0d1df5cf5e498a` |
| Bridge scheduler | `downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/tasks/scheduler.py` | `c408f11543d2ed7e3ef5d76ec762b5723b4491fb2d9bd87ed060148cebd0ed80` |
| Bridge approval | `downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/security/approval_workflow.py` | `ab75a84a02e3214e5f6feec1f1e7514268f2d73eef032441b710051233f1c818` |
| Bridge task engine | `downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/tasks/task_engine.py` | `3383abf095c4c2b27c3954f55415d9d7ff47678b52b4ff362e3c45cc3643dfe9` |

A changed hash does not mean a defect; it means the file must be reconciled against its current revision before using earlier audit notes.

## 3. Termux execution

Run this in Termux, not PowerShell:

```bash
curl -fsSL 'https://raw.githubusercontent.com/sivabalaeswar/Aadhini-AI/coordination/wrk-05-source-gap-audit/tools/diagnostics/wrk05_source_contract_inventory.py' -o "$HOME/wrk05_source_contract_inventory.py" &&
python "$HOME/wrk05_source_contract_inventory.py"
```

The helper is downloaded to a standalone file under HOME; the active engineering checkout is not switched and project source files are not modified. It uses Python standard library only; no pip/pkg install is required. Return the complete terminal output.

## 4. Safety and scope

- Read-only source access to the six named Python files.
- No project code imports or execution.
- No `.env`, environment-variable values, API keys, tokens or credentials read or printed.
- No databases, WAL/SHM, chat, memory rows or private content opened.
- No services/listeners/processes/ports inspected or modified by this helper.
- No source, config, database, APK, UI or port changes.
- No test services started.

## 5. What the output can and cannot prove

This inventory identifies the current source surface and provides exact line numbers for functions and statically declared routes. It also detects whether current source files still match the previously captured hashes.

It does **not** prove semantic behaviour from symbol names alone. After the output is received:
1. Compare the current hashes and AST inventory with WRK-05.1.
2. Select only the smallest relevant line ranges for route dispatch, mode resolution, memory writes/reads, task and schedule ownership, approval validation/consumption, and scheduler execution.
3. Review those ranges for secrets before adding any excerpt to the report.
4. Classify each approved target as PRESENT, PARTIAL, ABSENT or AMBIGUOUS, with source path and line numbers.
5. Record contradictions against WRK-05A–E and determine whether Core/Bridge responsibilities already match the target.

No implementation should be started from the AST inventory alone.

## 6. Status / gate

**Package preparation: COMPLETE.**  
**Termux device execution: PENDING.**  
**Semantic Core v3 / Bridge v02 contract verification: PENDING device output and targeted source review.**

The prior G2 audit remains valid for its own inventory scope: it established no listeners at its capture time (28-Dec-2026 17:37:43 +0530), recorded the 8765 default-config collision between NiRa Core and Bridge v02, and gave GO for read-only planning / NO-GO for live pilot. It did not complete the source-contract review.

This package does not authorize runtime changes, database migration, port changes, service starts, APK rollout, live pilot or deployment.
