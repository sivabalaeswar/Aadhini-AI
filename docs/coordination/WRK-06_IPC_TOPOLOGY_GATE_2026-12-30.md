# WRK-06 — Authenticated IPC Topology Gate

**Date:** 30 December 2026  
**Result:** SAME-DEVICE TOPOLOGY CONFIRMED BY OWNER; implementation remains BLOCKED pending fresh runtime/source identity evidence.  
**Scope:** Read-only GitHub/source and retained device-evidence review. No service, port, APK, production app, database, or device configuration was changed.

## 1. Executive result

Authenticated IPC implementation was **not started**. The owner has now explicitly confirmed that Termux is installed only on the Motorola Edge 60 Pro phone currently being used for this conversation. This resolves the earlier same-device vs separate-device ambiguity for the Termux host and intended phone client. Current live listener ownership, fresh source identity and deployed Gateway availability are still unverified.

This is an intentional security stop, not a failed cryptographic test. The SQLCipher and Keystore POC gates remain PASS within their recorded disposable scopes. They do not establish a deployed IPC endpoint.

## 2. Current source and topology evidence

### Android client

- Aadhini-OS `develop` head observed: `c67c1e4bad7ab4983d170c826421a74e9f650cf8`.
- The current README describes the inspected app as a Kotlin Activity + WebView/local HTML/JavaScript shell with a narrow native bridge; shared Gateway/Core integration is not verified.
- `app/src/main/AndroidManifest.xml` requests INTERNET and ACCESS_NETWORK_STATE, sets `usesCleartextTraffic=false`, and contains no verified authenticated Gateway client or pinned loopback certificate configuration in the inspected manifest.
- No authenticated native GatewayClient or request-signing implementation was established by this review.

### Gateway source

- Existing Gateway engineering branch: `engineering/aadhini-gateway-v1`.
- Inspected `gateway_server.py` configures:
  - Gateway bind: `127.0.0.1:8768`
  - Core upstream default: `http://127.0.0.1:8766`
  - Bridge upstream default: `http://127.0.0.1:8765`
- The inspected G1 Gateway uses plain localhost HTTP upstream calls and has no signed-client envelope verification in the inspected request path.
- This is source configuration only. It is not proof that the Gateway is deployed, running, reachable, or allocated on the current Termux host.

### Termux Core / Bridge device evidence

- The retained WRK-05.1 source identity manifest records a Termux runtime on Android 14 / ARM64 / Python 3.13.13, with Core v3 at `~/aadhini_core/app/aadhini_engine_v3.py`, default bind `127.0.0.1:8766`, and Bridge v02 default bind `127.0.0.1:8765`.
- The retained WRK-04 G2 audit dated 28 December 2026 found no listeners on ports 8765–8768 at that audit time. It explicitly did not start or stop services.
- Those Termux source hashes, device details and listener findings are historical snapshots. A fresh on-device capture after 28 December was not available in this review.
- **Owner clarification received 30 December 2026:** Termux is installed only on the owner's Motorola Edge 60 Pro phone, the same physical phone being used for this conversation. The owner's current device context identifies Android 17 / API 37. This supersedes the stale 28-Dec inventory's Android 14 / ARM64 runtime description for current device identity; the old inventory remains historical source/runtime evidence and must not be treated as current.

### POC boundary

- The Android SQLCipher/Keystore POC is a separate disposable app (`ai.aadhini.wrk06poc`); its source declares no network permission and does not implement IPC.
- Owner-reported SQLCipher native and Android ↔ Termux disposable-file tests remain PASS. They do not prove device routing, client authentication, response integrity/confidentiality, or production key custody.

## 3. Why transport selection is blocked

The owner has confirmed the physical topology: Termux is only on the Motorola Edge 60 Pro phone currently used for this conversation. A same-device loopback design is therefore the appropriate topology candidate; cross-device LAN transport is not required for this confirmed setup. The remaining evidence gaps are:

1. Current Core/Gateway source absolute paths, sizes, mtimes, SHA-256 hashes and Git worktree branch/HEAD on the phone.
2. Current listeners, interfaces/ports and process ownership on that phone.
3. Whether a Gateway runtime is present and how it is actually launched; the GitHub G1 source configuration alone does not prove deployment.
4. Fresh Android version/build evidence from the Termux host to reconcile the older 28-Dec Android 14 inventory with the owner's current Android 17 device context.

No LAN listener or cleartext network fallback is approved.

Do not infer answers from historical directory names, device family, old default ports, or the SQLCipher file round-trip.

## 4. Security decision

**NO-GO for authenticated IPC implementation or live transport testing until fresh on-device runtime/source evidence is captured.** The same-device topology is now confirmed; the transport candidate is loopback-only, subject to the existing authentication and TLS/pinning requirements.

- Do not bind Core or Gateway to a LAN interface.
- Do not allocate or change ports.
- Do not start/restart Termux services.
- Do not change Android cleartext policy or add trust-all TLS handling.
- Do not add a guessed base URL, shared secret, static API key, or unverified client identity.
- Do not use the isolated SQLCipher POC as an IPC endpoint.
- Do not touch production databases, app data, keys, or APK rollout.

## 5. Exact unblock evidence

Run the existing reviewed read-only helper `tools/diagnostics/wrk04_g2_readonly_audit.sh` on the actual Termux/Core host and capture its complete sanitized output. In addition, capture read-only metadata for the exact Core and Gateway source paths: absolute path, file size, mtime, SHA-256, and (if each path is a Git worktree) branch and HEAD. Do not print command-line arguments, environment variables, `.env`, secrets, database contents, or memory rows.

