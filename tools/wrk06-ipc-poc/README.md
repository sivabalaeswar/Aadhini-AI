# WRK-06 Authenticated IPC POC — isolated and disposable

**Status:** Offline Python proof only. This is not integrated with the live Termux Core, G1 Gateway, Aadhini-OS APK or NiRa app. It is not production security sign-off.

## Same-device/source evidence used

Owner-supplied read-only Motorola Edge 60 Pro audit, 30-Dec-2026:

- Device: Motorola Edge 60 Pro; Android 17 / API 37.
- Termux checkout: ~/Aadhini-AI, branch engineering/aadhini-gateway-v1, HEAD c8180219c06ac41158e17f4b9d681e45fd4ec25d.
- Gateway source: /data/data/com.termux/files/home/Aadhini-AI/gateway_server.py; SHA-256 b295ae53e70d4ec244739dab7c7ceb76b46b342cf6f6b9c7a6bdacbe8adb7d99.
- Core source: /data/data/com.termux/files/home/aadhini_core/app/aadhini_engine_v3.py; SHA-256 a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608.
- Core source is outside a Git worktree. Gateway worktree is clean apart from existing untracked __pycache__/ folders; those were not changed.
- No listeners were found on ports 8765–8768 at audit time. No matching Core/Gateway processes were found at audit time.
- Core SHA matches the WRK-05 source identity manifest. Gateway SHA is newly captured. No service was started/stopped and no source, database, key or port was changed by the audit.

This confirms same-device topology and fresh source identity at the time of the supplied audit. It does not prove a Gateway is deployed or running. No live endpoint was contacted.

## Implemented in this POC

ipc_auth.py is a standalone Core-side verifier/claim ledger using a disposable SQLite database:

1. Explicit owner-confirmed, one-time pairing code (180-second default, maximum 300 seconds); only the SHA-256 hash of the code is stored.
2. Client registration binds stable client_id to a P-256 ECDSA public key; unknown and revoked clients fail closed.
3. Canonical signed request bytes bind client ID, Unix timestamp, nonce, request ID, actual HTTP method, exact raw origin-form path + query, and SHA-256 of the exact raw body.
4. ECDSA P-256 / SHA-256 signature verification.
5. ±60-second timestamp window; nonces retained for at least 300 seconds and inserted atomically.
6. Unique (client_id, request_id) claim. A fresh-nonce retry with the same request ID and request content returns duplicate; changed request under the same ID returns conflict. Callers MUST NOT dispatch a duplicate.
7. Small pre-auth Gateway boundary helper for exact loopback Host, exact configured Origin allowlist, JSON-only POST and restricted OPTIONS preflight.

## Canonical signing contract v0.1

The HTTP adapter must read these headers and construct the server-side envelope:

- X-Aadhini-Client-ID
- X-Aadhini-Timestamp (Unix seconds, decimal)
- X-Aadhini-Nonce (base64url, no padding; at least 128 bits)
- X-Aadhini-Request-ID
- X-Aadhini-Body-SHA256 (lowercase SHA-256 hex of exact request bytes)
- X-Aadhini-Signature (standard Base64 of DER ECDSA P-256 signature)

The server, not the client, supplies method and the exact request-target to the verifier. The signed message is ASCII fields separated by LF, prefixed with AADHINI-IPC-V1 plus LF, in this order: client_id, timestamp, nonce, request_id, uppercase method, exact path?query, lowercase body_sha256.

The exact request-target is retained, not silently normalized. Dot segments, fragments, backslashes, malformed percent escapes and non-origin-form targets are rejected. Percent escapes must be uppercase. Android Keystore SHA256withECDSA DER format has a prior device-scoped compatibility PASS. A new disposable Android POC control now signs this exact canonical envelope and exports a public-only vector; the matching Python verifier and tests are included here. Owner-supplied physical Android vector verification is now recorded below (2027-01-01).

## Local test

Run from this directory:

    python -m pip install -r requirements-test.txt
    python -m unittest discover -s tests -v

Tests use generated ephemeral test-only P-256 key pairs and a temporary disposable SQLite database. No persistent owner key, production DB, memory or provider secret is used. Local result: 23/23 tests PASS.

## Security limitations and remaining gates

