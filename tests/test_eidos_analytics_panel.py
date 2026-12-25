"""Verify the developer analytics reader and presentation using isolated SQLite data."""

from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import sqlite3
import tempfile
from unittest import TestCase
from unittest.mock import patch

from tools.eidos.analytics.database import analytics_connection, analytics_reader, execute_schema
from tools.eidos.history import repository_key
from tools.eidos.analytics.task_store import record_event, record_invocation, record_task, record_token_measurement
from src.fable_realm.infrastructure import eidos_history_dashboard as dashboard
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
            self.assertEqual(version, 5)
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
        self.assertEqual(snapshot.tokens, [])
        self.assertEqual(snapshot.limits, [])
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

    def test_dashboard_scopes_estimates_reported_usage_and_inventory(self):
        day = date.fromisoformat(DAY)
        with analytics_connection(self.root) as (_, db):
            self.seed_sessions(db)
            self.seed_deliveries(db)
            db.execute("UPDATE delivery_metrics SET baseline_tokens=100,package_tokens=40,tokenizer='test' WHERE run_id='one'")
            db.execute("UPDATE delivery_metrics SET baseline_tokens=400,package_tokens=100,tokenizer='test' WHERE run_id='later'")
            db.execute("UPDATE delivery_metrics SET baseline_tokens=800,package_tokens=1,tokenizer='test' WHERE run_id='foreign'")
            scope = dict(workspace_id=repository_key(self.root), task_id="test-task")
            at = datetime.fromisoformat(FIRST)
            record_task(db, **scope, started_at=at)
            record_invocation(db, **scope, source="chat", source_id="reply", started_at=at)
            for identity, provenance, total in (("estimate", "estimated", 700), ("observed", "reported", 12)):
                record_token_measurement(db, workspace_id=scope["workspace_id"], source="adapter", source_id=identity,
                                         invocation_source="chat", invocation_id="reply", captured_at=at,
                                         provenance=provenance, method="test", total_tokens=total)
        before = self.snapshot()
        result = dashboard.read_dashboard(self.root, day, day, zone=timezone.utc)
        counts = {name: (total, selected) for name, total, selected in result.records}
        self.assertEqual(counts["Delivery measurements"], (3, 2))
        self.assertEqual(counts["Codex token samples"], (6, 5))
        self.assertEqual(counts["Invocation token observations"], (2, 2))
        self.assertEqual(result.estimates, [("legacy-template-v1", "test", 1, 100, 40)])
        self.assertEqual(len(result.comparisons), 2)
        self.assertEqual(sum(row[4] is None for row in result.comparisons), 1)
        self.assertEqual([row[4:] for row in result.comparisons if row[4] is not None], [(100, 40)])
        self.assertEqual(result.reported, (1, 1, None, None, 12))
        self.assertEqual(sum(row[7] or 0 for row in result.tokens), 76)
        self.assertEqual(self.snapshot(), before)

    def test_model_usage_preserves_missing_zero_and_latest_report(self):
        day = date.fromisoformat(DAY)
        at = datetime.fromisoformat(FIRST)
        later = datetime.fromisoformat(SECOND)
        with analytics_connection(self.root) as (_, db):
            workspace = repository_key(self.root)
            record_task(db, workspace_id=workspace, task_id="task", started_at=at)
            for identity, source, model in (
                ("one", "chrome-chatgpt", "instant"), ("two", "chrome-chatgpt", "instant"),
                ("three", "chrome-chatgpt", None), ("one", "chrome-claude", "claude-sonnet"),
            ):
                record_invocation(db, workspace_id=workspace, task_id="task", source=source,
                                  source_id=identity, started_at=at, model=model)
            for identity, source, invocation, captured, provenance, total in (
                ("a", "chrome-chatgpt", "one", at, "reported", 12),
                ("b", "chrome-chatgpt", "one", later, "reported", 0),
                ("c", "chrome-chatgpt", "two", later, "estimated", 100),
                ("d", "chrome-claude", "one", at, "reported", 7),
            ):
                record_token_measurement(db, workspace_id=workspace, source="adapter", source_id=identity,
                                         invocation_source=source, invocation_id=invocation,
                                         captured_at=captured, provenance=provenance, method="test",
                                         total_tokens=total)
            record_task(db, workspace_id=workspace, task_id="other", started_at=at)
            for identity, task_id, kind in (
                ("v1", "task", "preview_rejected"), ("v2", "task", "preview_passed"),
                ("v3", "other", "context_prepared"),
            ):
                record_event(db, workspace_id=workspace, task_id=task_id, source="chrome-chatgpt",
                             source_id=identity, kind=kind, occurred_at=at)
        before = self.snapshot()
        result = dashboard.read_dashboard(self.root, day, day, zone=timezone.utc)
        self.assertEqual(result.providers["ChatGPT"]["validation"], (1, 0))
        self.assertEqual(result.providers["ChatGPT"]["tasks"], 2)
        self.assertEqual(result.providers["ChatGPT"]["usage"],
                         [(None, 1, 0, None, None, None), ("instant", 2, 1, None, None, 0)])
        self.assertEqual(result.providers["Claude"]["usage"],
                         [("claude-sonnet", 1, 1, None, None, 7)])
        self.assertEqual(result.reported, (4, 2, None, None, 7))
        self.assertEqual(self.snapshot(), before)

    def test_local_day_includes_subsecond_before_end_but_excludes_midnight(self):
        day = date.fromisoformat(DAY)
        zone = timezone(timedelta(hours=1))
        self.assertEqual(dashboard.local_day_bounds(day, day, zone),
                         ("2026-12-19T23:00:00", "2026-12-20T23:00:00"))
        with analytics_connection(self.root) as (_, db):
            self.seed_sessions(db)
            db.executemany(
                """INSERT INTO token_samples(session_id,source_offset,captured_at,model,quality,total_tokens)
                   VALUES ('current',?,?, 'boundary','observed',?)""",
                [(7, "2026-12-19T23:00:00+00:00", 1), (8, "2026-12-20T22:59:59.999999+00:00", 2),
                 (9, "2026-12-20T23:00:00+00:00", 100)],
            )
        snapshot = dashboard.read_dashboard(self.root, day, day, zone=zone)
        row = next(item for item in snapshot.tokens if item[0] == "boundary")
        self.assertEqual((row[1], row[7]), (2, 3))

    def test_filter_interactions_in_streamlit(self):
        from streamlit.testing.v1 import AppTest

        with analytics_connection(self.root) as (_, db):
            self.seed_sessions(db)
            self.seed_deliveries(db)
        app = AppTest.from_string(
            "from src.fable_realm.ui.coauthor_eidos_analytics import render_eidos_analytics\n"
            "render_eidos_analytics()"
        )
        with patch.object(panel.workspace, "workspace_root", return_value=self.root):
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(app.radio[0].options, ["Today", "3 days", "7 days", "30 days", "Custom"])
            for period in ("Today", "3 days", "7 days", "30 days"):
                app.radio[0].set_value(period).run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.date_input), 0)
            app.radio[0].set_value("Custom").run()
            app.date_input[0].set_value(date.fromisoformat(DAY))
            app.date_input[1].set_value(date.fromisoformat(DAY))
            app.run()
            self.assertFalse(app.exception)
            self.assertTrue(any("Both dates included" in item.value for item in app.caption))
            app.date_input[0].set_value(date.fromisoformat(NEXT_DAY)).run()
            self.assertEqual(app.warning[0].value, "Choose a valid date range.")
            self.assertFalse(app.metric)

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
            if db.execute("PRAGMA user_version").fetchone()[0] >= 5:
                db.execute("INSERT INTO analytics_codex_workspaces VALUES (?, ?)",
                           (session, repository_key(self.root) if session == "current" else "other-key"))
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
