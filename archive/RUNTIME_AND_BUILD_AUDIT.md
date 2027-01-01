# AADHINI / NiRa — RUNTIME AND BUILD AUDIT

**Audit date:** 2026-12-24  
**Scope:** Read-only source inspection of Aadhini-AI branches and Newavatar main.  
**Important:** This is not a fresh inspection of the user's phone. Device runtime conclusions remain pending.

## 1. Architecture vs current implementation

### Aadhini-AI default `main`
Inspected files:
- `aadhini-android/src/main/kotlin/ai/aadhini/android/ui/MainActivity.kt`
- `aadhini-android/src/main/kotlin/ai/aadhini/android/core/AadhiniCore.kt`
- `aadhini-core/src/main/kotlin/ai/aadhini/core/engine/BasicMemoryEngine.kt`
- `aadhini-android/src/main/kotlin/ai/aadhini/android/ai/GeminiProvider.kt`
- `aadhini-android/build.gradle.kts`

Findings:
- MainActivity loads `file:///android_asset/avatar.html` into a WebView.
- Voice input uses Android's speech-recognition intent; TTS uses Android TextToSpeech.
- MainActivity instantiates `AadhiniCore` and routes typed/voice text through it.
- AadhiniCore runs BasicIntentEngine, BasicDecisionEngine, BasicContextEngine, BasicMemoryEngine and BasicConversationEngine.
- BasicMemoryEngine stores records in a Kotlin mutable list, typed SHORT_TERM. This is process memory, not durable SQLite.
- The Gemini provider is present and calls the Gemini HTTP API directly. The inspected source names `gemini-2.0-flash-lite`; build configuration reads `GEMINI_API_KEY` from an environment variable into BuildConfig. Never put the actual key in this archive.
- The default provider in the inspected AadhiniCore source is `demo`.

### Core-engine prototype (`prototype/aadhini-core-engine-v1`)
Inspected files:
- `aadhini-core/.../AadhiniEngine.kt`
- `aadhini-core/.../BasicMemoryEngine.kt`
- `aadhini-platform/.../AadhiniCoreClient.kt`
- `aadhini-platform/.../OfflineTamilProvider.kt`
- `aadhini-android/.../MainActivity.kt`
- `docs/FREE_FIRST_ANDROID_MILESTONE.md`

Findings:
- The three-module architecture is preserved: Core → Platform → Android.
- AadhiniCoreClient has a default base URL of `http://127.0.0.1:8766` and provides health, chat, mode and memory endpoints.
- The Android MainActivity at this branch head injects `OfflineTamilProvider` into AadhiniEngine. It does not instantiate AadhiniCoreClient in the inspected chat path.
- The offline provider is intentionally deterministic and explicitly not an LLM.
- The Free-first milestone says paid API calls are not required, voice uses Android speech-recognition intent and TTS, and Termux bridge is not used by chat in this milestone.
- The Kotlin BasicMemoryEngine remains an in-memory list. The Termux client has memory API methods, but their existence does not prove that the runtime is connected or that Android uses them.

**Interpretation:** The repository contains a bridge adapter design and a separate offline-first Android milestone. They are alternative/iterative implementation states; do not combine their status into one claim without checking the user's actual installed branch/build.

## 2. Termux and port discrepancies

Historical context mentions:
- 8765 — earlier Master Engine / avatar-local-chat configuration.
- 8766 — Aadhini Core Runtime / Termux bridge; also the default in AadhiniCoreClient.
- 8768 — a separate historical health/memory test endpoint.

Newavatar `index.html` config currently points to:
- `http://127.0.0.1:8765/chat`

The latest Universal Memory v2 instruction says continue existing Aadhini Core + Termux + SQLite architecture, and the available context records Termux Bridge v02 on port 8766.

Do not blindly change any port. First inspect actual running Termux process, startup script, listening socket and API routes on the user's device. The 8765 and 8766 references may belong to separate services or versions.

## 3. Memory and Universal Memory v2

Confirmed project design:
- Temporary, Permanent and Archive memory types.
- Recent, Important and Patterns as user-facing categories.
- User controls: Remember this, Forget this, Pin and review.
- Every new item begins in Temporary Memory and is promoted only after validation.

Latest owner decision (2026-12-24):
- Universal Memory v2 storage: cloud.
- ChatGPT sync: both directions.
- Preserve the existing Aadhini Core + Termux + SQLite architecture.
- Inspect existing implementation before upgrades; do not restart.

Current source evidence:
- Aadhini Kotlin BasicMemoryEngine is volatile in-process memory.
- AadhiniCoreClient defines HTTP memory endpoints.
- The inspected repository trees do not contain the Python Termux runtime implementation or an obvious durable SQLite implementation.
- Historical notes mention SQLite and a Termux runtime, but the exact current device package was not freshly inspected in this audit.

