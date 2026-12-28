# AADHINI OS — SOURCE REGISTER

**Audit date:** 2026-12-24

| Source ID | Source | Evidence type | Coverage / notes |
|---|---|---|---|
| SRC-001 | Aadhini OS v1.0 Part 1 Vision and Philosophy | Library document | Foundational project purpose and principles |
| SRC-002 | Aadhini OS v1.0 Document 001 | Library document | SRS start; architecture freeze label |
| SRC-003 | AMD Master Documentation PDF | Library document | Large multi-part architecture series; requires systematic extraction |
| SRC-004 | Aadhini Master Documentation AMD 001–200 | Library document | Enterprise/master architecture and roadmap |
| SRC-005 | AADHINI_MASTER_HANDOFF.md | Library handoff | 1,218 lines; continuation rules, architecture, UI, BIK-E, TV, avatar, implementation checkpoint |
| SRC-006 | Aadhini UI/UX Master Handoff | Library handoff | Frozen UX, locked/rejected/postponed/unresolved details |
| SRC-007 | Aadhini-AI GitHub repository | GitHub repository | Core, Platform, Android, docs, engineering, avatar code |
| SRC-008 | Aadhini-AI commit history | GitHub API | Up to 100 commits inspected in current pass |
| SRC-009 | Aadhini-AI Actions runs | GitHub API | Recent runs inspected; mixed success/failure |
| SRC-010 | Newavatar GitHub repository | GitHub repository | NiRa avatar Android wrapper and workflow |
| SRC-011 | Newavatar Actions run | GitHub API | One observed successful APK workflow |
| SRC-012 | Historical ChatGPT context retrieval | Conversation history summary | Earlier partial chronology and runtime notes |
| SRC-013 | Current conversation (2026-12-24) | User-approved scope and storage decision | Archive storage both; scope all; preserve existing architecture |
| SRC-014 | Termux/NiRa package and runtime | Conversation history reference | Exact device state not yet freshly inspected |
| SRC-015 | ChatGPT Data Export — five conversations JSON files | User-provided raw export; parsed locally | 406 conversation records, May–Nov 2026; Aadhini-related history extracted in CHATGPT_EXPORT_HISTORICAL_EXTRACTION_2026-12-24.md |
| SRC-016 | ChatGPT export metadata/asset companion JSON files | User-provided export metadata | Four companion files; used for export context, not treated as conversation transcripts |

## Source authority

- Actual repository files and Git history are authoritative for what is committed.
- Actual device files/logs and test outputs are authoritative for what runs on-device.
- Frozen handoff/decision documents are authoritative for approved design intent unless the owner supersedes them.
- Conversation history records intent, reasoning and decisions, but does not alone prove implementation.
- CI records prove only the exact workflow outcome they report.
- Where sources disagree, create a discrepancy record and verify; do not silently overwrite history.

## Additional source records from the 2026-12-24 branch/runtime audit

| Source ID | Source | Evidence type | Coverage / notes |
|---|---|---|---|
| SRC-017 | Aadhini-AI branch list and branch-head commits | GitHub API | main, engineering/ui-foundation, core-engine-v1, hybrid-shell, AaNira v01/v02 |
| SRC-018 | Aadhini-AI Core/Platform/Android source on core-engine prototype | GitHub source | AadhiniEngine, BasicMemoryEngine, AadhiniCoreClient, OfflineTamilProvider and MainActivity |
| SRC-019 | Aadhini-AI hybrid APK workflow and run 45745299415 | GitHub workflow + Actions artifact | Successful CI run and 40,311,763-byte APK artifact |
| SRC-020 | Newavatar source and workflow | GitHub source | WebView wrapper, index.html, local JS files, GLB and build workflow |
| SRC-021 | Newavatar Actions run 48771327108 | GitHub workflow + Actions artifact | Successful CI run and 2,355,259-byte APK artifact |
| SRC-022 | AADHINI_Canonical_Design_Handoff_v1.0.docx | Library document | 20 Nov 2026 canonical product, UX, privacy, device and implementation baseline |
| SRC-023 | AADHINI_MASTER_HANDOFF.md continuation (sections 33–39) | Library handoff | AI development rules, implementation order and master checkpoint |
| SRC-024 | Repository Branch Audit | GitHub archive document | Branch-level chronology and evidence |
| SRC-025 | Runtime and Build Audit | GitHub archive document | Runtime and build discrepancies |
| SRC-026 | ChatGPT Export Historical Extraction | GitHub archive document | Chronological extraction of the 406-conversation export and historical project decisions |

## Coverage limitations

- The five conversation JSON files were all parsed; 406 conversation records were present.
- Aadhini-related matches were extracted across 62 records, with incidental matches excluded from project decisions.
- The export's represented conversation dates end in November 2026. Later December activity is sourced from the current project context and separate runtime/repository audit.
- The export metadata/asset companion files do not substitute for additional conversation transcripts.
- This extraction is a historical evidence supplement, not proof that every discussed feature was implemented.
