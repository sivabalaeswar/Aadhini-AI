# WRK-04 — Gateway G1/G2 Evidence Reconciliation

**Version:** 0.2  
**Date:** 28 December 2026  
**Status:** G1 evidence reconciled; G2 device audit pending  
**Coordinator:** Aadhini Organizer  
**Engineering branch under inspection:** \`engineering/aadhini-gateway-v1\`  
**Coordination branch:** \`coordination/wrk-00-organizer\`

---

## 1. Why this reconciliation exists

The initial WRK-04 read-only review described Gateway G1 baseline tests and Core/Bridge contract verification as pending. A deeper review of the engineering branch's archived reports, current source, commit history and GitHub Actions evidence found that Gateway G1 implementation and mocked validation had already been completed and committed.

This report corrects the work status so the project does not repeat completed work.

## 2. Verified G1 source and CI evidence

### Engineering source
- Current Gateway branch observed: \`engineering/aadhini-gateway-v1\`.
- Observed branch head: \`c8180219c06ac41158e17f4b9d681e45fd4ec25d\`.
- \`gateway_server.py\`, \`gateway_contract.py\`, \`tests/test_gateway_contract.py\`, and \`tests/test_gateway_server.py\` are present on that branch.
- The source includes the Gateway dispatcher, versioned \`/v1/chat\` contract, legacy \`/chat\` compatibility, \`/health\`, and Bridge proxy routes.
- Test source includes contract validation, serialization, legacy passthrough, mocked Core routing, Bridge route separation, safe failures and status-governance cases.

### GitHub Actions
- Workflow: \`.github/workflows/gateway-tests.yml\`.
- Workflow ID: \`467240891\`; state: active.
- Verified run: [51651595490](https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/51651595490).
- Trigger: push to \`engineering/aadhini-gateway-v1\`.
- Result: completed / success.
- Job: \`gateway-tests\` — completed / success.
- Verified successful steps:
  - Set up Python 3.12.
  - Compile Gateway modules (\`py_compile\`).
  - Run unit and mocked integration tests (\`python -m unittest discover -s tests -v\`).

### Historical implementation reports
The engineering branch archive contains:
- \`archive/P2_GATEWAY_G1_IMPLEMENTATION_REPORT_2026-12-25.md\` — states G1 implementation committed, compile and mocked tests passed, and G2 not started.
- \`archive/P2_GATEWAY_G1_MOCKED_CONTRACT_TEST_REPORT_2026-12-25.md\` — records 14 contract tests passed and distinguishes mocked tests from live integration.
- \`archive/P2_GATEWAY_G0_BACKEND_DECISION_AND_CONTRACT_2026-12-24.md\` — records Aadhini Core v3 Python as the transitional backend selection and freezes the G1 API contract.

**Conclusion:** G1 implementation and mocked CI gate are complete according to committed source and successful CI evidence. This does not prove live Termux/Core/Bridge or Android integration.

## 3. Existing architecture source inspected

The engineering branch contains the three modules:
- \`aadhini-core\`
- \`aadhini-platform\`
- \`aadhini-android\`

Relevant committed Kotlin interfaces/models include:
- Core \`ConversationEngine\` and \`MemoryEngine\` interfaces.
- Platform \`Conversation\`, \`Task\`, and \`Scheduler\` models.

The inspected Kotlin \`MemoryEngine\` is an interface (\`remember\`, \`recall\`, \`clear\`); the inspected Platform Task/Scheduler files are data models. Their existence alone does not prove a persistent Core service, scheduler executor, or live integration.

The historical runtime audit describes separate Termux Python services and SQLite databases. Those live runtime source trees/databases are on the user's device and are not represented as the Python implementation in this engineering branch's \`backend/\` directory (which contains only a README in this branch).

## 4. Existing G1 design limitations carried forward

G1 is not a production-ready live integration. The historical G1 report and current Gateway source identify unresolved limitations:
1. Core v3 mode switching is session/global state; conversation-isolated mode override is not implemented by the current Gateway request path.
2. Bridge and NiRa Core were both historically configured for port 8765, creating an ownership conflict if both try to bind simultaneously.
3. Gateway port 8768 was only a candidate and was not confirmed available.
4. No Android client base URL migration or APK integration was performed by G1.
5. Universal Memory v2 cloud storage and bidirectional ChatGPT sync are not implemented by G1.
6. Gateway is a compatibility adapter, not a general capability executor.

These findings must be verified against the fresh device state before proposing a cutover.

## 5. G2 — next approved scope: read-only device/runtime audit

The archived G1 report explicitly defines G2 as a consolidated Termux process/listener/startup audit before any live Gateway pilot.

A diagnostic helper has been added at:

\`tools/diagnostics/wrk04_g2_readonly_audit.sh\`

It is designed to report:
- timestamp and basic runtime/tool availability;
- local \`~/Aadhini-AI\` branch, HEAD and working-tree status;
- presence/absence of known runtime directories and prior backup path;
- startup/entrypoint file locations only (names/paths);
- listeners on ports 8765, 8766, 8767 and 8768 with process name/PID only;
- matching process names/PIDs only.

The script explicitly does **not**:
- start, stop, restart or reconfigure services;
- modify source, configuration, databases or APKs;
- read \`.env\`, API keys, tokens, memory rows or database contents;
- print process command-line arguments.

The script has been committed on the coordination branch but has not yet been executed on the user's device. Device-side evidence is therefore still pending.

## 6. G2 go/no-go rules

**GO to plan a reversible localhost-only pilot only if:**
- each live listener has an identified owner;
- no two services claim the same address/port;
- the intended Core endpoint is confirmed;
- Gateway port availability is confirmed;
- the selected Bridge routes are actually served by the current Bridge runtime;
- a rollback/stop plan is documented.

**NO-GO if:**
- any listener has unknown ownership;
- 8765/8766/8767/8768 conflict or ownership is ambiguous;
- the selected Core/Bridge API contracts do not match the Gateway;
- the required backup/rollback evidence is missing.

No service start, stop, port change, Android client edit, database operation, migration or APK build is authorized by this G2 audit.

## 7. Updated status

| Item | Corrected status | Evidence |
|---|---|---|
| Gateway G0 decision/contract | DONE | Archived G0 contract freeze |
| Gateway G1 implementation | DONE | Current source on engineering branch |
| Gateway G1 compile/mocked CI | DONE | Actions run 51651595490, successful job and test step |
| Gateway G1 live Termux integration | NOT VERIFIED | No live runtime test claimed |
| Gateway G2 device inventory | IN_PROGRESS / WAITING FOR DEVICE OUTPUT | Read-only diagnostic helper committed; not yet run |
| Gateway port allocation | BLOCKED pending G2 | 8768 not live-checked |
| Android migration/integration | NOT STARTED | No client change or APK integration evidence |

## 8. Exact next action

Run the reviewed read-only diagnostic helper once in Termux and return its output. The Organizer will compare it with the archived 24 December runtime/port inventory and produce a G2 go/no-go decision. Do not start or stop any service before that decision.
