# WRK-05C — Memory & Storage Evidence Reconciliation Checkpoint

**Date:** 31 December 2026  
**Work item:** WRK-05C / Issue #7  
**Branch:** `coordination/wrk-05c-memory-evidence-checkpoint`  
**Scope:** Read-only GitHub evidence reconciliation; no runtime or database work.

## 1. Executive disposition

**Documentation/evidence reconciliation: COMPLETE for the currently available source evidence.**  
**Current Core schema/runtime conformance: PARTIAL / NOT FULLY VERIFIED.**  
**WRK-05C implementation: OPEN.**  
**Live integration / production storage: NO-GO.**

Gemini Pro's report is an accurate account of its own environment limitation: it could not access the repository or execute the audit. It is not a completed WRK-05C audit and does not invalidate the existing source evidence already recorded in the canonical repository.

This GitHub-connected review refreshed the canonical handoff, registry, WRK-05C final contract, WRK-05A contract, WRK-06 security baseline, source-conformance report and Issue #7. It also searched the repository for the hash-identified Core source. The Termux Core source file itself is not present in the GitHub repository's searchable source set; its content is represented only by previously captured, hash-bound sanitized excerpts in the existing WRK-05 source-conformance report. Therefore this checkpoint does not claim a fresh direct read of the live Termux file.

## 2. Refreshed canonical authority

The following mainline documents were read before this checkpoint:

- `CURRENT_STATUS.md` — blob `52662c2ef0c236ffb2bb089893c7a25864aac353`.
- `WRK_REGISTRY_v0.1.json` — blob `594b2f9c01e53a33ddfa88128edf12c083d2ff2a`.
- `WRK-05C_FINAL_MEMORY_STORAGE_RECONCILIATION_v1.0.md` — current mainline policy.
- `WRK-05A_FINAL_API_CONTRACT_RECONCILIATION_v1.0.md`.
- `WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md`.
- `WRK-06_SECURITY_TRANSPORT_DESIGN_v0.1.md`.
- `WRK-06_WEBVIEW_ASSETLOADER_HARDENING_CHECKPOINT_2026-12-30.md`.
- `WRK-05_SOURCE_CONFORMANCE_AND_FINAL_GATE_2026-12-29.md`.
- `WRK-05_SOURCE_VS_CONTRACT_GAP_AUDIT_2026-12-29.md`.
- Issue #7, which remains OPEN and assigns Gemini the independent memory analysis while ChatGPT owns final reconciliation.

The approved contract remains authoritative. The four logical memory scopes are Global Personal Memory, Conversation Context, Mode-Scoped Memory and NiRa Character Identity. The physical target remains a separately encrypted main Core store plus a separately encrypted Intimacy vault. These are target requirements, not current implementation claims.

## 3. Source evidence actually available

The existing WRK-05.1/05.2/05.3 evidence records the following Core v3 source identity:

- Termux path: `/data/data/com.termux/files/home/aadhini_core/app/aadhini_engine_v3.py`.
- SHA-256: `a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608`.
- The prior semantic review extracted allowlisted schema/handler excerpts without importing or executing project code, opening databases, or inspecting secrets/private memory.

The source-conformance report records these specific findings for the inspected Core v3 declarations/functions:

1. `conversation_messages` has no `conversation_id` or `vault_scope` in the inspected declaration.
2. `memory_items` has category/content/pinned/created_at fields; the inspected declaration does not show scope ID, conversation identity, vault scope or expiry.
3. `relevant_memories()` reads a shared memory set without conversation/mode scope filters.
4. `/memory/list` returns memory content; `/memory/add`, `/memory/forget` and `/memory/pin` perform direct CRUD in the selected handlers.
5. No promotion workflow, 7-day retrieval-expiry behaviour, separate Intimacy vault, cleanup preview/one-time confirmation or scoped memory API is evidenced in those excerpts.

These findings are bounded to the hash-identified file and extracted declarations/functions. They do not prove the state of uninspected code, database encryption, runtime routing or every middleware layer.

## 4. Memory/storage conformance matrix

