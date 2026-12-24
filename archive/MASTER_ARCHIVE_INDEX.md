# AADHINI OS — MASTER ARCHIVE

**Archive status:** Historical audit in progress  
**Audit baseline date:** 2026-12-24  
**Scope:** All Aadhini OS / NiRa project-related history, from the earliest available planning through 2026-12-24 morning  
**Storage decision:** ChatGPT Project + GitHub  
**Git branch:** `archive/historical-audit-2026-12-24`

## Purpose

This archive is the continuity and evidence index for the existing Aadhini OS project. It consolidates historical conversations, approved decisions, architecture documents, implementation records, GitHub evidence, device tests, failures, corrections and future work.

This is a continuation archive, not a new-project brief. It must not restart, replace or redesign the existing architecture.

## Authority rules

1. Preserve frozen/locked architecture and decisions unless the owner explicitly changes them.
2. Inspect the real repository and running implementation before making implementation claims or edits.
3. Distinguish IDEA, APPROVED, IN PROGRESS, IMPLEMENTED, TESTED, VERIFIED, DEFERRED and REJECTED.
4. A design document is not proof of implementation; a source file is not proof of a successful build; a successful build is not proof of physical-device validation.
5. Preserve contradictory records as discrepancies until reconciled. Never silently choose one.
6. Keep existing repositories separate. Do not merge, rename, restructure or rewrite code as part of this archive.
7. Never include API keys, passwords, tokens, private credentials or sensitive personal information in this archive.
8. ChatGPT conversation export is required to complete the all-conversations historical extraction. Current context and retrieved Library material are partial sources, not a substitute for the export.

## Archive documents

- [Historical Audit](HISTORICAL_AUDIT_2026-12-24.md) — dated project chronology and verified initial findings.
- [Source Register](SOURCE_REGISTER.md) — evidence sources and their authority/coverage.
- [Decision Register](DECISION_REGISTER.md) — preserved principles, locked decisions and unresolved discrepancies.
- [Implementation Register](IMPLEMENTATION_REGISTER.md) — repository, device and runtime evidence with status distinctions.

## Project repositories identified

- [Aadhini-AI](https://github.com/sivabalaeswar/Aadhini-AI) — official AI engineering repository.
- [Newavatar](https://github.com/sivabalaeswar/Newavatar) — NiRa avatar Android wrapper and APK workflow.

These repositories remain separate. Their relationship is documented; no merge is implied.

## Completion criteria

The archive is not complete until:
- The user's ChatGPT export is obtained and all Aadhini-related conversations are extracted.
- Existing Library documentation is inventoried and deduplicated without losing source identity.
- All known GitHub repositories, commits, branches, workflows, releases and artifacts are inventoried.
- Termux/mobile/laptop/device implementations are reconciled against actual files and logs.
- Every significant item has a source, date where known, status and confidence/evidence note.
- A final handoff identifies the exact current state and next task without restarting the project.

## Current phase

**Phase 1 — Historical Audit / source collection.**  
No application source code has been modified by this archive operation.


## Additional audit documents (2026-12-24)

- [Repository Branch Audit](REPOSITORY_BRANCH_AUDIT.md) — main + engineering/prototype branches, commit chronology, Core/Platform/Android implementation notes and test-tree inventory.
- [Runtime and Build Audit](RUNTIME_AND_BUILD_AUDIT.md) — source-level runtime, memory persistence, ports, avatar dependencies, API-key handling, CI artifact evidence and prioritized device checks.

## Newly discovered branch checkpoints

The Aadhini-AI repository has later branches beyond `main`: `prototype/aadhini-core-engine-v1`, `prototype/aadhini-android-hybrid-shell`, `prototype/aanira-v01-live-3d-avatar`, `prototype/aanira-v02-fullscreen-avatar` and `engineering/ui-foundation`. These branches have not been merged by this archive. Their exact head commits and differences are recorded in the branch audit.

## Updated audit status

- Library handoff and canonical design baseline: read through the available full handoff.
- GitHub branch inventory and key source audit: expanded.
- CI artifact evidence: inspected for one successful Aadhini hybrid build and one successful Newavatar build.
- Runtime/device/SQLite reconciliation: pending fresh inspection on the user's devices.
- Full ChatGPT conversation extraction: pending Data Export upload.
- ChatGPT Project upload: pending user action; GitHub archive branch is available now.

**Important:** The audit branch contains documentation only. No application source code, prototype branch, default branch or installed APK was changed by the archive work.
