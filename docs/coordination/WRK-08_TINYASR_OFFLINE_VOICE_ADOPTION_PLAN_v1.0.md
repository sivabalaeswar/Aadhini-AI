# WRK-08 — TinyASR Offline Voice Input Adoption for Aadhini / NiRa v1.0

**Date:** 1 January 2027 (Asia/Kolkata)  
**Status:** READY for architecture review; implementation dependency-gated  
**Reference:** https://github.com/dkaraush/tinyasr  
**Reference branch inspected:** `main`  
**Disposition:** Adopt as a candidate offline dictation/ASR engine; do not add dependency or model binaries until the native integration and device gates are proven.

## 1. Decision and intended value

TinyASR is a Rust speech-recognition library with a C API and quantized INT4 Zipformer model files. The upstream README describes approximately 30–38 MiB compressed speech models for 75 languages, approximately 120 MiB model RAM, streaming partial/final recognition, a higher-accuracy full-context second pass, Silero VAD, end-of-turn detection, word timestamps, and optional spoken-language identification (tinylid; 78 languages).

**Aadhini decision:** evaluate and, if device tests pass, integrate TinyASR as an offline-first *voice input/transcription engine* for Aadhini OS and NiRa. It is not an LLM, conversation brain, wake-word engine, speech synthesizer, or autonomous agent. Transcribed text continues through the existing Aadhini Gateway/Core and policy path; the ASR library receives no authority to invoke tools or actions.

Initial scope is user-initiated push-to-talk/dictation. Do not begin with always-on microphone capture or background wake-word listening.

## 2. Aadhini architecture mapping

```text
Aadhini OS / NiRa microphone UI
        |
        v
Android AudioRecord + RECORD_AUDIO runtime permission
        |
        v
Native Audio Adapter (mono, 16 kHz, float [-1, 1])
        |
        +--> optional Silero VAD / tinylid language selection
        |
        v
TinyASR Rust static library via JNI (bounded worker thread)
        |
        +--> partial transcript / committed words / final transcript
        |
        v
Aadhini Voice Input Adapter (normalizes events; user can edit/cancel)
        |
        v
Existing authenticated Gateway --> Aadhini Core --> existing model/provider routing
```

- No second AI brain, task authority, or memory database.
- TinyASR output is untrusted user input. It must not bypass normal prompt-injection defenses, confirmation rules, Core approvals, idempotency, or tool permissions.
- The Android app owns microphone permission and visible recording state. The Core remains authoritative for chat, tasks, memory, approvals and actions.
- Offline transcription must work without a network connection once the compatible model files are downloaded.
- Cloud ASR/provider fallback, if ever added, must be explicit and visibly disclosed; do not silently upload microphone audio. Default policy is local-only audio processing.

## 3. Upstream technical facts verified from README, INTEGRATION.md and C headers

- Native library is Rust, exposed as a static library and C API. Android integration instructions use `cargo build --release --features c-api --target aarch64-linux-android` and a small JNI bridge.
- Models are separate downloadable files, not bundled into the library. Upstream points to Hugging Face `TelegramMessenger/TinyASR` and a `models.json` manifest.
- Speech model files are approximately 30–38 MiB compressed; Silero VAD approximately 2 MiB; tinylid approximately 4 MiB; tinypar approximately 0.7 MiB (optional). The loaded recognizer is reported around 120 MiB RAM.
- Audio passed to TinyASR is mono 16 kHz float in [-1, 1]. The C API calls block; they must run off the UI thread.
- Streaming sessions return JSON events: `commit`, `partial`, `replace`, `eou`. File mode is a higher-accuracy full-context path with bounded audio RAM.
- A recognition call accepts exactly one language code. TinyLID selects a language from a candidate list; it may still return its best guess when the speech is outside the candidates, so confidence/fallback rules are mandatory.
- Upstream requires resolving the best model entry per language code using the highest manifest `version` not greater than `tinyasr_version()`. Never download/load a model newer than the library version. Update atomically; keep the previous compatible model until the new one loads successfully.
- Upstream reports Tamil in its benchmark: FLEURS WER/CER 25.0/8.2 and Common Voice 17 WER/CER 28.6/4.8. These are upstream-reported dataset metrics, not an Aadhini device result and not a guarantee of real-world Tamil/Tanglish accuracy. Require owner-device evaluation with Tamil, English and code-switching samples before choosing it as default.
- Upstream performance figures are vendor/project-reported (e.g. Galaxy Z Fold7). Do not extrapolate speed, thermals, battery use or quality to the Motorola Edge 60 Pro without measurement.

