# WRK-05C — Final Unified Memory & Storage Reconciliation v1.0

**Authority:** Organizer final reconciliation under Product Owner approval of WRK-05 decisions.
**Status:** Memory policy and target architecture finalized; current Core schema, encryption and device key support remain evidence-gated.
**Baseline:** [WRK-05 Canonical Contract Baseline v1.0](WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md)
**API reconciliation:** [WRK-05A Final API Contract Reconciliation v1.0](WRK-05A_FINAL_API_CONTRACT_RECONCILIATION_v1.0.md)
**Source design reviewed:** Gemini `WRK-05C-SPEC-FINAL`, latest submitted updated copy dated 28 December 2026.

## 1. Authority

- Core is the sole authority for memory reads/writes, scope, retention, expiry state, promotion, encryption, cleanup and deletion.
- Gateway is stateless: validate, redact, correlate and route only. No SQLite/file access or authoritative memory cache.
- Android UI presents memory/storage information and captures explicit consent only.
- No current Core implementation, DB encryption or SQLCipher support is claimed by this specification.

## 2. Final memory scopes

| Logical scope | Visibility and rules |
|---|---|
| Global Personal Memory | Readable by Normal, Work, Task, Emotional and Guardian only. Never supplied to Intimacy by default. |
| Conversation Context | Permanent chat history and session context bound to exactly one `conversation_id` and its immutable vault scope. |
| Mode-Scoped Memory | Separate logical partition per canonical mode. No cross-mode reads except approved promotion. Intimacy data remains physically in the separate Intimacy vault. |
| NiRa Character Identity | Distilled persona/tone/relationship traits. Intimacy-derived traits appear here only after explicit user review and approval. |

All conversation history and conversation-scoped memory rows must carry both conversation identity and vault identity/scope. This applies to `conversation_messages` **and** `memory_items`; scoping only chat messages is incomplete.

## 3. Retention and expiry

### General / Standard modes
- Temporary memory uses `created_at` and `expires_at = created_at + 7 days`.
- At expiry, Core marks the memory expired and immediately excludes it from retrieval.
- Expiry is not deletion.
- General chat history is permanent by default and has no automatic TTL.
- Expiring or deleting a temporary memory never deletes or edits the source conversation/message.
- Older chat history may be offered as a cleanup candidate, but remains until the user selects it and confirms the exact cleanup preview.

### Intimacy
- Intimacy history and Intimacy memories are permanent; no automatic TTL.
- Raw content remains in the isolated encrypted vault.
- Standard modes do not receive raw content, message IDs, timestamps, conversation IDs or verbatim quotes.
- A distilled trait proposal contains only abstract, non-verbatim text; no vault-message foreign key or raw source text.
- Approval is required before writing the trait into main Character Identity.
- Intimacy data is excluded from ordinary cleanup. Deleting it requires a distinct explicit confirmation in an authenticated Intimacy cleanup flow.

## 4. Physical storage boundary — final target

Use two separately encrypted stores:

1. **Main Core store:** global personal memory, standard conversation history, five standard-mode partitions, promotion records, approved Character Identity traits and metadata-only audit.
2. **Intimacy vault:** Intimacy conversation history and Intimacy memory only, encrypted with a distinct key and not mounted/queried by standard-mode retrieval.

SQLCipher is the preferred SQLite encryption implementation, but it is not declared supported until verified on the actual runtime. The key must be protected by Android Keystore when running on Android; any desktop development/runtime must use an appropriate OS secure key store. No plaintext fallback is permitted for production. If secure storage or key retrieval is unavailable, Intimacy and other sensitive persistence fail closed rather than silently writing plaintext.

This is a target physical boundary. Existing databases are not assumed encrypted and are not migrated by this document.

## 5. Explicit promotion rules

- Any cross-scope promotion creates a pending promotion record.
- The proposed target scope and edited preview are shown to the user.
- Only explicit approval writes to the target scope.
- Intimacy-to-Character-Identity promotion permits only abstracted non-verbatim traits.
- A user may reject, edit then approve, or later remove an approved identity trait. None of those actions deletes source Intimacy history.
- No silent promotion, automatic memory distillation into global scope, or raw quote transfer.

## 6. User-controlled storage management

### Monitoring responsibility
- Core reports its own database/WAL size, expired-memory counts, older conversation counts and estimated reclaimable bytes.
- Android reports device free storage when it can.
- If Android does not provide device free-space information, Core reports it as unknown; it must not fabricate device storage status.
- When thresholds are crossed, NiRa prompts the user to review storage; it does not delete anything.

### Cleanup process
1. Show candidates grouped by date, heading or keyword with exact item IDs and byte estimates.
2. User selects individual items/conversations.
3. Core generates a preview that lists exact targets/counts/estimated bytes and a short-lived one-time token bound to the exact ID set, scope and request.
4. Preview is non-mutating.
5. User explicitly confirms the exact preview.
6. Core atomically consumes the token and deletes only the previewed selections.
7. Rejected/expired/replayed/mismatched tokens fail without deletion.
8. Intimacy is excluded from normal cleanup. Separate vault deletion requires a distinct explicit confirmation.
9. Vacuum/compaction occurs only if safe and warranted, outside active chat transactions.

