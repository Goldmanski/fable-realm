import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.eidos.analytics.history_review import discover_sessions, known_sessions
from tools.eidos.analytics.session_reader import import_session
from tools.eidos.analytics.reports import token_rows
from tools.eidos.analytics.database import analytics_reader, unverified_codex_sessions
from tools.eidos.history import repository_key

SESSION = "12345678-0000-4000-8000-0123456789ab"
OTHER = "12345678-0000-4000-8000-0123456789ac"
TIME = "2026-12-21T00:01:00Z"


def event(kind, **payload):
    return json.dumps({"timestamp": TIME, "type": kind, "payload": payload}).encode() + b"\n"


class HistoryReviewTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name).resolve()
        self.root = home / "repo"
        self.root.mkdir()
        self.codex = home / "codex"
        local = home / "local"
        self.database = local / "FableRealm/eidos/analytics.db"
        environment = patch.dict("os.environ", {"LOCALAPPDATA": str(local)})
        environment.start()
        self.addCleanup(environment.stop)
        self.header = event("session_meta", id=SESSION, cwd=str(self.root))
        self.usage = event(
            "event_msg", type="token_count",
            info={"total_token_usage": {"total_tokens": 10}, "last_token_usage": {"total_tokens": 10}},
        )
        self.short = self.save("archived_sessions/short.jsonl", self.header)
        self.long = self.save("sessions/nested/long.jsonl", self.header +
                              event("turn_context", turn_id="opaque-turn-id", model="codex") + self.usage)
        self.save("sessions/foreign.jsonl", event("session_meta", id=OTHER, cwd=str(home)))

    def save(self, relative, raw):
        path = self.codex / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return path

    def test_inventory_is_read_only_and_ignores_other_workspace(self):
        found, conflicts, unreadable = discover_sessions(self.root, self.codex)
        self.assertEqual((found, conflicts, unreadable), ({SESSION: self.long}, 0, 0))
        self.assertEqual(known_sessions(self.database), set())
        self.assertFalse(self.database.exists())

    def test_import_idempotence_and_explicit_classification(self):
        self.assertEqual(import_session(self.root, self.long, None)[1:4], (2, False, (1, 10, 1)))
        self.assertEqual(import_session(self.root, self.long, None)[1], 0)
        self.assertEqual(known_sessions(self.database), {SESSION})
        with sqlite3.connect(self.database) as db:
            self.assertEqual(db.execute("SELECT session_id FROM analytics_unclassified_sessions").fetchall(), [(SESSION,)])
        db.close()
        self.assertEqual(import_session(self.root, self.long, "eidos")[1], 0)
        self.assertEqual(import_session(self.root, self.long, None)[1], 0)
        with sqlite3.connect(self.database) as db:
            self.assertEqual(db.execute("SELECT workflow FROM ai_sessions").fetchall(), [("eidos",)])
            self.assertEqual(db.execute("SELECT * FROM analytics_unclassified_sessions").fetchall(), [])
        db.close()

    def test_same_name_workspaces_and_legacy_reimport(self):
        other = self.root.parent / "other" / self.root.name
        other.mkdir(parents=True)
        other_log = self.save("sessions/other-workspace.jsonl",
                              event("session_meta", id=OTHER, cwd=str(other)) + self.usage)
        import_session(self.root, self.long, None)
        import_session(other, other_log, None)
        with analytics_reader(self.database) as (db, version):
            self.assertEqual(version, 5)
            for root in (self.root, other):
                rows = token_rows(db, repository_key(root), "total", None, None)
                self.assertEqual(rows[0][1], 1)
                self.assertEqual(rows[0][7], 10)
            self.assertEqual(unverified_codex_sessions(db, self.root.name), 0)
        conflict = self.save("sessions/conflict.jsonl",
                             event("session_meta", id=SESSION, cwd=str(other)) + self.usage)
        with self.assertRaisesRegex(ValueError, "different verified workspace"):
            import_session(other, conflict, None)
        # Reproduce an existing schema-4 database without deleting any usage rows.
        with sqlite3.connect(self.database) as db:
            db.execute("DROP TABLE analytics_codex_workspaces")
            db.execute("PRAGMA user_version=4")
        db.close()
        before = self.database.read_bytes()
        with analytics_reader(self.database) as (db, version):
            self.assertEqual(version, 4)
            self.assertEqual(unverified_codex_sessions(db, self.root.name), 2)
            self.assertEqual(token_rows(db, repository_key(self.root), "model", None, None), [])
        self.assertEqual(self.database.read_bytes(), before)
        self.assertEqual(import_session(self.root, self.long, None)[1], 0)
        with analytics_reader(self.database) as (db, version):
            self.assertEqual(version, 5)
            self.assertEqual(unverified_codex_sessions(db, self.root.name), 1)
            self.assertEqual(token_rows(db, repository_key(other), "model", None, None), [])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM token_samples").fetchone()[0], 2)
            self.assertEqual(token_rows(db, repository_key(self.root), "total", None, None)[0][7], 10)

    def test_divergent_duplicate_is_refused(self):
        self.short.write_bytes(self.header + event("different_event", harmless=True))
        found, conflicts, unreadable = discover_sessions(self.root, self.codex)
        self.assertEqual((found, conflicts, unreadable), ({}, 1, 0))
        self.assertFalse(self.database.exists())


if __name__ == "__main__":
    unittest.main()
