# AADHINI OS — MASTER ARCHIVE

**Archive status:** Historical audit in progress  \
**Audit baseline date:** 2026-12-24  \
**Scope:** All Aadhini OS / NiRa project-related history, from the earliest available planning through 2026-12-24 morning  \
**Storage decision:** ChatGPT Project + GitHub  \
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
8. Conversation history records intent and decisions, but does not alone prove implementation.

## Archive documents

- [Historical Audit](HISTORICAL_AUDIT_2026-12-24.md) — dated project chronology and verified initial findings.
- [ChatGPT Export Historical Extraction](CHATGPT_EXPORT_HISTORICAL_EXTRACTION_2026-12-24.md) — extraction from all five uploaded conversation JSON files (406 conversations), early Aadhini identity, BIK-E evolution, prototype history, workspace rules and September continuation checkpoint.
- [Source Register](SOURCE_REGISTER.md) — evidence sources and their authority/coverage.
- [Decision Register](DECISION_REGISTER.md) — preserved principles, locked decisions and unresolved discrepancies.
- [Implementation Register](IMPLEMENTATION_REGISTER.md) — repository, device and runtime evidence with status distinctions.
- [Repository Branch Audit](REPOSITORY_BRANCH_AUDIT.md) — main + engineering/prototype branches, commit chronology, Core/Platform/Android implementation notes and test-tree inventory.
- [Runtime and Build Audit](RUNTIME_AND_BUILD_AUDIT.md) — source-level GitHub runtime, memory persistence, ports, avatar dependencies, API-key handling, CI artifact evidence and prioritized device checks.\n- [Phase 1 Runtime & Integration Audit](PHASE1_RUNTIME_INTEGRATION_AUDIT_2026-12-24.md) — read-only Motorola/Termux source audit of Aadhini Core v3, NiRa Core, Bridge v02, Mobile Agent, SQLite inventory, permissions, approvals, scheduler, historical migration scripts and integration gaps.
- [Phase 2 Integration Blueprint](PHASE2_INTEGRATION_BLUEPRINT_2026-12-24.md) — target system boundaries, component ownership, request lifecycle, memory integration, security gates, staged integration sequence and open decisions; planning only.
- [Phase 2 P1.2 Memory & Provider Audit](PHASE2_P1.2_MEMORY_PROVIDER_AUDIT_2026-12-24.md) — read-only audit of three memory stores, provider paths, call sites, approval/scheduler boundaries and database integrity; no source or DB changes.
- [P2-A/P2-B Compatibility-First Gateway Design](P2A_P2B_COMPATIBILITY_FIRST_GATEWAY_DESIGN_2026-12-24.md) — versioned API proposal, legacy endpoint compatibility, staged rollout and test gates; Python transitional backend selected.
- [P2 Gateway G0 Backend Decision & Contract Freeze](P2_GATEWAY_G0_BACKEND_DECISION_AND_CONTRACT_2026-12-24.md) — owner-approved Aadhini Core v3 Python backend, frozen G1 /v1/chat contract, legacy compatibility rules, safe error baseline and G1/G2 gates.
- [P2 Gateway G1 Mocked Contract Test Report](P2_GATEWAY_G1_MOCKED_CONTRACT_TEST_REPORT_2026-12-25.md) — isolated contract reference harness and 14 passing Python unit tests.\n- [P2 Gateway G1 Implementation Report](P2_GATEWAY_G1_IMPLEMENTATION_REPORT_2026-12-25.md) — localhost Gateway adapter, legacy/Bridge routing, 12 mocked integration tests and successful GitHub Actions validation; live Termux/device integration remains pending.

## Project repositories identified

- [Aadhini-AI](https://github.com/sivabalaeswar/Aadhini-AI) — official AI engineering repository.
- [Newavatar](https://github.com/sivabalaeswar/Newavatar) — NiRa avatar Android wrapper and APK workflow.

These repositories remain separate. Their relationship is documented; no merge is implied.

## Completion criteria

The archive is not complete until:
- Existing Library documentation is inventoried and deduplicated without losing source identity.
- All known GitHub repositories, commits, branches, workflows, releases and artifacts are inventoried.
- Termux/mobile/laptop/device implementations are reconciled against actual files and logs.
- Every significant item has a source, date where known, status and confidence/evidence note.
- A final handoff identifies the exact current state and next task without restarting the project.

## Current phase

**Phase 1 runtime/integration audit, Phase 2 P1.2 memory/provider audit and P2-A/P2-B Gateway design completed; implementation gates remain.** Historical export extraction and cross-source reconciliation remain part of the wider archive.  
All five conversation JSON files uploaded for this audit were parsed (406 conversation records). Aadhini-related historical content has been added as a separate supplement. The four companion export metadata/asset files were retained as metadata/context sources; unrelated personal conversation content was excluded.

## Audit status

- Library handoff and canonical design baseline: read through the available full handoff.
- GitHub branch inventory and key source audit: expanded.
- CI artifact evidence: inspected for one successful Aadhini hybrid build and one successful Newavatar build.
- ChatGPT export extraction: five conversation JSON files parsed; historical supplement committed.
- Runtime/device/SQLite reconciliation: Phase 1 and P1.2 read-only Termux inspections completed; seven SQLite databases integrity-checked and backed up; live end-to-end execution remains unverified.
- Phase 2 P1.2: three separate memory stores confirmed; all seven SQLite databases passed integrity_check; provider routing and Bridge executor gaps documented. No application source, database, service or port changed.
- P2-A/P2-B: compatibility-first Gateway design committed; versioned /v1/chat proposal and legacy API preservation matrix documented. Backend choice and live port allocation remain explicit decisions; no runtime implementation started.
- ChatGPT Project upload: pending user action; GitHub archive branch is available now.\n- Phase 1 integration audit: documentation committed; no application source, DB schema, service or port was changed.

**Important:** The historical archive branch remains documentation-focused. The separate `engineering/aadhini-gateway-v1` branch contains the isolated Gateway adapter and mocked tests. The default branch, production Core/NiRa/Bridge/Mobile Agent sources, Android clients, databases and installed APKs remain unchanged.
