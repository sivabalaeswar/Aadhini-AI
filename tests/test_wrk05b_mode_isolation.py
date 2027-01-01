"""Focused WRK-05B mode isolation, authority, Intimacy vault, and loopback HTTP tests."""
from __future__ import annotations

import json
import os
import sqlite3
import tempfile
import time
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from backend.core_mode_isolation import (
    CANONICAL_MODES,
    CoreModeError,
    CoreModeStore,
    LEGACY_CONTEXT_TOKENS,
    LEGACY_DEFAULT_CONVERSATION_ID,
    NON_INTERACTIVE_ACTIVATION_SOURCES,
    make_core_handler,
    migrate_legacy_core_tables,
    migrate_legacy_intimacy_rows_staged,
)
from gateway_server import Gateway, Handler, UpstreamFailure


class WRK05BCoreAuthorityUnitTests(unittest.TestCase):
    """Tier 1 unit & isolated CoreModeStore verification."""

    def setUp(self) -> None:
        self.observed_contexts = []

        def provider(ctx):
            self.observed_contexts.append(ctx)
            return {
                "reply": f"{ctx['effective_mode']}::{ctx['conversation_id']}::{ctx['message']}",
                "provider": "Gemini",
                "model": "gemini-2.5-flash",
                "action_status": "response_only",
                "memory_used": bool(ctx["memories"]),
                "memory_saved": True,
            }

        self.store = CoreModeStore(provider_fn=provider, intimacy_key=os.urandom(32))

    def tearDown(self) -> None:
        self.store.close()

    def test_01_canonical_modes_and_context_tokens(self):
        defaults = self.store.get_default_mode()
        self.assertEqual(defaults["global_default_mode"], "normal")
        self.assertEqual(tuple(defaults["supported_modes"]), CANONICAL_MODES)

        with self.assertRaises(CoreModeError) as ctx:
            self.store.chat(conversation_id="conv-1", message="hi", mode_hint="companion")
        self.assertEqual(ctx.exception.http_status, 400)

        for token in LEGACY_CONTEXT_TOKENS:
            with self.subTest(token=token), self.assertRaises(CoreModeError) as tok_ctx:
                self.store.chat(conversation_id="conv-1", message="hi", mode_hint=token)
            self.assertEqual(tok_ctx.exception.http_status, 400)

        res = self.store.chat(
            conversation_id="conv-1",
            message="navigate home",
            environment="bike",
            request_id="req-ctx-ok",
        )
        self.assertEqual(res["mode"], "normal")
        self.assertEqual(self.observed_contexts[-1]["environment"], "bike")

    def test_02_per_conversation_isolation_and_dynamic_default_inheritance(self):
        # Initially both A and B inherit global default ("normal").
        self.assertEqual(self.store.get_conversation_mode("conv-a")["effective_mode"], "normal")
        self.assertEqual(self.store.get_conversation_mode("conv-b")["effective_mode"], "normal")

        # Global default -> "work" updates both unset conversations dynamically.
        self.store.set_default_mode("work", request_id="def-1")
        self.assertEqual(self.store.get_conversation_mode("conv-a")["effective_mode"], "work")
        self.assertEqual(self.store.get_conversation_mode("conv-b")["effective_mode"], "work")

        # Explicit sticky override on conv-a -> "task"; conv-b stays "work".
        sw = self.store.switch_conversation_mode("conv-a", mode="task", request_id="sw-a-1")
        self.assertEqual(sw["effective_mode"], "task")
        self.assertEqual(sw["mode_override"], "task")
        self.assertEqual(self.store.get_conversation_mode("conv-b")["effective_mode"], "work")

        # Changing global default -> "guardian" affects unset conv-b, NOT sticky conv-a.
        self.store.set_default_mode("guardian", request_id="def-2")
        self.assertEqual(self.store.get_conversation_mode("conv-a")["effective_mode"], "task")
        self.assertEqual(self.store.get_conversation_mode("conv-b")["effective_mode"], "guardian")

        # Clearing conv-a override (mode=None) restores dynamic inheritance -> "guardian".
        clr = self.store.switch_conversation_mode("conv-a", mode=None, request_id="sw-a-clr")
        self.assertIsNone(clr["mode_override"])
        self.assertEqual(clr["effective_mode"], "guardian")
        self.assertEqual(clr["mode_source"], "global_default")

    def test_03_one_turn_hint_never_mutates_sticky_override(self):
        self.store.switch_conversation_mode("conv-hint", mode="work", request_id="sw-work")
        hinted = self.store.chat(
            conversation_id="conv-hint",
            message="feeling anxious",
            mode_hint="emotional",
            request_id="hint-1",
        )
        self.assertEqual(hinted["mode"], "emotional")
        self.assertEqual(hinted["mode_source"], "one_turn_hint")
        self.assertFalse(hinted["override_persisted"])

        # Subsequent turn without hint returns to sticky "work".
        follow_up = self.store.chat(
            conversation_id="conv-hint",
            message="resume backlog",
            request_id="hint-2",
        )
        self.assertEqual(follow_up["mode"], "work")
        self.assertEqual(follow_up["mode_source"], "conversation_override")
        self.assertEqual(self.store.get_conversation_mode("conv-hint")["mode_override"], "work")

    def test_04_atomic_switch_plus_first_chat_rollback_and_idempotency(self):
        failing_flag = {"fail": True}

        def flaky_provider(ctx):
            if failing_flag["fail"]:
                raise RuntimeError("transient provider outage")
            return {"reply": f"ok:{ctx['effective_mode']}:{ctx['message']}"}

        store = CoreModeStore(provider_fn=flaky_provider)
        try:
            with self.assertRaises(CoreModeError) as err:
                store.switch_conversation_mode(
                    "conv-atom",
                    mode="task",
                    message="Create checklist",
                    request_id="atom-fail-1",
                )
            self.assertEqual(err.exception.http_status, 503)
            # Rolled back completely: no sticky override, no messages.
            state = store.get_conversation_mode("conv-atom")
            self.assertIsNone(state["mode_override"])
            self.assertEqual(store.get_conversation_history("conv-atom"), [])

            # Now succeed cleanly.
            failing_flag["fail"] = False
            ok_res = store.switch_conversation_mode(
                "conv-atom",
                mode="task",
                message="Create checklist",
                request_id="atom-ok-1",
            )
            self.assertEqual(ok_res["effective_mode"], "task")
            self.assertEqual(ok_res["reply"], "ok:task:Create checklist")
            self.assertEqual(len(store.get_conversation_history("conv-atom")), 2)

            # Replay exact request_id + payload returns cached output without duplicating turns.
            replay = store.switch_conversation_mode(
                "conv-atom",
                mode="task",
                message="Create checklist",
                request_id="atom-ok-1",
            )
            self.assertEqual(replay["reply"], "ok:task:Create checklist")
            self.assertEqual(len(store.get_conversation_history("conv-atom")), 2)

            # Same request_id + different payload -> 409 idempotency_conflict.
            with self.assertRaises(CoreModeError) as conflict:
                store.switch_conversation_mode(
                    "conv-atom",
                    mode="work",
                    message="Create checklist",
                    request_id="atom-ok-1",
                )
            self.assertEqual(conflict.exception.http_status, 409)
            self.assertEqual(conflict.exception.code, "idempotency_conflict")
        finally:
            store.close()

    def test_05_idempotency_records_expire_after_30_days(self):
        first = self.store.chat(
            conversation_id="conv-retention",
            message="first logical request",
            request_id="retention-request",
        )
        self.assertEqual(first["reply"], "normal::conv-retention::first logical request")
        self.store._main_db.execute(
            "UPDATE idempotency_records SET created_at = ? WHERE request_id = ?",
            (time.time() - (30 * 24 * 60 * 60) - 1, "retention-request"),
        )
        self.store._main_db.commit()

        # After the retention window, the expired ID is no longer a replay
        # identity and can be treated as a new logical request.
        second = self.store.chat(
            conversation_id="conv-retention",
            message="second logical request after expiry",
            request_id="retention-request",
        )
        self.assertEqual(second["reply"], "normal::conv-retention::second logical request after expiry")
        self.assertEqual(len(self.store.get_conversation_history("conv-retention")), 4)

        # A fresh record is still replay-safe within the retention window.
        replay = self.store.chat(
            conversation_id="conv-retention",
            message="second logical request after expiry",
            request_id="retention-request",
        )
        self.assertEqual(replay, second)
        self.assertEqual(len(self.store.get_conversation_history("conv-retention")), 4)

    def test_concurrent_same_request_id_same_payload_replays_one_side_effect(self):
        provider_calls = []
        provider_lock = threading.Lock()

        def provider(ctx):
            with provider_lock:
                provider_calls.append(ctx["message"])
            time.sleep(0.02)
            return {"reply": "one durable result"}

        store = CoreModeStore(provider_fn=provider)
        barrier = threading.Barrier(8)

        def submit():
            barrier.wait(timeout=3)
            return store.chat(
                conversation_id="concurrent-same",
                message="same logical request",
                request_id="concurrent-same-r1",
            )

        try:
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(lambda _index: submit(), range(8)))
            self.assertEqual(len(provider_calls), 1)
            self.assertTrue(all(result == results[0] for result in results))
            self.assertEqual(len(store.get_conversation_history("concurrent-same")), 2)
            count = store._main_db.execute(
                "SELECT COUNT(*) FROM idempotency_records WHERE request_id = ?",
                ("concurrent-same-r1",),
            ).fetchone()[0]
            self.assertEqual(count, 1)
        finally:
            store.close()

    def test_concurrent_same_request_id_different_payload_conflicts(self):
        provider_calls = []
        provider_lock = threading.Lock()

        def provider(ctx):
            with provider_lock:
                provider_calls.append(ctx["message"])
            time.sleep(0.02)
            return {"reply": "one accepted payload"}

        store = CoreModeStore(provider_fn=provider)
        barrier = threading.Barrier(2)

        def submit(message):
            barrier.wait(timeout=3)
            try:
                return ("ok", store.chat(
                    conversation_id="concurrent-conflict",
                    message=message,
                    request_id="concurrent-conflict-r1",
                ))
            except CoreModeError as exc:
                return ("error", exc.http_status, exc.code)

        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(submit, ("payload-A", "payload-B")))
            successes = [item for item in results if item[0] == "ok"]
            conflicts = [item for item in results if item[0] == "error"]
            self.assertEqual(len(successes), 1)
            self.assertEqual(len(conflicts), 1)
            self.assertEqual(conflicts[0][1:], (409, "idempotency_conflict"))
            self.assertEqual(len(provider_calls), 1)
            self.assertEqual(len(store.get_conversation_history("concurrent-conflict")), 2)
        finally:
            store.close()

    def test_05_intimacy_guards_cross_vault_immutability_and_cipher(self):
        # Global default cannot be intimacy.
        with self.assertRaises(CoreModeError) as d_err:
            self.store.set_default_mode("intimacy", request_id="def-int")
        self.assertEqual(d_err.exception.http_status, 400)

        # Non-interactive sources and omitted activation_source blocked.
        for src in list(NON_INTERACTIVE_ACTIVATION_SOURCES) + [None]:
            with self.subTest(activation_source=src), self.assertRaises(CoreModeError) as i_err:
                self.store.switch_conversation_mode(
                    f"int-{src}",
                    mode="intimacy",
                    activation_source=src,
                    request_id=f"req-block-{src}",
                )
            self.assertEqual(i_err.exception.http_status, 403)

        # Interactive Intimacy activation succeeds and stores ciphertext in intimacy_db.
        secret_text = "private closeness reflection 42"
        sw = self.store.switch_conversation_mode(
            "conv-int",
            mode="intimacy",
            activation_source="user_interactive",
            message=secret_text,
            request_id="int-open-1",
        )
        self.assertEqual(sw["vault_scope"], "intimacy")
        self.store.save_memory(conversation_id="conv-int", content="confidential intimacy pref")

        # Raw SQLite bytes in intimacy_db must not expose plaintext.
        raw_msg = self.store._intimacy_db.execute(
            "SELECT sealed_content FROM intimacy_messages WHERE conversation_id='conv-int' LIMIT 1"
        ).fetchone()
        self.assertNotIn(secret_text.encode("utf-8"), bytes(raw_msg["sealed_content"]))

        # Standard modes never enumerate or read Intimacy IDs, history, or memories.
        self.store.chat(conversation_id="conv-std", message="hello standard", request_id="std-1")
        visible_convs = self.store.list_conversations_for_mode("normal")
        self.assertIn("conv-std", visible_convs)
        self.assertNotIn("conv-int", visible_convs)
        self.assertEqual(
            [m["content"] for m in self.store.list_memories(requesting_mode="normal")],
            [],
        )
        with self.assertRaises(CoreModeError) as h_err:
            self.store.get_conversation_history("conv-int", requesting_mode="normal")
        self.assertEqual(h_err.exception.http_status, 403)

        # Cross-vault conversion is forbidden in both directions.
        with self.assertRaises(CoreModeError) as x1:
            self.store.switch_conversation_mode(
                "conv-std",
                mode="intimacy",
                activation_source="user_interactive",
                request_id="x-1",
            )
        self.assertEqual(x1.exception.http_status, 403)
        with self.assertRaises(CoreModeError) as x2:
            self.store.switch_conversation_mode("conv-int", mode="normal", request_id="x-2")
        self.assertEqual(x2.exception.http_status, 403)

        # Legacy /chat rejects intimacy.
        with self.assertRaises(CoreModeError) as leg:
            self.store.chat(
                conversation_id=LEGACY_DEFAULT_CONVERSATION_ID,
                message="hello",
                mode_hint="intimacy",
                activation_source="user_interactive",
                is_legacy_endpoint=True,
                request_id="leg-int",
            )
        self.assertEqual(leg.exception.http_status, 403)

    def test_06_app_close_reopen_resets_to_normal_without_core_restart(self):
        self.store.set_default_mode("work", request_id="pre-def")
        self.store.switch_conversation_mode(
            "conv-int-reset",
            mode="intimacy",
            activation_source="user_interactive",
            message="intimacy turn 1",
            request_id="pre-int",
        )

        # Simulate app close & reopen inside the same live Core process.
        reset_res = self.store.reset_session(request_id="rst-1", reason="app_close_reopen")
        self.assertEqual(reset_res["active_mode"], "normal")
        self.assertEqual(reset_res["global_default_mode"], "work")
        self.assertFalse(reset_res["intimacy_active"])
        self.assertFalse(reset_res["intimacy_resumed"])

        self.assertEqual(self.store.get_default_mode()["global_default_mode"], "work")
        conv_state = self.store.get_conversation_mode("conv-int-reset")
        self.assertEqual(conv_state["effective_mode"], "normal")
        self.assertFalse(conv_state["intimacy_active"])
        self.assertTrue(conv_state["requires_explicit_unlock"])

        # Attempting to chat in conv-int-reset without explicit interactive unlock fails.
        with self.assertRaises(CoreModeError) as resume_err:
            self.store.chat(
                conversation_id="conv-int-reset",
                message="auto resume?",
                request_id="post-rst-fail",
            )
        self.assertEqual(resume_err.exception.http_status, 403)

        # Explicit user_interactive re-unlock restores intact Intimacy history.
        self.store.switch_conversation_mode(
            "conv-int-reset",
            mode="intimacy",
            activation_source="user_interactive",
            request_id="post-rst-unlock",
        )
        hist = self.store.get_conversation_history("conv-int-reset", requesting_mode="intimacy")
        self.assertEqual(len(hist), 2)
        self.assertEqual(hist[0]["content"], "intimacy turn 1")

    def test_07_identity_trait_approval_and_non_destructive_removal(self):
        self.store.switch_conversation_mode(
            "conv-id-int",
            mode="intimacy",
            activation_source="user_interactive",
            message="Please speak calmly with gentle reassurance when I feel overwhelmed.",
            request_id="int-id-open",
        )

        # Verbatim quote rejected.
        with self.assertRaises(CoreModeError) as v_err:
            self.store.propose_identity_trait(
                source_conversation_id="conv-id-int",
                trait_summary="Please speak calmly with gentle reassurance",
                request_id="prop-verbatim",
            )
        self.assertEqual(v_err.exception.http_status, 400)

        # Abstracted non-verbatim trait stays pending until user approves.
        prop = self.store.propose_identity_trait(
            source_conversation_id="conv-id-int",
            trait_summary="Prefers calm, reassuring conversational tone",
            category="tone_preference",
            request_id="prop-abstract-1",
        )
        self.assertEqual(prop["status"], "pending_approval")
        self.assertEqual(self.store.list_approved_identity_traits(), [])

        # Standard main_db proposals row does not retain Intimacy conversation IDs.
        cols = {
            r["name"]
            for r in self.store._main_db.execute("PRAGMA table_info(character_identity_proposals)").fetchall()
        }
        self.assertNotIn("source_conversation_id", cols)

        # Non-interactive approval blocked.
        with self.assertRaises(CoreModeError) as a_err:
            self.store.decide_identity_trait(
                proposal_id=prop["proposal_id"],
                decision="approve",
                request_id="approve-sched",
                activation_source="scheduler",
            )
        self.assertEqual(a_err.exception.http_status, 403)

        # Interactive approval activates abstracted trait for character identity.
        approved = self.store.decide_identity_trait(
            proposal_id=prop["proposal_id"],
            decision="approve",
            request_id="approve-user",
            activation_source="user_interactive",
        )
        self.assertEqual(approved["status"], "approved")
        self.assertEqual(len(self.store.list_approved_identity_traits()), 1)

        # Removing the trait never deletes Intimacy vault history.
        removed = self.store.remove_identity_trait(
            trait_id=approved["trait_id"],
            request_id="rem-trait",
            activation_source="user_interactive",
        )
        self.assertTrue(removed["removed"])
        self.assertTrue(removed["intimacy_history_preserved"])
        self.assertEqual(self.store.list_approved_identity_traits(), [])
        self.assertEqual(
            len(self.store.get_conversation_history("conv-id-int", requesting_mode="intimacy")),
            2,
        )

    def test_08_staged_intimacy_migration_recovers_after_interrupted_copy(self):
        key = os.urandom(32)
        with tempfile.TemporaryDirectory() as tmp:
            main_path = Path(tmp) / "legacy_core.db"
            vault_path = Path(tmp) / "intimacy_vault.db"
            conn = sqlite3.connect(str(main_path))
            conn.executescript(
                """
                CREATE TABLE conversation_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT,
                    mode TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                INSERT INTO conversation_messages(conversation_id, mode, role, content, created_at)
                VALUES ('old-conv', 'intimacy', 'user', 'private message alpha', 101.0);
                CREATE TABLE memory_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT,
                    category TEXT NOT NULL,
                    content TEXT NOT NULL,
                    pinned INTEGER NOT NULL DEFAULT 0,
                    expires_at REAL,
                    created_at REAL NOT NULL
                );
                INSERT INTO memory_items(conversation_id, category, content, pinned, expires_at, created_at)
                VALUES ('old-conv', 'intimacy', 'private memory beta', 1, NULL, 102.0);
                """
            )
            conn.commit()
            conn.close()

            def interrupt(stage, table, count):
                if stage == "after_stage" and count == 1:
                    raise RuntimeError("simulated process interruption")

            with self.assertRaises(RuntimeError):
                migrate_legacy_intimacy_rows_staged(
                    main_path, vault_path, intimacy_key=key, _failure_hook=interrupt
                )

            source = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(source.execute("SELECT COUNT(*) FROM conversation_messages").fetchone()[0], 1)
                self.assertEqual(source.execute("SELECT COUNT(*) FROM memory_items").fetchone()[0], 1)
            finally:
                source.close()

            vault = sqlite3.connect(str(vault_path))
            try:
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_migration_receipts").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_messages").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_memory_items").fetchone()[0], 0)
                self.assertNotIn(
                    b"private message alpha",
                    vault.execute("SELECT sealed_content FROM intimacy_messages").fetchone()[0],
                )
            finally:
                vault.close()

            resumed = migrate_legacy_intimacy_rows_staged(main_path, vault_path, intimacy_key=key)
            self.assertEqual(resumed["staged"], 1)
            self.assertEqual(resumed["reused_receipts"], 1)
            self.assertEqual(resumed["verified"], 2)
            self.assertEqual(resumed["source_rows_deleted"], 2)

            source = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(source.execute("SELECT COUNT(*) FROM conversation_messages").fetchone()[0], 0)
                self.assertEqual(source.execute("SELECT COUNT(*) FROM memory_items").fetchone()[0], 0)
            finally:
                source.close()
            vault = sqlite3.connect(str(vault_path))
            try:
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_migration_receipts").fetchone()[0], 2)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_messages").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_memory_items").fetchone()[0], 1)
                self.assertEqual(
                    vault.execute("PRAGMA integrity_check").fetchone()[0],
                    "ok",
                )
                sealed_memory = vault.execute(
                    "SELECT sealed_content FROM intimacy_memory_items LIMIT 1"
                ).fetchone()[0]
                self.assertNotIn(b"private memory beta", bytes(sealed_memory))
            finally:
                vault.close()
            source = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(source.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            finally:
                source.close()

    def test_08b_staged_migration_refuses_changed_source_after_receipt(self):
        key = os.urandom(32)
        with tempfile.TemporaryDirectory() as tmp:
            main_path = Path(tmp) / "legacy_core.db"
            vault_path = Path(tmp) / "intimacy_vault.db"
            conn = sqlite3.connect(str(main_path))
            conn.execute(
                "CREATE TABLE conversation_messages(id INTEGER PRIMARY KEY, mode TEXT, role TEXT, content TEXT, created_at REAL)"
            )
            conn.execute(
                "INSERT INTO conversation_messages VALUES(1, 'intimacy', 'user', 'original', 1.0)"
            )
            conn.commit()
            conn.close()

            def interrupt(stage, table, count):
                if stage == "after_stage":
                    raise RuntimeError("stop after receipt")

            with self.assertRaises(RuntimeError):
                migrate_legacy_intimacy_rows_staged(
                    main_path, vault_path, intimacy_key=key, _failure_hook=interrupt
                )
            conn = sqlite3.connect(str(main_path))
            conn.execute("UPDATE conversation_messages SET content='mutated' WHERE id=1")
            conn.commit()
            conn.close()

            with self.assertRaises(CoreModeError) as changed:
                migrate_legacy_intimacy_rows_staged(main_path, vault_path, intimacy_key=key)
            self.assertEqual(changed.exception.code, "migration_source_changed")
            conn = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(conn.execute("SELECT content FROM conversation_messages WHERE id=1").fetchone()[0], "mutated")
            finally:
                conn.close()


    def test_08c_migration_entrypoint_runs_staged_intimacy_and_standard_rows(self):
        key = os.urandom(32)
        with tempfile.TemporaryDirectory() as tmp:
            main_path = Path(tmp) / "legacy_core.db"
            vault_path = Path(tmp) / "intimacy_vault.db"
            conn = sqlite3.connect(str(main_path))
            conn.executescript(
                """
                CREATE TABLE session_state(id INTEGER PRIMARY KEY, current_mode TEXT NOT NULL);
                INSERT INTO session_state VALUES (1, 'work');
                CREATE TABLE conversation_messages(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mode TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    request_id TEXT,
                    created_at REAL NOT NULL
                );
                INSERT INTO conversation_messages(mode, role, content, request_id, created_at)
                VALUES ('work', 'user', 'standard message', 'std-req', 10.0),
                       ('intimacy', 'user', 'private staged message', 'int-req', 11.0);
                CREATE TABLE memory_items(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    content TEXT NOT NULL,
                    source TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                INSERT INTO memory_items(category, content, source, created_at)
                VALUES ('note', 'standard memory', 'chat', 12.0),
                       ('intimacy', 'private staged memory', 'chat', 13.0);
                """
            )
            conn.commit()
            conn.close()

            result = migrate_legacy_core_tables(main_path, vault_path, intimacy_key=key)
            self.assertEqual(result["normalized_global_default"], "work")
            self.assertEqual(result["intimacy_migration"]["verified"], 2)
            self.assertEqual(result["intimacy_migration"]["source_rows_deleted"], 2)
            self.assertEqual(result["migrated_messages"], 1)
            self.assertEqual(result["migrated_memories"], 1)

            main = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(main.execute("SELECT COUNT(*) FROM conversation_messages").fetchone()[0], 1)
                self.assertEqual(main.execute("SELECT content FROM conversation_messages").fetchone()[0], "standard message")
                self.assertEqual(main.execute("SELECT COUNT(*) FROM memory_items").fetchone()[0], 1)
                self.assertEqual(main.execute("SELECT content FROM memory_items").fetchone()[0], "standard memory")
            finally:
                main.close()

            vault = sqlite3.connect(str(vault_path))
            try:
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_messages").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_memory_items").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_migration_receipts").fetchone()[0], 2)
                self.assertEqual(vault.execute("SELECT request_id FROM intimacy_messages").fetchone()[0], "int-req")
                self.assertEqual(vault.execute("SELECT source FROM intimacy_memory_items").fetchone()[0], "chat")
            finally:
                vault.close()

    def test_08d_source_changed_before_delete_is_rechecked_under_lock(self):
        key = os.urandom(32)
        with tempfile.TemporaryDirectory() as tmp:
            main_path = Path(tmp) / "legacy_core.db"
            vault_path = Path(tmp) / "intimacy_vault.db"
            conn = sqlite3.connect(str(main_path))
            conn.execute(
                "CREATE TABLE conversation_messages(id INTEGER PRIMARY KEY, mode TEXT, role TEXT, content TEXT, created_at REAL)"
            )
            conn.execute(
                "INSERT INTO conversation_messages VALUES(1, 'intimacy', 'user', 'before-stage', 1.0)"
            )
            conn.commit()
            conn.close()

            def mutate_before_delete(stage, table, count):
                if stage == "before_source_delete":
                    changed = sqlite3.connect(str(main_path))
                    changed.execute("UPDATE conversation_messages SET content='concurrent-change' WHERE id=1")
                    changed.commit()
                    changed.close()

            with self.assertRaises(CoreModeError) as changed:
                migrate_legacy_intimacy_rows_staged(
                    main_path, vault_path, intimacy_key=key, _failure_hook=mutate_before_delete
                )
            self.assertEqual(changed.exception.code, "migration_source_changed")
            conn = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(
                    conn.execute("SELECT content FROM conversation_messages WHERE id=1").fetchone()[0],
                    "concurrent-change",
                )
            finally:
                conn.close()

    def test_08e_destination_metadata_tamper_blocks_source_deletion(self):
        key = os.urandom(32)
        with tempfile.TemporaryDirectory() as tmp:
            main_path = Path(tmp) / "legacy_core.db"
            vault_path = Path(tmp) / "intimacy_vault.db"
            conn = sqlite3.connect(str(main_path))
            conn.execute(
                "CREATE TABLE memory_items(id INTEGER PRIMARY KEY, category TEXT, content TEXT, pinned INTEGER, expires_at REAL, created_at REAL)"
            )
            conn.execute(
                "INSERT INTO memory_items VALUES(1, 'intimacy', 'private memory', 1, NULL, 4.0)"
            )
            conn.commit()
            conn.close()

            def interrupt(stage, table, count):
                if stage == "after_stage":
                    raise RuntimeError("stop after encrypted receipt")

            with self.assertRaises(RuntimeError):
                migrate_legacy_intimacy_rows_staged(
                    main_path, vault_path, intimacy_key=key, _failure_hook=interrupt
                )
            vault = sqlite3.connect(str(vault_path))
            vault.execute("UPDATE intimacy_memory_items SET pinned=0 WHERE id=1")
            vault.commit()
            vault.close()

            with self.assertRaises(CoreModeError) as mismatch:
                migrate_legacy_intimacy_rows_staged(main_path, vault_path, intimacy_key=key)
            self.assertEqual(mismatch.exception.code, "migration_parity_failed")
            source = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(source.execute("SELECT COUNT(*) FROM memory_items").fetchone()[0], 1)
            finally:
                source.close()

    def test_08f_same_database_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "same.db"
            with self.assertRaises(CoreModeError) as invalid:
                migrate_legacy_intimacy_rows_staged(path, path, intimacy_key=os.urandom(32))
            self.assertEqual(invalid.exception.code, "invalid_request")
            self.assertFalse(path.exists())

    def test_08g_source_delete_transaction_rolls_back_before_commit_and_resumes(self):
        key = os.urandom(32)
        with tempfile.TemporaryDirectory() as tmp:
            main_path = Path(tmp) / "legacy_core.db"
            vault_path = Path(tmp) / "intimacy_vault.db"
            conn = sqlite3.connect(str(main_path))
            conn.execute(
                "CREATE TABLE conversation_messages(id INTEGER PRIMARY KEY, conversation_id TEXT, mode TEXT, role TEXT, content TEXT, created_at REAL)"
            )
            conn.execute(
                "INSERT INTO conversation_messages VALUES(1, 'old-c', 'intimacy', 'user', 'sealed-before-delete', 10.0)"
            )
            conn.commit()
            conn.close()

            def interrupt_before_commit(stage, _table, _count):
                if stage == "before_source_delete_commit":
                    raise RuntimeError("simulated process loss before source delete commit")

            with self.assertRaises(RuntimeError):
                migrate_legacy_intimacy_rows_staged(
                    main_path, vault_path, intimacy_key=key, _failure_hook=interrupt_before_commit
                )

            source = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(source.execute("SELECT COUNT(*) FROM conversation_messages").fetchone()[0], 1)
                self.assertEqual(source.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            finally:
                source.close()
            vault = sqlite3.connect(str(vault_path))
            try:
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_migration_receipts").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_messages").fetchone()[0], 1)
                self.assertEqual(vault.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            finally:
                vault.close()

            resumed = migrate_legacy_intimacy_rows_staged(main_path, vault_path, intimacy_key=key)
            self.assertEqual(resumed["staged"], 0)
            self.assertEqual(resumed["reused_receipts"], 1)
            self.assertEqual(resumed["verified"], 1)
            self.assertEqual(resumed["source_rows_deleted"], 1)
            vault = sqlite3.connect(str(vault_path))
            try:
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_messages").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_migration_receipts").fetchone()[0], 1)
            finally:
                vault.close()

    def test_08h_process_loss_after_source_delete_commit_is_idempotently_recoverable(self):
        key = os.urandom(32)
        with tempfile.TemporaryDirectory() as tmp:
            main_path = Path(tmp) / "legacy_core.db"
            vault_path = Path(tmp) / "intimacy_vault.db"
            conn = sqlite3.connect(str(main_path))
            conn.execute(
                "CREATE TABLE conversation_messages(id INTEGER PRIMARY KEY, conversation_id TEXT, mode TEXT, role TEXT, content TEXT, created_at REAL)"
            )
            conn.execute(
                "INSERT INTO conversation_messages VALUES(1, 'old-c', 'intimacy', 'user', 'committed-before-process-loss', 11.0)"
            )
            conn.commit()
            conn.close()

            def interrupt_after_commit(stage, _table, _count):
                if stage == "after_source_delete_commit":
                    raise RuntimeError("simulated process loss after source delete commit")

            with self.assertRaises(RuntimeError):
                migrate_legacy_intimacy_rows_staged(
                    main_path, vault_path, intimacy_key=key, _failure_hook=interrupt_after_commit
                )

            source = sqlite3.connect(str(main_path))
            try:
                self.assertEqual(source.execute("SELECT COUNT(*) FROM conversation_messages").fetchone()[0], 0)
                self.assertEqual(source.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            finally:
                source.close()
            vault = sqlite3.connect(str(vault_path))
            try:
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_migration_receipts").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_messages").fetchone()[0], 1)
                self.assertEqual(vault.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            finally:
                vault.close()

            resumed = migrate_legacy_intimacy_rows_staged(main_path, vault_path, intimacy_key=key)
            self.assertEqual(resumed["staged"], 0)
            self.assertEqual(resumed["reused_receipts"], 0)
            self.assertEqual(resumed["verified"], 0)
            self.assertEqual(resumed["source_rows_deleted"], 0)
            vault = sqlite3.connect(str(vault_path))
            try:
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_messages").fetchone()[0], 1)
                self.assertEqual(vault.execute("SELECT COUNT(*) FROM intimacy_migration_receipts").fetchone()[0], 1)
            finally:
                vault.close()

    def test_09_persistent_store_requires_externally_provisioned_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            main_path = Path(tmp) / "core.db"
            vault_path = Path(tmp) / "vault.db"
            with self.assertRaises(CoreModeError) as blocked:
                CoreModeStore(main_path, vault_path)
            self.assertEqual(blocked.exception.code, "key_unavailable")
            self.assertFalse(main_path.exists())
            self.assertFalse(vault_path.exists())


class WRK05BLoopbackHTTPTests(unittest.TestCase):
    """Tier 2 real local loopback HTTP tests (Gateway <-> Core)."""

    @staticmethod
    def _http_json(url: str, method: str = "GET", payload=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {"Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json; charset=utf-8"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def setUp(self) -> None:
        self.store = CoreModeStore(intimacy_key=os.urandom(32))
        core_handler = make_core_handler(self.store)
        self.core_server = ThreadingHTTPServer(("127.0.0.1", 0), core_handler)
        core_port = self.core_server.server_address[1]
        self.core_thread = threading.Thread(target=self.core_server.serve_forever, daemon=True)
        self.core_thread.start()

        gw = Gateway(
            core_url=f"http://127.0.0.1:{core_port}",
            bridge_url="http://127.0.0.1:1",
        )

        class TestGatewayHandler(Handler):
            gateway = gw

        self.gw_server = ThreadingHTTPServer(("127.0.0.1", 0), TestGatewayHandler)
        gw_port = self.gw_server.server_address[1]
        self.gw_url = f"http://127.0.0.1:{gw_port}"
        self.gw_thread = threading.Thread(target=self.gw_server.serve_forever, daemon=True)
        self.gw_thread.start()

    def tearDown(self) -> None:
        self.gw_server.shutdown()
        self.gw_server.server_close()
        self.core_server.shutdown()
        self.core_server.server_close()
        self.store.close()

    def test_end_to_end_gateway_core_mode_isolation_and_reset(self):
        # Health checks gateway + authoritative Core state.
        st, health = self._http_json(f"{self.gw_url}/health")
        self.assertEqual(st, 200)
        self.assertTrue(health["mode_authority"])
        self.assertEqual(health["gateway"]["service"], "Aadhini Gateway")

        # Set conv-work -> work, conv-unset inherits default ("normal").
        st, sw_res = self._http_json(
            f"{self.gw_url}/v1/conversations/conv-work/mode",
            method="PUT",
            payload={"request_id": "gw-sw-1", "mode": "work", "message": "Draft architecture"},
        )
        self.assertEqual(st, 200)
        self.assertEqual(sw_res["mode"], "work")
        self.assertEqual(sw_res["vault_scope"], "standard")

        # Concurrent requests to conv-work, conv-unset, and one-turn hint never leak across conversations.
        errors = []
        results = {}

        def worker_work():
            try:
                for i in range(4):
                    code, body = self._http_json(
                        f"{self.gw_url}/v1/chat",
                        method="POST",
                        payload={"conversation_id": "conv-work", "message": f"w-{i}", "request_id": f"w-{i}"},
                    )
                    if code != 200 or body.get("mode") != "work":
                        errors.append(("work", code, body))
            except Exception as exc:  # pragma: no cover
                errors.append(exc)

        def worker_unset():
            try:
                for i in range(4):
                    code, body = self._http_json(
                        f"{self.gw_url}/v1/chat",
                        method="POST",
                        payload={"conversation_id": "conv-unset", "message": f"u-{i}", "request_id": f"u-{i}"},
                    )
                    if code != 200 or body.get("mode") != "normal":
                        errors.append(("unset", code, body))
            except Exception as exc:  # pragma: no cover
                errors.append(exc)

        t1 = threading.Thread(target=worker_work)
        t2 = threading.Thread(target=worker_unset)
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        self.assertEqual(errors, [])

        # Global default mutation via PUT /v1/mode/default rejects intimacy (400) and applies work to unset.
        st, int_def = self._http_json(
            f"{self.gw_url}/v1/mode/default",
            method="PUT",
            payload={"request_id": "def-bad", "mode": "intimacy"},
        )
        self.assertEqual(st, 400)
        self.assertEqual(int_def["error"]["code"], "invalid_request")

        st, ok_def = self._http_json(
            f"{self.gw_url}/v1/mode/default",
            method="PUT",
            payload={"request_id": "def-task", "mode": "task"},
        )
        self.assertEqual(st, 200)
        self.assertEqual(ok_def["global_default_mode"], "task")

        st, unset_get = self._http_json(f"{self.gw_url}/v1/conversations/conv-unset/mode")
        self.assertEqual(st, 200)
        self.assertEqual(unset_get["effective_mode"], "task")

        # Legacy /chat companion translation maps to normal and is isolated from conv-work / conv-unset.
        st, leg = self._http_json(
            f"{self.gw_url}/chat",
            method="POST",
            payload={"message": "legacy hi", "mode": "companion"},
        )
        self.assertEqual(st, 200)
        self.assertEqual(leg["mode"], "normal")

        # Intimacy unlock via Gateway, then session/reset blocks auto-resume cleanly without restart.
        st, int_open = self._http_json(
            f"{self.gw_url}/v1/conversations/conv-int-gw/mode",
            method="PUT",
            payload={
                "request_id": "gw-int-1",
                "mode": "intimacy",
                "activation_source": "user_interactive",
                "message": "hello closeness",
            },
        )
        self.assertEqual(st, 200)
        self.assertEqual(int_open["vault_scope"], "intimacy")

        st, rst = self._http_json(
            f"{self.gw_url}/v1/session/reset",
            method="POST",
            payload={"request_id": "gw-rst-1", "reason": "app_restart"},
        )
        self.assertEqual(st, 200)
        self.assertEqual(rst["active_mode"], "normal")
        self.assertFalse(rst["intimacy_resumed"])

        st, post_rst_int = self._http_json(
            f"{self.gw_url}/v1/chat",
            method="POST",
            payload={"conversation_id": "conv-int-gw", "message": "resume?"},
        )
        self.assertEqual(st, 403)
        self.assertEqual(post_rst_int["error"]["code"], "permission_denied")

        # Idempotency conflict returns HTTP 409 through Gateway.
        st, conflict = self._http_json(
            f"{self.gw_url}/v1/conversations/conv-work/mode",
            method="PUT",
            payload={"request_id": "gw-sw-1", "mode": "emotional"},
        )
        self.assertEqual(st, 409)
        self.assertEqual(conflict["error"]["code"], "idempotency_conflict")
        results["verified"] = True
        self.assertTrue(results["verified"])


    def test_gateway_core_http_concurrent_same_id_executes_one_provider_side_effect(self):
        provider_calls = []
        provider_lock = threading.Lock()

        def provider(ctx):
            with provider_lock:
                provider_calls.append(ctx["message"])
            time.sleep(0.03)
            return {"reply": "single accepted result"}

        store = CoreModeStore(provider_fn=provider, intimacy_key=os.urandom(32))
        core_server = ThreadingHTTPServer(("127.0.0.1", 0), make_core_handler(store))
        core_port = core_server.server_address[1]
        core_thread = threading.Thread(target=core_server.serve_forever, daemon=True)
        core_thread.start()
        gateway = Gateway(
            core_url=f"http://127.0.0.1:{core_port}",
            bridge_url="http://127.0.0.1:1",
        )

        class TestGatewayHandler(Handler):
            pass

        TestGatewayHandler.gateway = gateway
        gw_server = ThreadingHTTPServer(("127.0.0.1", 0), TestGatewayHandler)
        gw_port = gw_server.server_address[1]
        gw_url = f"http://127.0.0.1:{gw_port}"
        gw_thread = threading.Thread(target=gw_server.serve_forever, daemon=True)
        gw_thread.start()
        barrier = threading.Barrier(8)

        def submit():
            barrier.wait(timeout=3)
            return self._http_json(
                f"{gw_url}/v1/chat",
                method="POST",
                payload={
                    "request_id": "http-concurrent-r1",
                    "conversation_id": "http-concurrent-c1",
                    "message": "same logical HTTP request",
                },
            )

        try:
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(lambda _index: submit(), range(8)))
            self.assertTrue(all(status == 200 for status, _body in results))
            self.assertTrue(all(body == results[0][1] for _status, body in results))
            self.assertEqual(provider_calls, ["same logical HTTP request"])
            self.assertEqual(len(store.get_conversation_history("http-concurrent-c1")), 2)
        finally:
            gw_server.shutdown()
            gw_server.server_close()
            core_server.shutdown()
            core_server.server_close()
            store.close()

    def test_gateway_response_loss_after_core_commit_recovers_by_same_id(self):
        provider_calls = []

        def provider(ctx):
            provider_calls.append(ctx["message"])
            return {"reply": "committed once"}

        store = CoreModeStore(provider_fn=provider, intimacy_key=os.urandom(32))
        core_server = ThreadingHTTPServer(("127.0.0.1", 0), make_core_handler(store))
        core_port = core_server.server_address[1]
        core_thread = threading.Thread(target=core_server.serve_forever, daemon=True)
        core_thread.start()
        core_url = f"http://127.0.0.1:{core_port}"
        lost = {"first": True}

        def response_lost_once(method, url, body=None, timeout=None):
            headers = {"Accept": "application/json"}
            if body is not None:
                headers["Content-Type"] = "application/json; charset=utf-8"
            req = urllib.request.Request(url, data=body, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as response:
                result = (response.status, response.read(), dict(response.headers))
            if lost["first"]:
                lost["first"] = False
                raise UpstreamFailure(504)
            return result

        gateway = Gateway(
            transport=response_lost_once,
            core_url=core_url,
            bridge_url="http://127.0.0.1:1",
        )

        class TestGatewayHandler(Handler):
            pass

        TestGatewayHandler.gateway = gateway
        gw_server = ThreadingHTTPServer(("127.0.0.1", 0), TestGatewayHandler)
        gw_port = gw_server.server_address[1]
        gw_url = f"http://127.0.0.1:{gw_port}"
        gw_thread = threading.Thread(target=gw_server.serve_forever, daemon=True)
        gw_thread.start()
        payload = {
            "request_id": "response-loss-r1",
            "conversation_id": "response-loss-c1",
            "message": "commit then lose response",
        }

        try:
            status1, body1 = self._http_json(f"{gw_url}/v1/chat", method="POST", payload=payload)
            self.assertEqual(status1, 504)
            self.assertEqual(body1["error"]["code"], "upstream_timeout")
            self.assertEqual(provider_calls, ["commit then lose response"])

            status2, body2 = self._http_json(f"{gw_url}/v1/chat", method="POST", payload=payload)
            self.assertEqual(status2, 200)
            self.assertEqual(body2["reply"], "committed once")
            self.assertEqual(provider_calls, ["commit then lose response"])
            self.assertEqual(len(store.get_conversation_history("response-loss-c1")), 2)
        finally:
            gw_server.shutdown()
            gw_server.server_close()
            core_server.shutdown()
            core_server.server_close()
            store.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