## 4. Initial feature scope

### Phase A — offline push-to-talk/dictation
1. User explicitly taps microphone; Android asks for `RECORD_AUDIO` permission when needed.
2. Show clear recording indicator, elapsed time and STOP/cancel; stop on permission loss, app lifecycle interruption or owner cancellation.
3. Capture audio only during the explicit session. No background/boot capture, no always-on listener, no hidden upload.
4. Resample/convert to mono 16 kHz float [-1, 1] with tested clipping and channel handling.
5. Run TinyASR on a bounded native worker thread; never block UI thread.
6. Display streaming partial text distinctly from committed text. On finish, run the higher-accuracy file pass only when user/session policy permits and resource budget allows.
7. Let user edit, discard or accept transcript before it enters the existing chat composer. Sending a message remains a separate user action.
8. Preserve word timestamps only where useful; do not persist raw audio by default.

### Phase B — language choice and Tamil/code-switch evaluation
- Offer explicit language selection as the reliable path; begin with Tamil and English if the selected model manifest provides compatible entries.
- Evaluate tinylid only over a constrained candidate list derived from enabled keyboards/app/system/user-selected languages, not all 78 languages by default.
- Do not switch language on a weak early prediction. Keep last confirmed/user-selected language as fallback; use speech-duration-aware confidence thresholds and re-decode from the start if switching.
- Test Tamil script output, spoken English, Tamil-English code-switching, railway/work vocabulary and names with owner-provided consented samples. No samples are committed to Git.
- If Tamil accuracy or Tanglish handling is inadequate, keep TinyASR optional and retain existing/manual input path; do not market it as a universal replacement.

### Phase C — optional reuse in NiRa
- Share the same native ASR library and model cache only through a defined app-private/shared component with explicit access controls. Do not create separate canonical memory.
- Reuse the same permission, recording indicator, STOP, transcript-edit and no-audio-upload rules.
- NiRa avatar lip-sync/TTS and wake-word detection remain separate workstreams.

## 5. Model and storage lifecycle

- Fetch the manifest and models only from the upstream documented source over HTTPS; pin/record manifest version, model URL, version, expected size and SHA-256 where upstream publishes a trustworthy digest. If no digest is published, compute one after download and verify it on every subsequent load; transport TLS alone is not an integrity substitute.
- Implement the exact compatibility resolver from `INTEGRATION.md`: per language code, choose highest model version <= `tinyasr_version()`; helpers follow the same version rule; normalize case and underscore/hyphen as specified.
- Do not bundle all 75 languages. Download only owner-selected languages and required helper models. Show download size and storage use.
- Download to a temporary file, validate integrity and compatibility, then atomically rename. Keep old working model until new model has loaded successfully. Delete obsolete models only after no active session references them.
- Store model files in app-private storage. No user transcript/audio/model content in Git, ordinary logs or analytics.
- Raw microphone buffers should be short-lived and bounded. Do not persist recordings by default; any future recording feature needs its own explicit consent and retention controls.
- Keep model files separate from application binary to avoid unnecessarily inflating APK size. Provide an explicit download/remove model UI.

## 6. Android native integration constraints

