# WRK-05B — Final Mode Isolation Reconciliation v1.0

**Authority:** Organizer final reconciliation under Product Owner's approval of the WRK-05 canonical decisions.
**Status:** Policy and target design finalized; source/device evidence and implementation remain gated.
**Baseline:** [WRK-05 Canonical Contract Baseline v1.0](WRK-05_CANONICAL_CONTRACT_BASELINE_v1.0.md)
**API reconciliation:** [WRK-05A Final API Contract Reconciliation v1.0](WRK-05A_FINAL_API_CONTRACT_RECONCILIATION_v1.0.md)
**Source design reviewed:** Antigravity WRK-05B report, branch `docs/wrk-05b-05f-final-reports` @ `aefe850f47d67e2b823e52cbdebbacf554847e21`.

## 1. Final mode vocabulary

Only six tokens are canonical in new APIs and persistent Core records:

| Mode | Token | Global default eligible |
|---|---|---|
| Normal | `normal` | Yes |
| Work | `work` | Yes |
| Task | `task` | Yes |
| Emotional | `emotional` | Yes |
| Guardian | `guardian` | Yes |
| Intimacy | `intimacy` | **No** |

Gateway compatibility only:
- `companion` maps to `normal`.
- `bike`, `tv_kids`, `tv_entertainment`, `tv_work`, and `avita_work` are client/environment metadata, never conversation modes.
- New Core records must not persist legacy aliases.

## 2. Final mode state and resolution

Core is the only authority for mode state.

1. One persistent global default, initially `normal`.
2. Each conversation has a nullable, sticky `mode_override`.
3. `NULL` means dynamically inherit the current global default.
4. Explicit mode selection through the dedicated mode-switch operation updates only that conversation's override.
5. Changing the global default affects conversations with no override only.
6. Changing one conversation override cannot modify another conversation or the global default.
7. Clearing an override returns that conversation to dynamic global-default inheritance.

### Chat field semantics — final resolution

- In an ordinary `POST /v1/chat`, an optional `mode` is a **one-turn hint only**. It may affect that turn's requested response mode, but it must never write or alter the stored conversation override.
- If no one-turn hint is supplied, Core resolves the conversation override, then the global default.
- A persistent mode change is a separate explicit mode-switch action.
- A user-interface mode switch combined with its first chat turn is one logical atomic operation: Core commits the new override and the associated chat turn together, or commits neither.
- Gateway must not simulate this by calling a global `/mode/switch` followed by a separate message-only `/chat`.

The exact route path and body shape for the explicit mode-switch action are defined as target API in WRK-05A reconciliation. Existing runtime route support remains unverified.

## 3. Conversation identity and vault boundary

- Android creates and retains a stable unique `conversation_id` when a new conversation is created.
- Canonical `/v1/chat` requires `conversation_id`; Gateway validates and forwards it unchanged. Core creates or loads the corresponding conversation row.
- Gateway does not invent a replacement ID for canonical requests.
- Legacy `POST /chat` without a conversation ID is isolated to a dedicated legacy conversation slot and cannot access Intimacy.
- Each conversation is assigned an immutable `vault_scope`: `standard` or `intimacy`. The scope is selected when the conversation is first created and cannot be converted later.
- Switching from Standard to Intimacy, or vice versa, opens/creates a separate conversation in the correct vault. No history or memory is moved across this boundary by a mode switch.

## 4. Intimacy activation and lifecycle

- Intimacy cannot be the global default.
- Activation is allowed only through a direct, explicit, user-initiated in-app action.
- Scheduler, background task, notification, boot, automation, classifier, LLM intent inference or other non-interactive flow cannot activate Intimacy.
- Intimacy access requires an authenticated interactive session. Session identity is bound to the current app launch and the explicitly opened Intimacy conversation.
- Fully closing and reopening the app starts in `normal`; an Intimacy session is never auto-resumed. The user must explicitly unlock/re-enter Intimacy.
- Persistent Intimacy history remains available after re-authenticated explicit re-entry.
- A Core-process restart reset is **not** a Product Owner lifecycle requirement and must not be added as an acceptance criterion. A process restart may naturally clear volatile in-memory grants; that implementation side effect must not be represented as the approved app lifecycle policy.