The owner has confirmed the model and same-device relationship: Motorola Edge 60 Pro, Termux and intended phone client on the same physical phone. Still run the reviewed read-only helper on that phone and capture current Android build/version, exact Core/Gateway paths, size, mtime, SHA-256, worktree branch/HEAD and listener ownership. Compare fresh source/runtime evidence against the existing manifest and G2 report.

Only after this gate is cleared should a disposable IPC POC be implemented using the existing design: Keystore-backed ECDSA P-256 signing, one-time owner-controlled pairing, canonical request envelope (client_id, timestamp, nonce, request_id, method, canonical path/query, exact body SHA-256), Core-side signature/freshness/replay verification, and negative tests. For a cross-device topology, require an explicitly approved secure network/TLS plan before any listener is exposed.

## 6. Acceptance status

| Gate | Result |
|---|---|
| Android Keystore signing feasibility | PASS (device-scoped POC evidence) |
| SQLCipher Android-native disposable checks | PASS (device-scoped POC evidence) |
| Android ↔ Termux disposable SQLCipher file round-trip | PASS (exact tested configuration only) |
| Same-device physical topology | CONFIRMED by owner: Motorola Edge 60 Pro |
| Fresh Core/Gateway source identity | PASS (owner-supplied read-only hashes) |
| Fresh listener/process ownership check | PASS: no listeners on 8765–8768 or matching processes at audit time |
| Isolated authenticated IPC verifier POC | IMPLEMENTED; draft PR #18 |
| POC unit tests | 23/23 PASS locally and in GitHub Actions run 52694995614 |
| Android Keystore client / actual signing request | NOT IMPLEMENTED / NOT DEVICE-TESTED |
| Live Core/Gateway wiring and HTTPS pinning | NOT STARTED |
| Integrated physical IPC negative matrix | NOT RUN |
| Production security sign-off | NOT GRANTED |

**Updated disposition (30-Dec-2026):** fresh source identity and listener-evidence sub-gates are cleared. A disposable same-device loopback IPC verifier POC is implemented and its 23 tests pass. This does not establish a deployed/running Gateway, Android client signing, response confidentiality, SQLCipher-backed production replay storage or live route protection. Keep the POC in draft review; no runtime or production state was changed.


## 7. Fresh same-device source/runtime evidence — 30 December 2026

Owner supplied a fresh, sanitized, read-only Termux audit from the Motorola Edge 60 Pro (Android 17 / API 37). Verified data recorded in this checkpoint:

- Core source: /data/data/com.termux/files/home/aadhini_core/app/aadhini_engine_v3.py; size 17,752 bytes; mtime 2026-11-22 11:11:58.702329260 +0530; SHA-256 a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608. This matches the hash in the WRK-05 source identity manifest. The Core directory is not a Git worktree.
- Gateway source: /data/data/com.termux/files/home/Aadhini-AI/gateway_server.py; size 7,674 bytes; mtime 2026-12-25 00:51:37.595220974 +0530; SHA-256 b295ae53e70d4ec244739dab7c7ceb76b46b342cf6f6b9c7a6bdacbe8adb7d99.
- Gateway checkout: ~/Aadhini-AI, branch engineering/aadhini-gateway-v1, HEAD c8180219c06ac41158e17f4b9d681e45fd4ec25d. Existing untracked __pycache__/ folders were left untouched.
- No listener was found on ports 8765, 8766, 8767 or 8768; no matching Core/Gateway processes were found at audit time.
- Audit was read-only: no service start/stop, file change, DB open, secret/environment read, command-line argument display, port change or key change.

**Disposition:** source identity and listener-evidence prerequisite is cleared for an isolated POC. No listener was present, therefore this is not evidence that Gateway/Core is deployed or available. Do not start a service or allocate/change a port as part of this checkpoint.

## 8. Isolated authenticated IPC POC checkpoint — 30 December 2026

- Branch: security/wrk-06-authenticated-ipc-poc; commit e08b832b293eeb3f703d48a1e003b43208fc20ae.
- Draft review: PR #18, https://github.com/sivabalaeswar/Aadhini-AI/pull/18.
- Files: tools/wrk06-ipc-poc/ipc_auth.py, tests/test_ipc_auth.py, README.md, requirements-test.txt; dedicated workflow .github/workflows/wrk06-authenticated-ipc-poc.yml.
- Implemented in the isolated POC: P-256 signature verification; owner-confirmed one-time pairing; unknown/revoked client denial; ±60-second timestamp check; 300-second minimum nonce retention; atomic nonce and request-ID claims; duplicate/reused nonce/body/path/method rejection; loopback Host, exact-Origin, JSON and OPTIONS guard helper.
- Results: 23/23 unit tests pass locally; GitHub Actions run 52694995614 completed SUCCESS and log reports 23 tests / OK.
- Deliberate limit: no Core/Gateway request-handler integration, Android Keystore client, actual Origin discovery, HTTPS/pinning, production encrypted replay ledger, or live/device IPC test. The request-claim test proves at-most-one new claim in the disposable ledger; it does not prove exactly-once external side effects unless the business mutation and idempotency record share a durable Core transaction.
- No live services, ports, source files, production DBs, keys, APKs or personal memory were changed. Parent WRK-06 remains OPEN and production security sign-off remains NOT GRANTED.
