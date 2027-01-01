# AADHINI OS — REPOSITORY BRANCH AUDIT

**Audit date:** 2026-12-24  
**Repository:** https://github.com/sivabalaeswar/Aadhini-AI  
**Method:** Read-only inspection of branch heads, commit history, recursive trees and selected source/workflow files.  
**No application source was changed.**

## Why this document matters

The default `main` branch is not the only meaningful project checkpoint. The repository contains later engineering/prototype branches, including November 2026 work. Treating `main` alone as the latest implementation would omit significant work. No branch is promoted or declared canonical by this audit.

## Observed branch heads

| Branch | Observed head | Latest commit date | What it contains |
|---|---|---|---|
| `main` | `b5929794c7c06621c68aa930d81859b07ed9f3ac` | 2026-08-11 | Baseline engineering repo; Android app, Core/Platform modules, avatar renderer sources and documentation |
| `engineering/ui-foundation` | `2d4948175cce4a5f8bf424b334b275dd8704fb42` | 2026-08-10 | UI state/navigation/preferences/notification presentation foundation and design documentation |
| `prototype/aadhini-core-engine-v1` | `618d99b8431139997f3e80b65caa63146feb0f86` | 2026-11-22 | Core orchestration, Termux bridge adapter, offline Tamil provider, memory controls, free-first Android milestone |
| `prototype/aadhini-android-hybrid-shell` | `201db5749e212be9da82271a9fd0593c4791729c` | 2026-11-26 | Hybrid Android avatar shell, bundled/validated GLB build pipeline and APK CI |
| `prototype/aanira-v01-live-3d-avatar` | `945e3dd5d040ce96d154f1724e68312a592c02e1` | 2026-11-22 | AaNira live procedural 3D avatar prototype and Android CI |
| `prototype/aanira-v02-fullscreen-avatar` | `22b601f7e88dbdb776aeeec30e0a183fed644a87` | 2026-11-22 | AaNira v02 full-height immersive avatar layout |
| `archive/historical-audit-2026-12-24` | archive branch | 2026-12-24 | Audit documents only; separate from application source |

Commit history inspection returned 100 entries for the default branch's first page and 20-entry windows for the prototype branches. The branch head timestamps above are not a claim that every branch history has been fully paginated.

## Chronology highlights from Git

### 2026-07-30 to 2026-07-31
- Repository scaffolding, Core model definitions, Platform types, Android skeleton and Gradle/CI setup.
- Early engineering review and implementation-status documents were added/updated.
- Early code was moved/reorganized; deleted and replaced files are visible in commit history. Do not assume every historical path still exists.

### 2026-08-10 to 2026-08-11
- Intent, Decision, Context, Memory and Conversation engine work.
- Android provider switching and chat UI.
- Voice input and TextToSpeech output.
- Avatar state model/controller and renderer boundary.
- WebView renderer adapter and Filament renderer foundation/lifecycle.
- Avatar model contract and 3D asset audits.

### 2026-11-21 to 2026-11-22 — Core/runtime prototype
Commit messages record:
- Aadhini Core Runtime on a dedicated port beside NiRa.
- Termux runtime client, health status and offline error handling.
- Memory add/list/forget/pin APIs.
- Conservative opt-in automatic memory extraction.
- Existing NiRa Gemini secret-file reuse documentation.
- Free-first, zero-cost offline Tamil provider baseline.
- Tamil speech input/output preference.
- AaNira v01 and v02 avatar prototypes.

The commit history proves that these changes were committed to prototype branches; the current head source must still be inspected to establish wiring and behaviour.

### 2026-11-23 to 2026-11-26 — Hybrid avatar shell
Commit messages record:
- Camilia/Aadhini GLB asset conversion and validation.
- Android avatar loader and secure WebView asset origin.
- Draco decoder and bundled GLB.
- Camera framing corrections and material repairs.
- A final animation test viewer.
- A successful November 26 hybrid APK workflow run with a 40,311,763-byte artifact.

## Important current-source findings

### Core engine prototype (`prototype/aadhini-core-engine-v1`)
- `AadhiniEngine` is an orchestration entry point with an injected `AIProvider`.
- It detects intent, creates a decision, updates context and records input in `BasicMemoryEngine`.
- `BasicMemoryEngine` stores `SHORT_TERM` memories in a Kotlin mutable list in process memory. It does not itself provide durable storage.
- `AadhiniCoreClient` exists in Platform and defaults to `http://127.0.0.1:8766`. It exposes `/chat`, `/health`, `/mode/switch`, `/memory/add`, `/memory/list`, `/memory/forget` and `/memory/pin`.
- At the inspected branch head, Android `MainActivity` instantiates `AadhiniEngine(OfflineTamilProvider())`, not `AadhiniCoreClient`. The free-first milestone document explicitly says the Termux/Gemini bridge is not on the chat path in that milestone.
- The existence of the client class and API methods is not proof that the app is using the Termux runtime.

### Hybrid Android shell (`prototype/aadhini-android-hybrid-shell`)
- Dedicated workflow downloads an external GLB, validates GLB binary structure, repairs emissive material factors, validates geometry/skin/images/textures, then builds and uploads the debug APK.
- The observed November 26 workflow run succeeded and produced an artifact.
- Filament and WebView renderer files both exist. Their actual active selection must be confirmed from the exact branch-head `MainActivity` and runtime UI; a renderer source file alone does not prove it is active.
- The workflow's GLB download target and the Filament renderer's expected asset name must be checked against each other before treating the model as loaded.

### AaNira v01/v02
- Separate prototype branches exist; they should not be confused with the Newavatar repository.
- v01 includes a live procedural avatar prototype and Android build workflow.
- v02 adds an immersive full-height layout and camera framing work.
- These are prototype milestones, not proof that the final canonical UI or production avatar was released.

## Test inventory

The inspected recursive trees for `main`, `engineering/ui-foundation`, `prototype/aadhini-core-engine-v1`, `prototype/aadhini-android-hybrid-shell`, `prototype/aanira-v01-live-3d-avatar` and `prototype/aanira-v02-fullscreen-avatar` contained no paths matching conventional `test`, `tests`, `androidTest` or `src/test` directories.

This does not rule out manual tests or external test projects. It means no conventional in-repository automated test suite was found in these inspected trees.

## Do not do yet

- Do not merge prototype branches into `main`.
- Do not delete branches.
- Do not select a canonical production branch without owner confirmation.
- Do not replace the Termux runtime with an Android-only implementation.
- Do not infer that a branch's newest commit is necessarily the intended next development base.

## Required next verification

1. Inspect the user's current local Git checkout and branch before any code change.
2. Compare the current Termux runtime package against the Android bridge adapter and its port/API contract.
3. Verify which branch produced the APK actually installed on Motorola Edge 60 Pro.
4. Verify avatar renderer selection, model path and animation mapping on-device.
5. Preserve all branch histories; archive the final branch comparison with commit IDs.