## 5. Intimacy history and NiRa identity

- Intimacy history and memories are permanent and isolated in a separate encrypted vault.
- Standard modes cannot query, retrieve, enumerate or receive raw Intimacy content, quotes, dates, IDs or messages.
- NiRa may create a proposed, abstracted, non-verbatim character-trait candidate from an explicit Intimacy session.
- The candidate must not retain raw transcript text, a direct vault-message foreign key, or sensitive source details.
- Only explicit user approval writes an approved trait into the main NiRa Character Identity scope.
- Rejection discards the proposal. Removing an approved identity trait never deletes or changes the underlying Intimacy history.
- Ordinary memory cleanup never includes the Intimacy vault. Vault deletion requires a separate explicit confirmation.

## 6. Final logical persistence model

Core must persist, at minimum, the following logical information (physical DDL remains evidence-gated):

- `system_settings.default_conversation_mode` — one of the five standard modes.
- `conversations(conversation_id, mode_override, vault_scope, created_at, updated_at)`.
- `conversation_messages` — every row bound to `conversation_id` and `vault_scope`.
- `memory_items` — every row bound to its memory scope and vault; conversation-scoped items must include `conversation_id` / source conversation identity and must not become globally visible by omission.
- Volatile interactive-session grant — tied to authenticated session and Intimacy conversation; never used as persistent global mode state.

**Migration correction:** WRK-05B's earlier proposal to add `conversation_id` / `vault_scope` only to `conversation_messages` was incomplete. The migration and retrieval model must scope both conversation messages and `memory_items`. Existing tables are not overwritten; see WRK-05C migration controls.

## 7. Mode-switch API target and Core transaction

The target surface is:
- `GET /v1/mode/default`
- `PUT /v1/mode/default` — standard modes only; reject Intimacy.
- `GET /v1/conversations/{conversation_id}/mode`
- `PUT /v1/conversations/{conversation_id}/mode` — set explicit override.
- `PUT /v1/conversations/{conversation_id}/mode` with `mode: null` — clear override and resume inheritance.
- `POST /v1/session/reset` — invoked on app cold start to invalidate the prior app-launch session and start Normal, without deleting history.

These are **target routes**, not claims that current Core or Gateway already implements them. They must use the standard request ID/error/idempotency contract and be delegated to Core.

Mode-switch + first chat:
- One logical operation and one `request_id`.
- Core resolves the requested mode, obtains the model response, then atomically commits the conversation override and associated chat records. On any failure before commit, no partial mode/message state is committed.
- A same-ID replay returns the prior result; a different payload under the same ID returns 409 `idempotency_conflict`.

## 8. Corrected acceptance tests

1. Six canonical tokens accepted; five legacy context tokens never accepted as modes.
2. `companion` maps to `normal` only at Gateway legacy boundary.
3. Global default affects only conversations with NULL override.
4. Setting/clearing Conversation A override never alters Conversation B or the global default.
5. An ordinary chat `mode` hint does not persist or alter the sticky override.
6. Explicit mode-switch persists only the selected conversation override.
7. Mode-switch + chat commits atomically; injected provider failure leaves no partial mode/message update.
8. App force-close/reopen starts Normal and never auto-resumes Intimacy; test does not require a Core restart.
9. Scheduler/background/notification/classifier Intimacy activation is rejected.
10. Standard/Intimacy vault scope cannot be converted; cross-vault reads return no data.
11. Both `conversation_messages` and `memory_items` remain correctly scoped through migration and retrieval.
12. Explicit Intimacy re-entry restores its own persistent history; standard modes never receive raw history.

## 9. Final disposition

**WRK-05B policy/design reconciliation: COMPLETE.** Antigravity's earlier sticky mode-field behaviour and Core-restart lifecycle assumption are superseded by this document and the Canonical Contract Baseline v1.0.

**Evidence gates remain:** capture the exact Termux Core v3 source snapshot/hash; inspect current schema read-only; verify Android app-launch/session signalling; verify encryption/key custody under WRK-06; implement and run the tests listed above.

No runtime code, UI, database, port, APK or Termux service was changed or tested by this document.