- Verify the actual Aadhini-OS package/build system and native bridge before choosing JNI/NDK wiring. Do not assume the WebView can or should call the library directly.
- Build for supported Android ABIs; initial target is `aarch64-linux-android` (ARM64), then add other ABIs only if required.
- Pin Rust toolchain, NDK, Cargo dependency graph and upstream commit/tag. Audit build scripts and transitive dependencies before adopting.
- Wrap the C API behind a narrow JNI interface. Validate all pointers, lengths, language codes and lifecycle transitions; map native errors to typed app errors. No raw C pointer crosses into WebView.
- One model object may serve multiple sessions per upstream contract, but do not assume concurrent model/session safety beyond documented behavior. Serialize model load/unload and bound parallel sessions.
- Use Android AudioRecord (or existing approved capture abstraction) with runtime permission, audio focus and lifecycle handling. No accessibility permission is needed for ASR.
- CPU affinity/fast-core pinning and thread count are performance optimizations only; do not apply upstream example affinity code until measured and reviewed for Android compatibility/power impact.
- Keep the library out of privileged action authorization. A transcript can fill a composer, but actions and side effects still require the existing Core policy.

## 7. Security, privacy and failure behavior

- Default local-only audio. Network access is limited to explicit model downloads/updates; transcription itself must not need network.
- No raw audio, transcript, language guess, or model text in diagnostic logs by default. Use metadata-only metrics (duration, error code, model version, resource use) only with privacy review.
- Microphone permission denial/revocation, interruption, native crash/error, missing model, incompatible model version, OOM risk, low storage or no-speech must fail safely and return control to manual text entry.
- A low-confidence language guess must not silently choose a wrong language; retain last confirmed language and offer one-tap correction.
- A model update must not make the previous working model unavailable until the replacement passes validation.
- Transcript is untrusted text. Never interpret ASR output as an authorization token or a direct command to invoke native tools.
- STOP/cancel must end capture immediately, close the session, release buffers and discard unaccepted transcript if the user chooses discard.

## 8. Test and acceptance gates

1. Build reproducibility: pinned upstream revision/toolchain and successful ARM64 Android static library + JNI build.
2. Unit tests for manifest resolver, per-language version selection, manifest downgrade, model integrity, atomic update and rollback.
3. Audio tests for resampling, mono/stereo conversion, clipping, silence/noise and bounded buffers.
4. Native lifecycle tests for load/session/finish/free, error handling, cancellation, repeated sessions and memory release.
5. Permission tests: first request, denial, revocation during capture, background/interruption and STOP.
6. Functional transcript tests for Tamil, English and Tamil-English code-switching on owner-consented samples; report WER/CER and human usability, not only upstream numbers.
7. Device performance on Motorola Edge 60 Pro: cold/warm load time, first partial latency, real-time factor, peak RAM, CPU/thermal/battery impact, model storage, long session stability.
8. Offline tests prove transcription works with network disabled after model download; packet/log audit proves audio is not transmitted.
9. UI tests prove partial/committed/final transcript semantics, edit/discard/accept, and send remains a separate user action.
10. CI exact-head Android build and instrumentation pass; owner physical-device validation before enabling by default.
11. If any quality/resource/privacy gate fails, keep feature optional/disabled and retain manual/cloud existing paths.

## 9. License and attribution

Upstream repository states Apache-2.0 applies to tinyasr and its model files. It notes Silero VAD is MIT and training data primarily YODAS v3 (ESPnet, CC BY 3.0) with per-source attribution in the dataset card. Preserve upstream license, copyright and third-party notices in any distribution. This plan copies no source code and downloads no model files.

## 10. Dependencies, exclusions and current disposition

**Dependencies:** native Android integration audit; supported ABI/toolchain verification; WRK-06 security boundary before connecting transcript submission to protected Gateway routes; product-owner language/quality acceptance; no blocking dependency on WRK-07 Action Agent.

**Exclusions:** always-on microphone/wake word; background recording; automatic audio upload; TTS; avatar lip-sync; automatic command execution; full replacement of existing voice input before Tamil/device tests; wholesale fork of TinyASR.

**Current state:** WRK-08 is READY for planning/evaluation only. No TinyASR source, Cargo dependency, native library, model, APK or runtime permission was added/changed. No microphone capture or network download occurred.
