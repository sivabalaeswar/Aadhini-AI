# AADHINI OS — IMPLEMENTATION REGISTER

**Audit baseline:** 2026-12-24

Status vocabulary:
- **DOCUMENTED** — described in project docs.
- **COMMITTED** — source file/commit exists in GitHub.
- **BUILD OBSERVED** — CI/build result observed.
- **DEVICE TESTED** — explicit device test evidence found.
- **VERIFIED** — current behaviour independently checked.
- **UNRESOLVED** — evidence conflicts or is incomplete.

| Area | Evidence currently found | Status | Next verification |
|---|---|---|---|
| Core models | Core model files in Aadhini-AI tree | COMMITTED | Compile and map all model types |
| Engine interfaces | Engine interface files in Core | COMMITTED | Compare against frozen contracts |
| Basic engines | Basic Context, Conversation, Decision, Intent, Memory engine files | COMMITTED | Inspect logic and tests |
| Platform | Adapter, Capability, Conversation, Infrastructure, Plugin, Scheduler, Task, Voice modules | COMMITTED | Build and interface audit |
| Android app | Gradle Android module, manifest, MainActivity, UI resources | COMMITTED | Rebuild current main branch |
| AI provider | DemoProvider and GeminiProvider; provider manager | COMMITTED | Verify provider configuration without exposing secrets |
| Text/voice interaction | Historical commits for chat input, speech recognition and TTS | COMMITTED | Verify current code and physical-device tests |
| Avatar state/controller | Historical commits and current avatar files | COMMITTED | Verify lifecycle integration |
| WebView avatar | avatar.html and WebAvatarRenderer; MainActivity loads Android asset WebView | COMMITTED | Verify current rendering on device |
| Filament avatar | FilamentAvatarRenderer source and historical commits | COMMITTED | Verify active wiring, build dependency and renderer lifecycle |
| Aadhini APK CI | Recent Actions runs include success and failure | BUILD OBSERVED | Inspect workflow artifact path and exact run artifacts |
| NiRa Avatar Android wrapper | Newavatar repository contains NiraAvatar app and Three.js assets | COMMITTED | Verify APK installation and model rendering |
| Newavatar APK CI | One observed successful workflow run | BUILD OBSERVED | Verify artifact download/install and on-device behaviour |
| Termux AI Bridge | Historical path and files server.py, .env, requirements.txt, start.sh | DOCUMENTED / HISTORY | Inspect actual current device package and redact secrets |
| NiRa Core runtime | Historical nira_engine.py path and health endpoints | DOCUMENTED / HISTORY | Inspect current service, port, process and logs |
| SQLite persistence | Mentioned in architecture/runtime history; one specific v02 inspection reported no persistence in that package | UNRESOLVED | Inspect all relevant DB paths and schemas |
| Universal Memory v2 | Cloud storage + two-way ChatGPT sync approved | APPROVED / NOT VERIFIED | Audit current code before designing migration |
| BIK-E | Hardware and UI design documented; sensor selection recorded in project history | DOCUMENTED | Inventory actual purchased/connected modules and test evidence |
| TV environment | Product concept and feature groups documented | DOCUMENTED | No implementation proof found in this pass |
| Security / Guardian | Architecture and UX rules documented | DOCUMENTED | Audit actual permission gates and tests |

## GitHub repositories

### Aadhini-AI
https://github.com/sivabalaeswar/Aadhini-AI

Observed root-level areas include:
- `aadhini-core/`
- `aadhini-platform/`
- `aadhini-android/`
- `docs/`
- `engineering/`
- `agents/`
- `api/`
- `database/`
- `backend/`
- `frontend/`
- `prompts/`

### Newavatar
https://github.com/sivabalaeswar/Newavatar

Observed project:
- `NiraAvatar/`
- Android WebView wrapper
- Three.js r128 local assets
- bundled `avatar.glb`
- GitHub Actions workflow `.github/workflows/build-newavatar.yml`

## Important rule

A source file existing in Git is not proof that its class is called at runtime. A successful CI run is not proof that a particular artifact was installed. Keep evidence levels separate.


## Additional verified source/CI details (2026-12-24)

| Area | Additional evidence | Updated status | Required follow-up |
|---|---|---|---|
| Later Aadhini branches | Core Engine v1, Hybrid Shell, AaNira v01/v02 and UI foundation branches exist | COMMITTED / BRANCHES NOT MERGED | Identify owner-intended working branch from local checkout and installed APK |
| Termux bridge adapter | AadhiniCoreClient exists with 8766 default and chat/health/memory APIs | COMMITTED; WIRING UNVERIFIED | Compare live Termux routes and check whether current Android build calls it |
| Offline Tamil provider | OfflineTamilProvider is injected by core-engine-v1 MainActivity | COMMITTED | Validate current Motorola build and speech services |
| Durable SQLite memory | Kotlin BasicMemoryEngine uses mutable in-process list; repo tree does not include Termux Python runtime | NOT VERIFIED IN GITHUB SOURCE | Inspect actual Termux package and database files on device |
| Universal Memory v2 | Cloud + bidirectional ChatGPT sync approved | APPROVED / NOT IMPLEMENTED OR VERIFIED | Audit actual current persistence/sync implementation before migration |
| Aadhini hybrid CI | Successful run 45745299415; 40,311,763-byte artifact | BUILD OBSERVED | Confirm artifact identity and device installation |
| Newavatar CI | Successful run 48771327108; 2,355,259-byte artifact | BUILD OBSERVED | Install/test; inspect actual bundled model |
| Newavatar CDN dependencies | index.html imports Three.js/GLTFLoader/OrbitControls from jsDelivr | SOURCE VERIFIED | Make local bundled assets authoritative if offline behaviour is required |
| Newavatar API key storage | Gemini key stored in WebView localStorage; direct Gemini request | SOURCE VERIFIED / SECURITY REVIEW NEEDED | Move to secure owner-controlled secret handling after architecture review |
| Newavatar local chat URL | index.html points to 8765 while Core adapter defaults to 8766 | SOURCE VERIFIED / CONTRACT MISMATCH | Inspect live service ports; do not change blindly |
| Avatar renderer | WebView and Filament sources exist; Filament asset name and runtime selection need reconciliation | PARTIAL / UNRESOLVED | Trace active renderer and asset path in selected branch and device build |
| Automated tests | No conventional test directories found in six inspected branch trees | NOT FOUND IN REPO TREES | Add tests only within existing architecture after baseline audit |
