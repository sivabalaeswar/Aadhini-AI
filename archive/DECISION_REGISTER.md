# AADHINI OS — DECISION REGISTER

**Audit baseline:** 2026-12-24

This register preserves decisions found in the available project documents and conversation context. It is not permission to change implementation.

## Foundational architecture / product decisions

| ID | Decision | Current classification | Evidence |
|---|---|---|---|
| DEC-001 | Aadhini is a Living Digital Intelligence / AI-native OS, not a conventional chatbot | FOUNDATIONAL | v1.0 vision and SRS |
| DEC-002 | Outcome First | FROZEN PRINCIPLE | v1.0 vision |
| DEC-003 | Decision Before Action; Decision Engine controls execution path | FROZEN PRINCIPLE | v1.0 vision, engineering docs |
| DEC-004 | Human remains in control | FROZEN PRINCIPLE | v1.0 vision |
| DEC-005 | Recover before restart; preserve work | FROZEN PRINCIPLE | v1.0 vision |
| DEC-006 | Compatibility over capability | FROZEN PRINCIPLE | v1.0 vision |
| DEC-007 | Models represent knowledge; Engines transform knowledge; Adapters translate | FROZEN | engineering/DECISIONS.md and master handoff |
| DEC-008 | Decision decides WHAT; Execution decides HOW | FROZEN | engineering/DECISIONS.md |
| DEC-009 | Core remains stable; external implementations are replaceable | FROZEN | engineering/DECISIONS.md and master handoff |
| DEC-010 | Do not redesign or restart existing architecture; inspect repository before changes | FROZEN CONTINUATION RULE | AADHINI_MASTER_HANDOFF.md and current user instruction |

## Memory / privacy / worker decisions recovered from history

| ID | Decision | Classification | Notes |
|---|---|---|---|
| DEC-011 | Data begins in Temporary Memory; promotion follows validation | FROZEN PRINCIPLE | v1.0 docs / Memory Engine |
| DEC-012 | Temporary, Permanent and Archive Memory are distinct types | DOCUMENTED | docs/05_Memory_Engine.md |
| DEC-013 | Mode-specific encrypted memory vaults (normal/developer/intimacy) | HISTORICAL DECISION — VERIFY | Available conversation record of decisions 016–018 |
| DEC-014 | Intimacy memory isolation and routed search priority | HISTORICAL DECISION — VERIFY | Available conversation record |
| DEC-015 | Specialist workers are temporary, sandboxed, non-blocking and clean up after reporting | HISTORICAL DECISION — VERIFY | Available conversation record |
| DEC-016 | Destructive cleanup uses review-bin/confirmation before permanent deletion | HISTORICAL DECISION — VERIFY | Available conversation record |
| DEC-017 | Financial/payment automation must stop for explicit confirmation before payment | HISTORICAL DECISION — VERIFY | Available conversation record |

## Current Universal Memory v2 decision

| ID | Decision | Classification | Notes |
|---|---|---|---|
| DEC-018 | Universal Memory v2 storage: cloud | APPROVED | User decision on 2026-12-24 |
| DEC-019 | ChatGPT synchronization: both directions / both sides | APPROVED | User decision on 2026-12-24 |
| DEC-020 | Continue existing Aadhini Core + Termux + SQLite architecture | APPROVED CONSTRAINT | Inspect first; do not restart |
| DEC-021 | Full raw transcripts plus summaries, decisions, timeline, tasks, knowledge and references | PROPOSED ARCHIVE MODEL | Preserve raw evidence; verify exact implementation before claiming it exists |

## UX decisions preserved from handoff

- Tamil-first, English-supported.
- Avatar / Presence Mode is optional and OFF by default.
- No default “How can I help?” greeting.
- No “Continue where we left off”.
- No bottom navigation bar.
- No silent call recording or transcription.
- No guessing gear state.
- TV is a dedicated full-screen environment, not phone mirroring.
- Sensitive lock-screen content requires authentication.
- Do not reintroduce explicitly rejected items without a new owner decision.

See the UI/UX handoff for the full locked, rejected, postponed and unresolved lists.

## Unresolved / discrepancy items

- Which avatar renderer is actively selected in the current app build (WebView vs Filament).
- Current runtime port mapping (historical records mention 8765, 8766 and 8768).
- Which runtime path contains SQLite persistence and how it relates to Termux Bridge v02.
- Actual two-way ChatGPT sync implementation and authentication/data flow.
- Exact current cloud storage provider/schema and encryption details.
- Full historic decision numbering and chronology pending ChatGPT export.


## Canonical product / UX baseline from 2026-11-20 handoff

The canonical design handoff explicitly distinguishes design direction from implementation proof. Preserve these items unless the owner confirms a change:

- One Aadhini identity across device environments; personality remains consistent while behaviour adapts to mode.
- Tamil-first, English-supported, natural Tanglish; text and voice are both supported.
- Normal, Task, Professional/Work, Emotional Support, Presence, Guardian, TV Kids, TV Entertainment, TV Work, BIK-E and Avita Work environments are documented. Exact dialogue scripts and some activation rules remain unresolved.
- Presence/avatar is optional and OFF by default.
- Memory user experience: Recent, Important and Patterns; user can review, edit, pin and forget retained items.
- Privacy/security levels: Normal, Protected and High-risk/privileged; use Android biometric/device credential for protected access.
- No silent call recording, no silent transcription, no automatic read-aloud of ordinary notifications, and no sensitive lock-screen exposure without authentication.
- BIK-E must never guess gear state; safety and riding information take priority.
- TV is a dedicated full-screen environment, not phone mirroring.
- Do not redesign frozen UX, add bottom navigation, force the avatar, or introduce generic chatbot greetings rejected in the handoff.

## Branch and implementation decision status

- The repository has multiple later prototype branches. No branch is selected as the canonical production base by this archive.
- A successful CI run does not establish the installed APK or active renderer.
- The Core Engine v1 branch has both an AadhiniCoreClient adapter and an OfflineTamilProvider path. The inspected MainActivity uses the offline provider at that branch head. Do not assume the Termux client is active.
- Universal Memory v2 remains approved design, not verified implementation. Do not migrate or replace SQLite/cloud components until the live Termux runtime and database are backed up and inspected.