| Area | Evidence result | Disposition |
|---|---|---|
| Core sole memory authority | Target policy says Core owns all memory operations; inspected Core handlers perform basic CRUD. Gateway/Android ownership must remain non-authoritative. | Target ownership accepted; end-to-end route ownership still needs implementation proof. |
| Global Personal Memory | Existing shared memory CRUD exists; no explicit scope enforcement in inspected excerpts. | PARTIAL / target scope not evidenced. |
| Conversation Context | No conversation identity on inspected message/memory declarations; retrieval is not conversation-filtered. | GAP. |
| Mode-Scoped Memory | No scope/mode partition filter evidenced for memory retrieval. | GAP. |
| NiRa Character Identity | No approved-trait promotion workflow evidenced. | GAP. |
| Intimacy isolation | No separate vault, distinct key or standard-mode denial evidenced in inspected Core excerpts. | GAP; no claim that current DB is plaintext. |
| 7-day temporary expiry | No expiry field or retrieval exclusion evidenced. | GAP. |
| Permanent chat history | Existing history exists, but conversation/vault partitioning and no-TTL policy are not evidenced by the selected source excerpt. | PARTIAL / needs direct source verification. |
| Promotion consent | No pending proposal/approval workflow evidenced. | GAP. |
| Cleanup | No candidate grouping, exact preview, request-bound one-time token or atomic confirmation evidenced. | GAP. |
| Encryption / SQLCipher | Database connection implementation and DB files were not opened in the prior audit; current encryption state is unknown. | UNVERIFIED. |
| Key custody | WRK-06 has Android-native SQLCipher and disposable Android↔Termux file-format feasibility evidence, but no proof that the production Termux Core uses SQLCipher or can safely obtain the production DB key. | UNVERIFIED for Core production runtime. |
| Migration | No migration executed; no DB or WAL/SHM inspected in this checkpoint. | NOT STARTED / correctly gated. |

## 5. Contract reconciliation notes

- Do not interpret the phrase “six modes” as six separate databases. The canonical memory contract requires logical mode partitions and a separate physical Intimacy vault.
- Conversation-scoped memory must carry conversation identity and immutable vault scope. Both conversation-message rows and memory-item rows require scope; fixing only chat history is insufficient.
- Expiry is retrieval exclusion, not deletion. Seven-day temporary-memory expiry must never delete source chat history.
- Intimacy history and memory are permanent and isolated. Only abstract, non-verbatim identity traits may be proposed; explicit user approval is required before promotion.
- Cleanup is user-controlled: candidate list → selection → exact preview → explicit confirmation → atomic one-time token consumption and deletion. Ordinary cleanup excludes Intimacy.
- The WRK-05C cleanup-token semantics are required by the final contract. Do not substitute an unbound generic confirmation flag.
- SQLCipher is preferred but is not declared production-supported until the actual Core runtime and key-custody path are verified. No plaintext fallback is allowed for production.

## 6. Gemini report disposition

Gemini's response is classified as **BLOCKED — environment access limitation**, not as a technical failure and not as completion. Its suggested audit checklist is directionally useful, with the following contract corrections:
- use the four canonical logical scopes, not an assumed independent database for every mode;
- preserve the one separate encrypted Intimacy vault target;
- verify both message and memory-item scope;
- use the canonical exact-preview / short-lived one-time token / atomic confirmation cleanup flow;
- distinguish SQLCipher library feasibility from production Core encryption and Android Keystore key custody.

No Gemini branch, commit, file, test or implementation is claimed.

## 7. Security and execution boundaries

WRK-06 remains IN_PROGRESS and production security sign-off remains NOT GRANTED. Existing disposable SQLCipher feasibility evidence does not authorize production migration or prove the Core runtime's encryption/key custody.

No database, WAL/SHM, row, chat, private memory, `.env`, secret, key, service, port, device, APK or production source was accessed or changed in this checkpoint. No tests or migration were run. This is a documentation/evidence reconciliation, not a security certification.

## 8. Remaining gates and next action

1. Obtain a fresh owner-run, read-only, hash-verified sanitized excerpt capture from the exact Termux Core file if current source content has changed or if additional functions are needed. Exclude database contents, secrets, .env, chat and private memory.
2. Map actual Core route declarations and memory/storage handlers to the approved WRK-05C target routes; mark each present/partial/absent, with exact source identity.
3. Design an additive schema/migration plan covering conversation messages and memory items, promotion records, cleanup tokens and separate Intimacy vault entities. Do not execute it on a live DB.
4. Complete WRK-06 key custody, Core runtime SQLCipher compatibility and fail-closed proof.
5. Implement only in a separately authorized isolated Core branch after canonical source, security and one-writer gates are satisfied.
6. Run mocked/unit tests, ephemeral local HTTP tests and disposable-copy migration/integrity tests as separate evidence tiers. Physical-device/live integration remains separately gated.

**Final result:** WRK-05C read-only evidence reconciliation is complete for the currently available evidence. The memory/storage implementation and production acceptance remain OPEN; no live integration or migration is authorized by this checkpoint.
