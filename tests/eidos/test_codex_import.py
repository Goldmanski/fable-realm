"""Check incremental import and privacy with synthetic Codex events."""
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[2]
SESSION = "12345678-0000-4000-8000-0123456789ab"
TURN = "12345678-0000-4000-8000-0123456789ac"
TIME = "2026-12-21T00:01:00Z"


def event(kind, payload):
    return json.dumps({"timestamp": TIME, "type": kind, "payload": payload}).encode() + b"\n"


def message(kind, **fields):
    return event("event_msg", {"type": kind, **fields})


def usage(total, last):
    return message("token_count", info={
        "total_token_usage": {"input_tokens": total, "cached_input_tokens": 0, "total_tokens": total},
        "last_token_usage": {"input_tokens": last, "cached_input_tokens": 0, "total_tokens": last},
        "model_context_window": 8000, "last_usage_includes_reasoning": True,
    }, rate_limits={
        "plan_type": "plus", "limit_id": "codex",
        "primary": {"used_percent": 9.0, "window_minutes": 300, "resets_at": 1797832303},
        "secondary": {"used_percent": 45, "window_minutes": 10080, "resets_at": 1798328482},
    })


class ImportTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name).resolve()
        self.root = home / "repo"
        (self.root / "src/fable_realm").mkdir(parents=True)
        (self.root / "main.py").touch()
        shutil.copyfile(PROJECT / "eidos.py", self.root / "eidos.py")
        shutil.copytree(PROJECT / "tools", self.root / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        self.env = dict(os.environ, LOCALAPPDATA=str(home / "local"))
        self.db = home / "local/FableRealm/eidos/analytics.db"
        self.source = home / "session.jsonl"
        self.header = event("session_meta", {"id": SESSION, "cwd": str(self.root), "cli_version": "0.179.0"})
        self.initial = self.header + message("task_started", turn_id=TURN) + event(
            "turn_context", {"turn_id": TURN, "model": "demo", "effort": "medium", "prompt": "private sample"},
        ) + usage(10, 10)
        self.source.write_bytes(self.initial)

    def cli(self, args, code=0):
        result = subprocess.run([sys.executable, "eidos.py", *args], cwd=self.root, env=self.env,
                                text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("private sample", result.stdout + result.stderr)
        return result.stdout

    def load(self, code=0):
        return self.cli(["import-codex", str(self.source)], code)

    def rows(self, query):
        connection = sqlite3.connect(self.db)
        try:
            return connection.execute(query).fetchall()
        finally:
            connection.close()

    def test_partial_resume_duplicate_and_move(self):
        finish = message("task_complete", turn_id=TURN, duration_ms=420, last_agent_message="private sample")
        tail = usage(15, 5) + finish
        self.source.write_bytes(self.initial + tail[:-4])
        self.assertIn("Deferred partial line: yes", self.load())
        self.assertEqual(self.rows("SELECT status FROM ai_turns"), [("active",)])
        self.assertIn("New complete lines: 0", self.load())
        self.source.write_bytes(self.initial + tail)
        self.assertIn("1 completed turns", self.load())
        renamed = self.source.with_name("archived.jsonl")
        self.source.rename(renamed)
        self.source = renamed
        self.assertIn("New complete lines: 0", self.load())
        self.assertEqual(self.rows("SELECT COUNT(*), SUM(total_tokens) FROM token_samples"), [(2, 15)])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM usage_snapshots"), [(4,)])
        self.assertEqual(self.rows("SELECT model, effort, duration_ms FROM ai_turns"), [("demo", "medium", 420)])
        self.assertNotIn(b"private sample", self.db.read_bytes())
        self.assertNotIn(str(self.root).encode(), self.db.read_bytes())

    def test_invalid_tail_rolls_back_and_truncation_is_refused(self):
        self.load()
        self.source.write_bytes(self.initial + usage(15, 5) + b"invalid\n")
        self.assertIn("Invalid complete JSONL", self.load(2))
        self.assertEqual(self.rows("SELECT SUM(total_tokens) FROM token_samples"), [(10,)])
        self.source.write_bytes(self.header)
        self.assertIn("checkpoint", self.load(2))
        self.source.write_bytes(self.initial + usage(15, 5))
        self.load()
        self.assertEqual(self.rows("SELECT SUM(total_tokens) FROM token_samples"), [(15,)])

    def test_repeated_counters_reset_and_gap(self):
        self.source.write_bytes(self.initial + usage(10, 10) + usage(1, 1) + usage(6, 3) + usage(8, 2))
        self.load()
        self.assertEqual(
            self.rows("SELECT quality, total_tokens, turn_id FROM token_samples ORDER BY source_offset"),
            [("observed", 10, TURN), ("counter_reset", None, None),
             ("coverage_gap", 5, None), ("observed", 2, TURN)],
        )

    def test_refuse_other_workspace_and_do_not_create_db_with_check(self):
        package = PROJECT / "docs/eidos/examples/journey_hover.eidos.json"
        self.cli(["version"])
        self.assertIn("RESULT: ERROR", self.cli(["check", str(package)], 2))
        self.source.write_bytes(event("session_meta", {"id": SESSION, "cwd": str(self.root.parent)}))
        self.assertIn("different workspace", self.load(2))
        self.assertFalse(self.db.exists())

    def test_refuse_relabel_and_foreign_db(self):
        self.db.parent.mkdir(parents=True)
        with sqlite3.connect(self.db) as connection:
            connection.execute("CREATE TABLE unrelated (id INTEGER)")
        connection.close()
        self.assertIn("Unsupported analytics database", self.load(2))
        self.assertEqual(self.rows("SELECT name FROM sqlite_schema"), [("unrelated",)])
        self.db.unlink()
        self.load()
        self.assertIn("different project or workflow", self.cli(
            ["import-codex", str(self.source), "--workflow", "eidos"], 2,
        ))