- Not wired into Core or Gateway. Live Core handlers still need to invoke this verifier before every protected read/mutation; the existing Gateway path must forward the authentication envelope and enforce the transport boundary. No production route is protected by this POC alone.
- OPTIONS preflight helper enforces a narrow allowlist of canonical Aadhini IPC request headers; arbitrary browser-requested headers and malformed header lists are rejected in the isolated POC. Response-header emission and live Gateway wiring remain outside this proof.
- No Android client implementation. No actual Android Keystore signing call, pairing UI, pinned certificate or Aadhini/NiRa integration is included.
- No TLS/certificate pinning. Loopback HTTP is only a local/offline test assumption; signatures do not provide response confidentiality/integrity. Never treat this as a production transport.
- No production key custody. SQLite is deliberately disposable plaintext here; client public-key registry, pairing state and replay ledger must be placed behind the approved encrypted storage/key-custody design.
- No exact-once side-effect guarantee. The unique request claim ensures one accepted claim per request ID in this ledger. Exactly-once behaviour across a capability side effect and a process crash requires idempotency and the business mutation to share a durable transaction/outbox boundary in Core.
- Origin is not yet selected. The real WebView/native request path must be inspected and the exact allowed Origin(s) pinned before enabling browser/WebView access. Tests use a placeholder origin only.
- Python dependency verification: the Termux ARM64 device (Python 3.13.13 / OpenSSL 3.6.3) ran the full POC unittest suite using the installed native `python-cryptography` 48.0.1 package: 23/23 tests PASS (owner-reported physical-device run, 30-Dec-2026). CI remains pinned to `cryptography==46.0.4` for reproducibility. This confirms the suite's tested compatibility with the Termux 48.0.1 runtime; it does not change the CI pin or prove live IPC integration.
- No concurrency, lock-screen, reinstall or key-loss physical-device test. Those remain distinct gates.

No live service was started; no port, Core/Gateway source, APK, key, database or personal memory was changed.


## Android Keystore canonical request vector verifier (new)

The Android POC now exports `wrk06_canonical_ipc_vector.json` with the exact v0.1 canonical bytes, public X.509 DER key and DER signature. It contains no private key and does not contact a service.

From this directory run:

    python verify_android_ipc_vector.py /path/to/wrk06_canonical_ipc_vector.json

The verifier checks the exact canonical envelope, raw body SHA-256, P-256 public key, DER signature and rejection of a tampered body. Automated fixtures are in `tests/test_android_ipc_vector.py`. These are software-generated fixtures; they do not replace the owner's physical Android vector run.

The Android app signing vector is a disposable compatibility test only. Pairing UI/registration, Android network client, TLS/pinning, real Origin, Core/Gateway integration, persistent encrypted replay storage and production authorization remain unimplemented.


## Owner-supplied physical Android canonical vector — offline verifier evidence (2027-01-01)

- Input: owner-supplied `wrk06_canonical_ipc_vector.json` exported by the disposable WRK-06 Android Keystore POC on Motorola Edge 60 Pro / Android 17 / API 37.
- Verification used the current POC `verify_android_ipc_vector.py` verification logic and the matching `canonical_envelope_bytes` rules from `ipc_auth.py`, executed offline against the supplied JSON.
- `ANDROID_CANONICAL_REQUEST_SIGNATURE_VERIFY=PASS`
- `BODY_SHA256_MATCH=PASS`
- `TAMPERED_BODY_REJECTED=PASS`
- `PUBLIC_KEY_CURVE=P-256`; `SIGNATURE_ENCODING=DER`
- Vector markers: `PRIVATE_KEY_EXPORTED=NO`; `PRODUCTION_DATA_TOUCHED=NO`.
- This verifies the supplied Android-generated signature and body binding against the POC canonical-byte contract. It does **not** execute `IPCAuthStore.verify_and_claim`, pairing/registration, timestamp freshness, nonce replay protection or request-ID claim against a Core database. No live Core/Gateway endpoint was contacted.
- Scope remains offline/disposable POC evidence only; no production security sign-off.


## Request-target ambiguity hardening (follow-up)

The follow-up hardens the canonical origin-form target validator before the verifier signs or routes a request:

- Reject percent-encoded path dot segments, slash and backslash so framework decoding cannot create alternate route paths after verification.
- Reject percent-encoded ASCII control bytes (including CR/LF/NUL) in path or query.
- Preserve safe uppercase percent escapes byte-for-byte; lowercase or malformed escapes remain rejected.
- Tests cover encoded traversal, encoded separators, encoded controls and safe query/path escapes.

This is still an isolated protocol POC. The actual HTTP server must supply the exact raw request-target and route using the same representation; this change does not establish live Gateway integration or production approval.
