# WRK-06 — Authenticated IPC Topology Gate

**Date:** 30 December 2026  
**Result:** BLOCKED — topology and live device ownership are not sufficiently verified to select or implement an IPC transport.  
**Scope:** Read-only GitHub/source and retained device-evidence review. No service, port, APK, production app, database, or device configuration was changed.

## 1. Executive result

Authenticated IPC implementation was **not started** because the evidence does not establish whether the Android client and the actual Termux Core/Gateway runtime are on the same physical device or on separate devices, nor does it establish current live listener ownership and reachable transport.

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
- The retained inventory does not identify the exact Motorola model for that Android 14 Termux host.

### POC boundary

- The Android SQLCipher/Keystore POC is a separate disposable app (`ai.aadhini.wrk06poc`); its source declares no network permission and does not implement IPC.
- Owner-reported SQLCipher native and Android ↔ Termux disposable-file tests remain PASS. They do not prove device routing, client authentication, response integrity/confidentiality, or production key custody.

## 3. Why transport selection is blocked

The security design requires inspecting actual Core/Gateway device topology before choosing same-device loopback or cross-device transport. Current evidence cannot answer:

1. Is the Termux Core v3 host physically the same Android device running the intended Aadhini-OS client, or a separate device?
2. Which exact current device hosts Termux Core v3, and which device hosts the intended client?
3. What are the current Core/Gateway source hashes and Git worktree branch/HEAD on the Termux host?
4. Which services are currently listening, on which interfaces and ports, and who owns each listener?
5. If cross-device, what owner-controlled network path and TLS/certificate-pinning arrangement is available? No LAN listener or cleartext network fallback is approved.

Do not infer answers from historical directory names, device family, old default ports, or the SQLCipher file round-trip.

## 4. Security decision

**NO-GO for authenticated IPC implementation or live transport testing at this checkpoint.**

- Do not bind Core or Gateway to a LAN interface.
- Do not allocate or change ports.
- Do not start/restart Termux services.
- Do not change Android cleartext policy or add trust-all TLS handling.
- Do not add a guessed base URL, shared secret, static API key, or unverified client identity.
- Do not use the isolated SQLCipher POC as an IPC endpoint.
- Do not touch production databases, app data, keys, or APK rollout.

## 5. Exact unblock evidence

Run the existing reviewed read-only helper `tools/diagnostics/wrk04_g2_readonly_audit.sh` on the actual Termux/Core host and capture its complete sanitized output. In addition, capture read-only metadata for the exact Core and Gateway source paths: absolute path, file size, mtime, SHA-256, and (if each path is a Git worktree) branch and HEAD. Do not print command-line arguments, environment variables, `.env`, secrets, database contents, or memory rows.

Record the physical device model/Android version for the Termux host and identify whether the intended Android client is on that same device or a separate device. Then compare fresh source/runtime evidence against the existing manifest and G2 report.

Only after this gate is cleared should a disposable IPC POC be implemented using the existing design: Keystore-backed ECDSA P-256 signing, one-time owner-controlled pairing, canonical request envelope (client_id, timestamp, nonce, request_id, method, canonical path/query, exact body SHA-256), Core-side signature/freshness/replay verification, and negative tests. For a cross-device topology, require an explicitly approved secure network/TLS plan before any listener is exposed.

## 6. Acceptance status

| Gate | Result |
|---|---|
| Android Keystore signing feasibility | PASS (previous device evidence) |
| SQLCipher Android-native disposable checks | PASS (previous device evidence) |
| Android ↔ Termux disposable SQLCipher file round-trip | PASS (previous device evidence) |
| Current physical Core/Gateway topology | BLOCKED / stale evidence |
| Authenticated IPC implementation | NOT STARTED |
| IPC positive and negative runtime tests | NOT RUN |
| Production security sign-off | NOT GRANTED |

**Final disposition:** topology review complete; IPC work is safely blocked pending fresh device evidence. No runtime or production state was changed.
