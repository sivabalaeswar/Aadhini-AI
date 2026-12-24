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
| SRC-012 | Historical ChatGPT context retrieval | Conversation history summary | Partial chronology and runtime notes; not a full export |
| SRC-013 | Current conversation (2026-12-24) | User-approved scope and storage decision | Archive storage both; scope all; preserve existing architecture |
| SRC-014 | Termux/NiRa package and runtime | Conversation history reference | Exact device state not yet freshly inspected |

## Source authority

- Actual repository files and Git history are authoritative for what is committed.
- Actual device files/logs and test outputs are authoritative for what runs on-device.
- Frozen handoff/decision documents are authoritative for approved design intent unless the owner supersedes them.
- Conversation history records intent, reasoning and decisions, but does not alone prove implementation.
- CI records prove only the exact workflow outcome they report.
- Where sources disagree, create a discrepancy record and verify; do not silently overwrite history.

## Required source acquisition

Full ChatGPT Data Export is still required to satisfy the user's request for all Aadhini conversations. This register must be expanded with conversation IDs, titles, timestamps and extracted message ranges after import.
