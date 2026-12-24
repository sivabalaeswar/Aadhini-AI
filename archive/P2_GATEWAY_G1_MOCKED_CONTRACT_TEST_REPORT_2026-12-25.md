# Aadhini OS — P2 Gateway G1 Mocked Contract Test Report
Date: 2026-12-25
Status: G1 isolated contract harness committed; 14 unit tests passed in local Python execution. This does not validate a running Gateway or live backend integration.

## Scope and repository inspection
- Inspected the selected archive branch root, repository guidance, build workflow, and `api/` and `backend/` directories.
- `api/README.md` and `backend/README.md` are placeholders; no existing Python Gateway implementation or Python test convention was present in this branch.
- Existing project source, Android modules and production runtime were not edited.

## Added isolated contract harness
- `gateway_contract.py`: transport/database-free reference contract helpers.
- `tests/test_gateway_contract.py`: mocked contract conformance tests.
- `tests/__init__.py`: test package marker.

The harness covers:
1. Request object/message validation, generated and preserved IDs, client/locale metadata.
2. Supported-mode validation without silent remapping.
3. Message/body size rejection.
4. Mapping only audited Aadhini Core response fields.
5. Provider/model omission when not actually reported.
6. Legacy response passthrough without field loss.
7. Planning-only and approval states never becoming success.
8. Success requiring explicit executor confirmation.
9. Safe error serialization without echoing sensitive diagnostic input.

## Test result
- Runner: Python standard-library `unittest`.
- Result: **14 tests passed; 0 failures; 0 errors**.
- Tests are pure local unit tests. They do not start a service, bind a socket, contact Gemini/OpenAI, access Termux databases, or validate the live Aadhini Core runtime.

## Important limitations
- This is a G1 contract reference/harness, not the production Gateway server.
- Legacy parity is tested against a representative audited response fixture and passthrough helper; it is not a live Newavatar/NiRa Android client test.
- Bridge status semantics are unit-tested with representative states; Bridge endpoints are not called.
- No CI workflow was changed or run for this Python harness.
- The selected Aadhini Core v3 backend has not yet been connected to a Gateway process.

## Non-actions
No production Core/Bridge/Mobile Agent source, SQLite database/schema/data, secrets, service process, port, Android client, APK, or Git default branch was changed.

## Next gate
G1 contract harness is complete as a standalone baseline. Before claiming full G1 integration conformance or moving to G2, add a real Gateway implementation and run the same tests against its request/response boundary using mocked upstreams. Before G2, perform the required fresh consolidated Termux listener/startup check and record port allocation.
