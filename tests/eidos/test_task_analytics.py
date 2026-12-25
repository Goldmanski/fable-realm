import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from tools.eidos.analytics.database import analytics_connection, analytics_reader, execute_schema
from tools.eidos.analytics.task_store import (
    AnalyticsConflict, record_event, record_invocation, record_task, record_token_measurement,
)

STAMP = datetime(2026, 12, 22, 12, tzinfo=timezone.utc)
TASK = {"workspace_id": "workspace-1", "task_id": "task-1"}
INVOCATION = {"source": "chrome", "source_id": "request-1", "started_at": STAMP, "model": "instant"}


class AnalyticsTaskTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name)
        self.root = home / "repo"
        self.path = home / "local/FableRealm/eidos/analytics.db"
        environment = patch.dict("os.environ", {"LOCALAPPDATA": str(home / "local")})
        environment.start()
        self.addCleanup(environment.stop)

    def test_multiple_models_and_replay(self):
        with analytics_connection(self.root) as (_, db):
            self.assertTrue(record_task(db, **TASK, started_at=STAMP))
            self.assertTrue(record_invocation(db, **TASK, **INVOCATION))
            self.assertTrue(record_invocation(db, **TASK, source="codex", source_id="request-1",
                                              started_at=STAMP, model="gpt-6.3-astra"))
            event = dict(TASK, source="eidos", source_id="event-1", kind="preview_ready", occurred_at=STAMP)
            self.assertTrue(record_event(db, **event))
            self.assertFalse(record_event(db, **event))
            usage = {
                "workspace_id": TASK["workspace_id"], "source": "chrome", "source_id": "measurement-1",
                "invocation_source": "chrome", "invocation_id": "request-1", "captured_at": STAMP,
                "provenance": "estimated", "method": "test-tokenizer", "input_tokens": 0,
            }
            self.assertTrue(record_token_measurement(db, **usage))
            self.assertFalse(record_token_measurement(db, **usage))
            self.assertEqual(tuple(db.execute("SELECT input_tokens, output_tokens FROM analytics_token_measurements").fetchone()),
                             (0, None))
        with analytics_connection(self.root) as (_, db):
            self.assertFalse(record_task(db, **TASK, started_at=STAMP.astimezone(timezone(timedelta(hours=1)))))
            self.assertFalse(record_invocation(db, **TASK, **INVOCATION))
            with self.assertRaises(AnalyticsConflict):
                record_invocation(db, **TASK, **dict(INVOCATION, model="thinking"))
            with self.assertRaises(AnalyticsConflict):
                record_token_measurement(db, **dict(usage, input_tokens=1))
            self.assertEqual(db.execute("SELECT count(DISTINCT model) FROM analytics_invocations").fetchone()[0], 2)

    def test_rejects_cross_task_event_and_rolls_back_batch(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with analytics_connection(self.root) as (_, db):
                record_task(db, **TASK, started_at=STAMP)
                record_task(db, **dict(TASK, task_id="other"), started_at=STAMP)
                record_invocation(db, **TASK, **INVOCATION)
                record_event(db, **dict(TASK, task_id="other"), source="chrome", source_id="event-1",
                             invocation_source="chrome", invocation_id="request-1",
                             kind="reply_received", occurred_at=STAMP)
        with analytics_connection(self.root) as (_, db):
            self.assertEqual(db.execute("SELECT count(*) FROM analytics_tasks").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT count(*) FROM analytics_invocations").fetchone()[0], 0)

    def test_version_two_remains_readable_and_migration_is_repeatable(self):
        self.path.parent.mkdir(parents=True)
        with sqlite3.connect(self.path) as db:
            execute_schema(db, "schema.sql")
            execute_schema(db, "delivery_schema.sql")
            db.execute("PRAGMA user_version=2")
            db.execute("INSERT INTO ai_sessions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                       ("old-session", "project", None, STAMP.isoformat(), "legacy", 3, 0, "anchor", None, None, "{}"))
        db.close()
        with analytics_reader(self.path) as (db, version):
            self.assertEqual(version, 2)
            self.assertEqual(db.execute("SELECT count(*) FROM ai_sessions").fetchone()[0], 1)
        for _ in range(2):
            with analytics_connection(self.root) as (_, db):
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 5)
                self.assertEqual(db.execute("SELECT session_id FROM ai_sessions").fetchone()[0], "old-session")
                self.assertEqual(db.execute("SELECT count(*) FROM analytics_codex_workspaces").fetchone()[0], 0)
                self.assertEqual(db.execute("SELECT count(*) FROM delivery_metrics").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
