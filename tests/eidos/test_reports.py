"""Exercise reports on known SQLite data without touching live analytics."""
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from tools.eidos.history import repository_key

PROJECT = Path(__file__).resolve().parents[2]


class ReportTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve()
        self.root = self.home / "repo"
        (self.root / "src/fable_realm").mkdir(parents=True)
        (self.root / "main.py").touch()
        shutil.copyfile(PROJECT / "eidos.py", self.root / "eidos.py")
        shutil.copytree(PROJECT / "tools", self.root / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        self.local = self.home / "local"
        self.path = self.local / "FableRealm/eidos/analytics.db"
        self.repository_id = repository_key(self.root)
        self.start = "2026-12-20"
        self.end = "2026-12-22"
        self.env = dict(os.environ, LOCALAPPDATA=str(self.local))

    def snapshot(self):
        return {
            p.relative_to(self.home): p.read_bytes() if p.is_file() else None
            for p in self.home.rglob("*")
        }

    def run_report(self, *args, code=0):
        before = self.snapshot()
        result = subprocess.run(
            [sys.executable, "-B", "eidos.py", "report", *args], cwd=self.root, env=self.env,
            capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertEqual(before, self.snapshot())
        return result.stdout

    def seed(self, version=2):
        self.path.parent.mkdir(parents=True)
        schema = self.root / "tools/eidos/analytics"
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executescript((schema / "schema.sql").read_text(encoding="utf-8"))
            if version == 2:
                db.executescript((schema / "delivery_schema.sql").read_text(encoding="utf-8"))
                db.execute("PRAGMA user_version=2")
            for session, project in (("current", self.root.name), ("foreign", "other")):
                db.execute(
                    "INSERT INTO ai_sessions VALUES (?, ?, NULL, ?, 'legacy', 0, 0, '', NULL, NULL, '{}')",
                    (session, project, self.start),
                )
            times = (
                "2026-12-19T23:59:59.999999+00:00", "2026-12-20T00:00:00+00:00",
                "2026-12-20T23:59:59.999999+00:00", "2026-12-21T00:00:00+00:00",
                "2026-12-21T01:00:00+00:00", "2026-12-22T00:00:00+00:00",
            )
            samples = [
                ("current", times[0], "alpha", "observed", 900, 0, 100, 10, 1000),
                ("current", times[1], "alpha", "observed", 30, 25, 10, 4, 40),
                ("current", times[2], "alpha", "observed", 60, 55, 20, 8, 80),
                ("current", times[3], "beta", "observed", 0, 0, None, None, 0),
                ("current", times[4], None, "coverage_gap", None, None, None, None, None),
                ("current", times[4], None, "counter_reset", None, None, None, None, None),
                ("current", times[5], "beta", "observed", 900, 0, 100, 10, 1000),
                ("foreign", times[1], "alpha", "observed", 900, 0, 100, 10, 1000),
            ]
            for offset, row in enumerate(samples):
                session, timestamp, model, quality, inputs, cached, outputs, reasoning, total = row
                db.execute(
                    """INSERT INTO token_samples (
                        session_id, source_offset, captured_at, model, quality, input_tokens,
                        cached_input_tokens, output_tokens, reasoning_output_tokens, total_tokens
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (session, offset, timestamp, model, quality, inputs, cached, outputs, reasoning, total),
                )
            if version == 2:
                deliveries = [
                    (1, "v1", "docs", 100, 60, times[1], self.repository_id),
                    (2, "v1", "docs", 400, 460, times[2], self.repository_id),
                    (3, "v1", "code", 500, 300, times[3], self.repository_id),
                    (4, "v2", "code", 80, 80, times[3], self.repository_id),
                    (5, "v1", "docs", 999, 1, times[5], self.repository_id),
                    (6, "v1", "docs", 999, 1, times[1], "foreign"),
                ]
                for index, method, category, baseline, packed, timestamp, key in deliveries:
                    db.execute(
                        """INSERT INTO delivery_metrics (
                            run_id, method, update_id, repository_id, package_sha256, applied_at, recorded_at,
                            category, engine_version, baseline_template_sha256, baseline_bytes, package_bytes
                        ) VALUES (?, ?, 'test', ?, 'hash', ?, ?, ?, '1.0.0', 'hash', ?, ?)""",
                        (self.run_id(index), method, key, timestamp, timestamp, category, baseline, packed),
                    )
        if version == 2:
            for index in (1, 2, 3):
                self.journal(index)
            self.journal(7, reverts=1)

    def run_id(self, index):
        return f"eidos-{self.repository_id}-{index:032x}"

    def journal(self, index, reverts=None, state="APPLIED"):
        run_id = self.run_id(index)
        directory = self.local / "FableRealm/update-backups" / run_id
        directory.mkdir(parents=True)
        manifest = {
            "format": 1, "run_id": run_id, "repository_root": str(self.root),
            "repository_id": self.repository_id, "state": state,
        }
        if reverts is not None:
            manifest.update(kind="rollback", reverts_run_id=self.run_id(reverts))
        (directory / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    def selection(self, group):
        return self.run_report("--from", self.start, "--to", self.end, "--group-by", group)

    def test_totals_and_dimensions(self):
        self.seed()
        totals = self.selection("total")
        self.assertIn("TOTAL | 5 | 3 | 90 | 80 | 30 | 12 | 120 | 1 | 1", totals)
        self.assertIn("TOTAL | v1 | 3 | 1,000 | 820 | 180 | 18.00% | 1 | 0", totals)
        self.assertIn("TOTAL | v2 | 1 | 80 | 80 | 0 | 0.00% | 0 | 1", totals)
        category = self.selection("category")
        self.assertIn("docs | v1 | 2 | 500 | 520 | -20 | -4.00% | 1 | 0", category)
        self.assertIn("code | v1 | 1 | 500 | 300 | 200 | 40.00% | 0 | 0", category)
        self.assertIn("Token samples have no category", category)
        models = self.selection("model")
        self.assertIn("alpha | 2 | 2 | 90 | 80 | 30 | 12 | 120 | 0 | 0", models)
        self.assertIn("beta | 1 | 1 | 0 | 0 | N/A | N/A | 0 | 0 | 0", models)
        self.assertIn("(unknown) | 2 | 0 | N/A | N/A | N/A | N/A | N/A | 1 | 1", models)
        self.assertIn("Delivery records have no model", models)

    def test_utc_days_and_calendar_buckets(self):
        self.seed()
        days = self.selection("day")
        self.assertIn("2026-12-20 | 2 | 2 | 90", days)
        self.assertIn("2026-12-21 | 3 | 1 | 0", days)
        self.assertNotIn("2026-12-19 |", days)
        self.assertNotIn("2026-12-22 |", days)
        weeks = self.selection("week")
        self.assertIn("2026-12-14 | 2 | 2 | 90", weeks)
        self.assertIn("2026-12-21 | 3 | 1 | 0", weeks)
        self.assertIn("2026-12 | 5 | 3 | 90", self.selection("month"))
        empty = self.run_report("--from", "2027-01-01")
        self.assertIn("No token samples", empty)
        self.assertIn("No delivery measurements", empty)

    def test_rollbacks_keep_historical_bytes_and_distinguish_state(self):
        self.seed()
        self.journal(8, reverts=7)
        self.journal(9, reverts=3, state="RECOVERY_REQUIRED")
        report = self.selection("total")
        self.assertIn("TOTAL | v1 | 3 | 1,000 | 820 | 180 | 18.00% | 0 | 1", report)

    def test_missing_database_and_invalid_range(self):
        self.assertIn("No analytics database", self.run_report())
        self.run_report("--from", "2026-02-30", code=2)
        self.run_report("--from", self.start, "--to", self.start, code=2)
        self.assertFalse(self.local.exists())

    def test_legacy_schema_read_without_migration(self):
        self.seed(version=1)
        report = self.selection("model")
        self.assertIn("alpha | 2 | 2 | 90", report)
        self.assertIn("No delivery measurements", report)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)