No automatic deletion of expired temporary memory, permanent history or Intimacy data.

## 7. Target Gateway API surfaces

These are **approved target route names from the Gemini proposal**, now adopted as the WRK-05 target API. They are not claims about existing source support. Every route is Gateway-facing and Core-authoritative:

| Method | Target path | Purpose |
|---|---|---|
| POST | `/v1/memory/query` | Scoped retrieval |
| POST | `/v1/memory/write` | Scoped write |
| GET | `/v1/memory/promotions` | List pending promotion/identity proposals |
| POST | `/v1/memory/promotions/{promotion_id}/decision` | Explicit approve/reject/edit |
| GET | `/v1/storage/status` | Core DB metrics + optional Android-reported free bytes |
| GET | `/v1/storage/cleanup-candidates` | Grouped user-review candidates; Intimacy excluded |
| POST | `/v1/storage/cleanup/preview` | Non-mutating exact preview + one-time token |
| POST | `/v1/storage/cleanup/confirm` | Explicitly confirm and delete only previewed IDs |

### Required invariants
- Core validates scope and mode; Gateway does not infer access.
- Every mutation uses a unique Android-generated `request_id` and Core durable idempotency (same payload replay safe; different payload 409).
- Cleanup confirm requires the one-time preview token and `explicit_confirm: true`; token consumption and deletion are one Core transaction.
- API errors use the canonical envelope and stable error mapping from WRK-05A.
- Responses never include raw private memory or SQLite paths/errors.

## 8. Data schema requirements (logical, not final DDL)

Minimum logical entities:
- `system_settings`: global standard-mode default.
- `conversations`: `conversation_id`, nullable sticky `mode_override`, immutable `vault_scope`.
- `chat_messages`: `message_id`, `conversation_id`, `vault_scope`, role/content/time.
- `memory_items`: `memory_id`, `scope_type`, `scope_id`, `conversation_id` where conversation-scoped, `vault_scope`, class/content/heading/keywords, source IDs, creation/expiry/status.
- `promotion_requests`: source/target scopes, proposed abstracted content, pending/approved/rejected, decision metadata.
- `cleanup_confirmation_tokens`: request-bound canonical selection hash, scope, expiry, consumption time.
- `memory_audit_log`: metadata only, no contents, keys or private payloads.
- Separate Intimacy vault entities for Intimacy conversations/messages/memory and identity-trait proposals.

Exact DDL, indexes, foreign keys, SQLCipher version, key derivation and rotation remain implementation details to verify against Core v3 and WRK-06.

## 9. Non-destructive migration

Before any migration:
1. Read-only audit exact DB paths, WAL/journal mode, encryption state, schema/DDL, row counts, integrity and reset behaviour.
2. Create fresh timestamped backups of every database and relevant WAL/SHM files using a safe checkpoint/backup procedure.
3. Compute SHA-256 hashes and verify backup integrity.
4. Provision new stores side-by-side; never overwrite legacy DBs in-place.
5. Migrate deterministic, sanitized/test-copy first; map missing/ambiguous mode/vault labels to Standard/Global review state, **never Intimacy by inference**.
6. Migrate both conversation messages and memory items with explicit conversation/vault scope.
7. Compare row counts, key sets, scope distributions and content hashes on disposable copies.
8. Perform separate cutover and rollback plan only after tests, WRK-06 security evidence and Product Owner acceptance.
9. Do not delete old databases after cutover until separate explicit acceptance.

The earlier Gemini suggestion that an untagged row defaults to Global is allowed only as an explicit migration review bucket with provenance retained; it must not silently become globally retrievable until approved by the migration mapping rules.

## 10. Acceptance tests

1. Global memory visible only in standard modes, never Intimacy by default.
2. Conversation memory cannot leak across conversation IDs.
3. Mode memory cannot leak across modes.
4. Intimacy data unavailable in all five standard modes.
5. Intimacy history persists across app restart and becomes accessible only after explicit authenticated re-entry.
6. Identity trait proposal contains no raw transcript or vault foreign key; no write occurs before explicit approval.
7. 7-day expiry excludes temporary memory but leaves permanent chat history intact.
8. Low-storage prompts and candidate listing cause zero deletes.
9. Preview token is request-bound, short-lived and one-time; altered ID list, scope mismatch, expiry and replay all fail.
10. Confirmation deletes only exact selected IDs and cannot touch Intimacy.
11. Migration dry-run includes both `conversation_messages` and `memory_items`, with backup/hash/integrity evidence.
12. Encryption/key loss or keystore unavailability fails closed; no plaintext fallback.

## 11. Final disposition

**WRK-05C policy and target API reconciliation: COMPLETE.** The latest Gemini specification is accepted with the decisions and corrections above. Its proposed routes are adopted as target routes, not asserted as already implemented. SQLCipher, Android Keystore, current DB schema, encryption state and runtime behaviour remain unverified.

No runtime or database changes, deletion, tests, live service or APK build were performed by this document.
