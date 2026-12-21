"""Verify the developer analytics reader and presentation using isolated SQLite data."""

from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import tempfile
from unittest import TestCase
from unittest.mock import patch

from tools.eidos.analytics.database import analytics_connection, analytics_reader, execute_schema
from tools.eidos.history import repository_key
from src.fable_realm.infrastructure import eidos_analytics_reader as reader
from src.fable_realm.ui import coauthor_eidos_analytics as panel


DAY = "2026-12-20"
NEXT_DAY = "2026-12-21"
FIRST = DAY + "T06:00:00.000000+00:00"
SECOND = DAY + "T07:00:00.000000+00:00"
THIRD = NEXT_DAY + "T08:00:00.000000+00:00"


class AnalyticsPanelTest(TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name).resolve()
        self.root = self.workspace / "repo"
        self.root.mkdir()
        self.local = self.workspace / "local"
        self.path = self.local / "FableRealm/eidos/analytics.db"
        environment = patch.dict("os.environ", {"LOCALAPPDATA": str(self.local)})
        environment.start()
        self.addCleanup(environment.stop)

    def test_missing_database_and_empty_tables(self):
        self.assertIsNone(reader.read_analytics(self.root, None, None))
        self.assertFalse(self.local.exists())
        with analytics_connection(self.root):
            pass
        before = self.snapshot()
        snapshot = reader.read_analytics(self.root, None, None)
        self.assertEqual((snapshot.deliveries, snapshot.tokens, snapshot.limits), ([], [], []))
        with analytics_reader(self.path) as (connection, version):
            self.assertEqual(version, 2)
            with self.assertRaisesRegex(sqlite3.OperationalError, "readonly"):
                connection.execute("DELETE FROM usage_snapshots")
        self.assertEqual(self.snapshot(), before)

    def test_legacy_and_foreign_databases(self):
        self.path.parent.mkdir(parents=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            execute_schema(db, "schema.sql")
            self.seed_sessions(db)
        before = self.snapshot()
        snapshot = reader.read_analytics(self.root, None, None)
        self.assertIsNone(snapshot.deliveries)
        self.assertEqual(snapshot.schema_version, 1)
        self.assertTrue(snapshot.tokens)
        self.assertTrue(snapshot.limits)
        self.assertEqual(self.snapshot(), before)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("PRAGMA application_id=42")
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "Unsupported analytics database"):
            reader.read_analytics(self.root, None, None)
        self.assertEqual(self.snapshot(), before)

    def test_scoped_delivery_token_totals_and_latest_limits(self):
        with analytics_connection(self.root) as (_, db):
            self.seed_sessions(db)
            self.seed_deliveries(db)
        before = self.snapshot()
        snapshot = reader.read_analytics(self.root, DAY, NEXT_DAY)
        self.assertEqual(snapshot.deliveries, [
            ("docs", "legacy-template-v1", 2, 500, 300, 0, 2),
        ])
        self.assertEqual(snapshot.tokens, [
            (None, 2, 0, None, None, None, None, None, 1, 1, SECOND),
            ("alpha", 2, 2, 70, 5, 6, 2, 76, 0, 0, SECOND),
            ("beta", 1, 1, 0, 0, 0, None, 0, 0, 0, FIRST),
        ])
        self.assertEqual(snapshot.limits, [
            ("codex", "primary", "plus", 300, None, THIRD, None),
            ("codex", "secondary", "plus", 10080, 65.0, FIRST, THIRD),
            ("other", "primary", "plus", 60, 10.0, SECOND, None),
        ])
        self.assertEqual(self.snapshot(), before)

    def test_presentation_preserves_unknowns_and_historical_reset(self):
        now = datetime.fromisoformat(SECOND)
        self.assertEqual(panel.reset_status(FIRST, now), "Reset time passed")
        self.assertEqual(panel.reset_status(THIRD, now), "Reset time ahead")
        self.assertEqual(panel.reset_status(None, now), "Reset time unavailable")
        self.assertEqual(panel.reset_status("invalid", now), "Reset time unavailable")
        self.assertEqual(panel.reset_status("2026-12-20T08:00:00", now), "Reset time unavailable")
        with patch.object(panel.st, "subheader"), patch.object(panel.st, "caption"), patch.object(
            panel.st, "info"
        ) as info, patch.object(panel.st, "dataframe") as dataframe:
            panel.render_tokens([(None, 1, 0, None, None, None, None, None, 1, 0, FIRST)])
            info.assert_called_once_with("Samples exist, but none have a measured total.")
            self.assertEqual(dataframe.call_args.args[0][0]["Total"], "N/A")
            panel.render_limits([("codex", "primary", "plus", 300, None, THIRD, None)])
            self.assertEqual(dataframe.call_args.args[0][0]["Used when observed (%)"], "N/A")

    def snapshot(self):
        return {
            p.relative_to(self.workspace): (p.read_bytes(), p.stat().st_mtime_ns) if p.is_file() else None
            for p in self.workspace.rglob("*")
        }

    def seed_sessions(self, db):
        for session, project in (("current", self.root.name), ("foreign", "other-workspace")):
            db.execute(
                "INSERT INTO ai_sessions VALUES (?, ?, NULL, ?, 'legacy', 0, 0, '', NULL, NULL, '{}')",
                (session, project, FIRST),
            )
        samples = (
            ("current", 1, FIRST, "alpha", "observed", 30, 2, 6, 2, 36),
            ("current", 2, SECOND, "alpha", "observed", 40, 3, None, None, 40),
            ("current", 3, FIRST, "beta", "observed", 0, 0, 0, None, 0),
            ("current", 4, FIRST, None, "coverage_gap", None, None, None, None, None),
            ("current", 5, SECOND, None, "counter_reset", None, None, None, None, None),
            ("current", 6, THIRD, "alpha", "observed", 900, 0, 0, 0, 900),
            ("foreign", 1, FIRST, "alpha", "observed", 999, 0, 0, 0, 999),
        )
        db.executemany(
            """INSERT INTO token_samples (
                session_id, source_offset, captured_at, model, quality,
                input_tokens, cached_input_tokens, output_tokens, reasoning_output_tokens, total_tokens
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            samples,
        )
        db.executemany(
            "INSERT INTO usage_snapshots VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                ("current", 1, "primary", FIRST, "plus", "codex", 300, 32, SECOND),
                ("current", 1, "secondary", FIRST, "plus", "codex", 10080, 65, THIRD),
                ("current", 2, "primary", THIRD, "plus", "codex", 300, None, None),
                ("current", 3, "primary", SECOND, "plus", "other", 60, 10, None),
                ("foreign", 1, "primary", THIRD, "plus", "codex", 300, 97, THIRD),
            ),
        )

    def seed_deliveries(self, db):
        key = repository_key(self.root)
        db.executemany(
            """INSERT INTO delivery_metrics (
                run_id, method, update_id, repository_id, package_sha256, applied_at, recorded_at,
                category, engine_version, baseline_template_sha256, baseline_bytes, package_bytes
            ) VALUES (?, 'legacy-template-v1', 'fixture-update', ?, 'hash', ?, ?,
                      'docs', '1.0.0', 'hash', ?, ?)""",
            (
                ("one", key, FIRST, FIRST, 100, 120),
                ("two", key, SECOND, SECOND, 400, 180),
                ("later", key, THIRD, THIRD, 999, 100),
                ("foreign", "other-key", FIRST, FIRST, 999, 100),
            ),
        )