Therefore:
- Cloud storage + two-way ChatGPT sync is APPROVED design, NOT VERIFIED implementation.
- SQLite persistence is NOT VERIFIED by the inspected GitHub source.
- Do not create a new schema or migrate data until current device DB files, schema and backups are inspected.

## 4. Newavatar repository source audit

Repository: https://github.com/sivabalaeswar/Newavatar

Observed files:
- `NiraAvatar/app/src/main/java/ai/nira/avatar/MainActivity.kt`
- `NiraAvatar/app/src/main/assets/index.html`
- `NiraAvatar/app/src/main/assets/js/three.min.js`
- `NiraAvatar/app/src/main/assets/js/GLTFLoader.js`
- `NiraAvatar/app/src/main/assets/js/OrbitControls.js`
- `NiraAvatar/app/src/main/assets/avatar.glb`
- `.github/workflows/build-newavatar.yml`

Findings:
- Android wrapper uses WebViewAssetLoader with the `https://appassets.androidplatform.net/assets/index.html` origin.
- File picker accepts a user-selected GLB.
- WebView enables JavaScript and DOM storage; file access is disabled.
- The Android manifest sets `usesCleartextTraffic=true` for the local HTTP backend.
- Despite bundled local Three.js files, index.html imports Three.js, GLTFLoader and OrbitControls from jsDelivr CDN URLs. The current page is therefore not fully offline as written.
- Avatar page's local chat endpoint points to port 8765, not the 8766 port used by AadhiniCoreClient / recent Termux Core notes.
- The page stores the Gemini API key in WebView localStorage and sends requests directly to Google's Gemini endpoint. The UI comment says it is saved on the phone; localStorage is not an encrypted secrets vault. Treat this as a security hardening item, not as a claim that a key was exposed in this audit.
- Bundled `avatar.glb` is only 1,948 bytes in the inspected Git tree. It must be validated as the intended model; a filename alone does not establish that it is the final avatar.
- README documents the APK output path as `app/build/outputs/apk/debug/app-debug.apk`.

## 5. CI/build evidence

### Aadhini hybrid Android APK
Observed run:
https://github.com/sivabalaeswar/Aadhini-AI/actions/runs/45745299415

- Status/conclusion: completed / success.
- All listed steps succeeded: checkout, GLB download, GLB repair/validation, JDK 21, Android SDK, Gradle assembleDebug and artifact upload.
- Artifact name: `aadhini-hybrid-debug-apk`.
- Artifact size: 40,311,763 bytes.
- This is evidence of a successful CI build and artifact upload, not Motorola installation or UX validation.

The default `main` branch's older `.github/workflows/build.yml` contains the placeholder artifact path `**/APK-BUILD-FOLDER/outputs/apk/debug/*.apk`. That path does not match the normal module output shown in the Termux guide. The later hybrid workflow uses the explicit `aadhini-android/build/outputs/apk/debug/*.apk` path and requires the file to exist.

### Newavatar Android APK
Observed run:
https://github.com/sivabalaeswar/Newavatar/actions/runs/48771327108

- Status/conclusion: completed / success.
- Build and upload steps succeeded.
- Artifact name: `NewAvatar-debug-apk`.
- Artifact size: 2,355,259 bytes.
- Workflow uploads `NiraAvatar/app/build/outputs/apk/debug/app-debug.apk` and uses `if-no-files-found: error`.
- Artifact was reported not expired at audit time.
- This proves the workflow uploaded an APK; it does not prove the model or chat/backend worked on the phone.

## 6. Automated test inventory

No conventional `test`, `tests`, `androidTest` or `src/test` paths were found in the inspected recursive trees for:
- main
- engineering/ui-foundation
- prototype/aadhini-core-engine-v1
- prototype/aadhini-android-hybrid-shell
- prototype/aanira-v01-live-3d-avatar
- prototype/aanira-v02-fullscreen-avatar

CI builds are not a substitute for unit, integration, recovery, privacy or device tests.

## 7. Prioritized verification checklist

1. **Protect current data:** make a read-only backup of Termux runtime folder, SQLite files and relevant config; redact secrets in any shared logs.
2. **Identify live processes:** inspect actual running services and listening ports (8765/8766/8768) without restarting them.
3. **Inspect DB:** locate SQLite files, run schema-only inventory and integrity check on a copy; never modify the original during audit.
4. **Map API contract:** compare live `/health`, `/chat`, `/memory/*` endpoints with AadhiniCoreClient and Newavatar.
5. **Trace installed APK:** identify package/version/build branch and verify which APK is currently installed on Motorola.
6. **Avatar offline test:** verify CDN dependencies, model asset validity, renderer, animation clips and GLB upload.
7. **Security review:** replace localStorage API-key handling with an owner-controlled secret mechanism only after confirming the chosen architecture; avoid cleartext exposure beyond loopback.
8. **Universal Memory v2 design:** only after 1–4, map source-of-truth, cloud replication, conflict handling, deletion propagation, encryption, ChatGPT sync limits and restore/recovery.
