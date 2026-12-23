"""Verify Safe Apply, including recovery paths, on disposable workspaces."""
from contextlib import redirect_stdout
import ast
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.eidos import history, transaction
from tools.eidos.analytics.baseline import render

PROJECT = Path(__file__).resolve().parents[2]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class ApplyTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve()
        self.root = self.home / "repo"
        self.source = self.root / "src/fable_realm"
        self.source.mkdir(parents=True)
        (self.root / "main.py").touch()
        shutil.copyfile(PROJECT / "eidos.py", self.root / "eidos.py")
        shutil.copytree(PROJECT / "tools", self.root / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        self.local = self.home / "local"
        self.storage = self.local / "FableRealm"
        self.env = dict(os.environ, LOCALAPPDATA=str(self.local))
        self.old = b"\xef\xbb\xbfnumber = 1\r\n"
        self.new = b"\xef\xbb\xbfnumber = 2\r\n"
        (self.source / "demo.py").write_bytes(self.old)
        self.package = {
            "id": "test-update", "name": "Test update", "description": "Check transaction", "category": "testing",
            "format": 1, "min_engine": "1.0.0",
            "files": [
                {"path": "src/fable_realm/demo.py", "before": digest(self.old), "after": digest(self.new),
                 "replace": [{"old": "number = 1\n", "new": "number = 2\n"}]},
                {"path": "src/fable_realm/one.txt", "create": "one\n"},
                {"path": "src/fable_realm/two.txt", "create": "two\n"},
            ],
        }
        self.path = self.root / "update_case.eidos.json"
        self.raw = json.dumps(self.package).encode()
        self.path.write_bytes(self.raw)

    def cli(self, command, status, code=0):
        result = subprocess.run(
            [sys.executable, "-B", "eidos.py", command, str(self.path)],
            cwd=self.root, env=self.env, text=True, capture_output=True, timeout=15,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertIn(f"RESULT: {status}", result.stdout)
        return result.stdout

    def apply_in_process(self, code, status):
        output = io.StringIO()
        with patch.dict(os.environ, {"LOCALAPPDATA": str(self.local)}), redirect_stdout(output):
            value = transaction.apply_package(
                self.root, self.path, self.raw, self.path.stat(), self.package, lambda package, rows: None,
            )
        self.assertEqual(value, code, output.getvalue())
        self.assertIn(f"RESULT: {status}", output.getvalue())
        return output.getvalue()

    def journal(self):
        journals = list(self.storage.glob("update-backups/eidos-*/manifest.json"))
        self.assertEqual(len(journals), 1)
        return journals[0].parent, json.loads(journals[0].read_bytes())

    def read_metrics(self, query):
        path = self.storage / "eidos/analytics.db"
        connection = sqlite3.connect(path)
        try:
            return connection.execute(query).fetchall()
        finally:
            connection.close()

    def test_apply_and_repeat(self):
        self.cli("preview", "READY")
        self.assertFalse(self.local.exists())
        self.assertIn("Delivery metrics recorded", self.cli("apply", "APPLIED"))
        directory, manifest = self.journal()
        self.assertEqual(manifest["state"], "APPLIED")
        self.assertEqual(manifest["archive_status"], "COMPLETED")
        self.assertEqual(Path(manifest["archive_path"]).read_bytes(), self.raw)
        self.assertFalse(self.path.exists())
        self.assertEqual((self.source / "demo.py").read_bytes(), self.new)
        self.assertEqual((self.source / "two.txt").read_bytes(), b"two\n")
        self.assertEqual((directory / "src/fable_realm/demo.py.bak").read_bytes(), self.old)
        simulated = render(directory, self.package)
        constants = {}
        for node in ast.parse(simulated).body:
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                if node.targets[0].id in {"HASHES", "EDITS", "ADDS"}:
                    constants[node.targets[0].id] = ast.literal_eval(node.value)
        newline, edits = constants["EDITS"]["src/fable_realm/demo.py"]
        old, new = (piece.replace("\n", newline).encode() for piece in edits[0])
        self.assertEqual(self.old.replace(old, new), self.new)
        self.assertEqual(constants["ADDS"]["src/fable_realm/one.txt"], "one\n")
        expected = [(manifest["run_id"], "legacy-template-v1", len(simulated), len(self.raw), None)]
        query = "SELECT run_id, method, baseline_bytes, package_bytes, package_tokens FROM delivery_metrics"
        self.assertEqual(self.read_metrics(query), expected)
        self.path.write_bytes(self.raw)
        self.assertIn("Delivery metrics already recorded", self.cli("apply", "ALREADY APPLIED"))
        self.assertEqual(self.journal()[0], directory)
        self.assertEqual(self.read_metrics(query), expected)

    def test_recheck_after_preview(self):
        self.cli("preview", "READY")
        (self.source / "two.txt").write_bytes(b"author")
        self.cli("apply", "CONFLICT", 3)
        self.assertFalse((self.storage / "update-backups").exists())
        self.assertEqual((self.source / "demo.py").read_bytes(), self.old)
        self.assertFalse((self.source / "one.txt").exists())

    def test_failure_after_two_writes_rolls_back(self):
        original_publish = transaction.publish

        def fail_third(staged, target, create):
            if target.name == "two.txt":
                raise OSError("injected publication failure")
            original_publish(staged, target, create)

        with patch.object(transaction, "publish", side_effect=fail_third):
            self.assertIn("Files restored: 2", self.apply_in_process(1, "ROLLED_BACK"))
        self.assertEqual((self.source / "demo.py").read_bytes(), self.old)
        self.assertFalse((self.source / "one.txt").exists())
        self.assertFalse((self.source / "two.txt").exists())
        self.assertTrue(self.path.is_file())
        self.assertEqual(self.journal()[1]["state"], "ROLLED_BACK")
        self.assertFalse((self.storage / "eidos/analytics.db").exists())
        self.assertEqual(list(self.source.glob(".eidos-*")), [])

    def test_external_change_during_rollback(self):
        original_publish = transaction.publish

        def fail_third(staged, target, create):
            if target.name == "two.txt":
                (self.source / "demo.py").write_bytes(b"author")
                raise OSError("injected publication failure")
            original_publish(staged, target, create)

        with patch.object(transaction, "publish", side_effect=fail_third):
            self.apply_in_process(4, "RECOVERY_REQUIRED")
        self.assertEqual((self.source / "demo.py").read_bytes(), b"author")
        self.assertFalse((self.source / "one.txt").exists())
        self.assertEqual(self.journal()[1]["unresolved"], ["src/fable_realm/demo.py"])
        self.cli("apply", "RECOVERY_REQUIRED", 4)

    def test_archive_failure_and_retry(self):
        original_write = history.write_file

        def fail_package(path, data):
            if path.name == "package.eidos.json":
                raise OSError("archive unavailable")
            original_write(path, data)

        with patch.object(history, "write_file", side_effect=fail_package):
            self.apply_in_process(5, "APPLIED")
        directory, manifest = self.journal()
        self.assertEqual(manifest["archive_status"], "FAILED")
        self.assertTrue(self.path.is_file())
        self.assertEqual((self.source / "demo.py").read_bytes(), self.new)
        self.cli("apply", "ALREADY APPLIED")
        self.assertFalse(self.path.exists())
        self.assertEqual(self.journal()[0], directory)
        self.assertEqual(self.journal()[1]["archive_status"], "COMPLETED")
        self.assertEqual(self.read_metrics("SELECT COUNT(*) FROM delivery_metrics"), [(1,)])

    def test_delivery_database_failure_and_backfill(self):
        path = self.storage / "eidos/analytics.db"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"foreign database")
        self.assertIn("Delivery metrics unavailable", self.cli("apply", "APPLIED"))
        self.assertEqual(path.read_bytes(), b"foreign database")
        directory, manifest = self.journal()
        self.assertEqual(manifest["archive_status"], "COMPLETED")
        self.assertEqual((self.source / "demo.py").read_bytes(), self.new)
        self.assertEqual((self.source / "one.txt").read_bytes(), b"one\n")
        path.rename(path.with_suffix(".foreign"))
        self.path = Path(manifest["archive_path"])
        self.assertIn("Delivery metrics recorded", self.cli("apply", "ALREADY APPLIED"))
        self.assertIn("Delivery metrics already recorded", self.cli("apply", "ALREADY APPLIED"))
        self.assertTrue(self.path.is_file())
        self.assertEqual(self.journal()[0], directory)
        self.assertEqual(self.read_metrics("SELECT COUNT(*) FROM delivery_metrics"), [(1,)])

    def test_schema_migration_preserves_session_rows(self):
        path = self.storage / "eidos/analytics.db"
        path.parent.mkdir(parents=True)
        connection = sqlite3.connect(path)
        try:
            schema = PROJECT / "tools/eidos/analytics/schema.sql"
            connection.executescript(schema.read_text(encoding="utf-8"))
            connection.execute(
                "INSERT INTO ai_sessions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                ("previous-id", "repo", "demo", "before", "legacy", 5, 0, "sha", None, None, "{}"),
            )
            connection.commit()
        finally:
            connection.close()
        self.cli("apply", "APPLIED")
        self.assertEqual(self.read_metrics("PRAGMA user_version"), [(4,)])
        self.assertEqual(self.read_metrics("SELECT session_id, byte_offset FROM ai_sessions"), [("previous-id", 5)])
        self.assertEqual(self.read_metrics("SELECT COUNT(*) FROM delivery_metrics"), [(1,)])

    def test_already_applied_without_manifest_does_not_create_metrics(self):
        (self.source / "demo.py").write_bytes(self.new)
        (self.source / "one.txt").write_bytes(b"one\n")
        (self.source / "two.txt").write_bytes(b"two\n")
        self.cli("apply", "ALREADY APPLIED")
        self.assertFalse((self.storage / "eidos/analytics.db").exists())

    def test_package_outside_working_location_is_retained(self):
        destination = self.home / "example.eidos.json"
        self.path.rename(destination)
        self.path = destination
        self.cli("apply", "APPLIED")
        self.assertEqual(destination.read_bytes(), self.raw)

    def test_lock_blocks_other_process(self):
        repository_id = digest(os.path.normcase(str(self.root)).encode())[:24]
        with transaction.repository_lock(self.storage, repository_id):
            self.cli("apply", "CONFLICT", 3)
        self.assertFalse((self.storage / "update-backups").exists())

    def test_process_interruption_blocks_next_apply(self):
        script = """
import os
from tools.eidos import transaction
from tools.eidos.cli import main
original = transaction.publish

def interrupt(staged, target, create):
    original(staged, target, create)
    os._exit(77)

transaction.publish = interrupt
main()
"""
        result = subprocess.run(
            [sys.executable, "-B", "-c", script, "apply", str(self.path)], cwd=self.root,
            env=self.env, timeout=15, capture_output=True,
        )
        self.assertEqual(result.returncode, 77, result.stderr)
        self.assertEqual((self.source / "demo.py").read_bytes(), self.new)
        directory, manifest = self.journal()
        self.assertEqual(manifest["state"], "APPLYING")
        self.assertIn("current=RESULT", self.history_command("show", directory.name))
        self.assertIn("current=BASE", self.history_command("show", directory.name))
        self.assertIn("RECOVERY_REQUIRED", self.history_command("rollback", directory.name, 4))
        self.cli("apply", "RECOVERY_REQUIRED", 4)

    def history_command(self, command, run_id=None, code=0):
        args = [sys.executable, "-B", "eidos.py", command]
        if run_id is not None:
            args.append(run_id)
        result = subprocess.run(args, cwd=self.root, env=self.env, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def snapshot_all(self):
        return {
            item.relative_to(self.home): item.read_bytes() if item.is_file() else None
            for item in self.home.rglob("*")
        }

    def test_history_and_show_are_read_only(self):
        empty = self.snapshot_all()
        self.assertIn("No EIDOS executions", self.history_command("history"))
        self.assertEqual(empty, self.snapshot_all())
        self.cli("apply", "APPLIED")
        directory, manifest = self.journal()
        before = self.snapshot_all()
        history_result = self.history_command("history")
        self.assertIn(directory.name, history_result)
        self.assertIn("APPLIED", history_result)
        show = self.history_command("show", directory.name)
        self.assertIn("current=RESULT | backup=PASS", show)
        self.assertIn("current=RESULT | backup=N/A", show)
        self.assertIn(manifest["archive_path"], show)
        self.assertEqual(before, self.snapshot_all())

    def test_historical_rollback_can_be_reversed(self):
        self.cli("apply", "APPLIED")
        directory, _ = self.journal()
        self.assertIn("Rollback completed", self.history_command("rollback", directory.name))
        self.assertEqual((self.source / "demo.py").read_bytes(), self.old)
        self.assertFalse((self.source / "one.txt").exists())
        self.assertFalse((self.source / "two.txt").exists())
        restorations = [path for path in directory.parent.iterdir() if path != directory]
        self.assertEqual(len(restorations), 1)
        restoration = restorations[0]
        manifest = json.loads((restoration / "manifest.json").read_bytes())
        self.assertEqual((manifest["kind"], manifest["reverts_run_id"]), ("rollback", directory.name))
        self.assertEqual(manifest["archive_status"], "NOT_APPLICABLE")
        self.assertEqual((restoration / "src/fable_realm/demo.py.bak").read_bytes(), self.new)
        self.assertEqual((restoration / "src/fable_realm/one.txt.bak").read_bytes(), b"one\n")
        self.assertIn("CONFLICT", self.history_command("rollback", directory.name, 3))
        self.history_command("rollback", restoration.name)
        self.assertEqual((self.source / "demo.py").read_bytes(), self.new)
        self.assertEqual((self.source / "two.txt").read_bytes(), b"two\n")
        self.assertEqual(self.read_metrics("SELECT COUNT(*) FROM delivery_metrics"), [(1,)])

    def test_rollback_refuses_later_edit_and_bad_backup(self):
        self.cli("apply", "APPLIED")
        directory, _ = self.journal()
        target = self.source / "demo.py"
        target.write_bytes(b"author")
        previous = self.snapshot_all()
        self.assertIn("RESULT: CONFLICT", self.history_command("rollback", directory.name, 3))
        self.assertEqual(previous, self.snapshot_all())
        self.assertIn("current=DIVERGED", self.history_command("show", directory.name))
        target.write_bytes(self.new)
        (directory / "src/fable_realm/demo.py.bak").write_bytes(b"bad")
        previous = self.snapshot_all()
        self.assertIn("Backup SHA-256 mismatch", self.history_command("rollback", directory.name, 2))
        self.assertEqual(previous, self.snapshot_all())

    def test_refuse_other_checkout_and_missing_manifest(self):
        self.cli("apply", "APPLIED")
        directory, _ = self.journal()
        other = self.home / "other"
        shutil.copytree(self.root, other)
        result = subprocess.run(
            [sys.executable, "-B", "eidos.py", "rollback", directory.name],
            cwd=other, env=self.env, text=True, capture_output=True, timeout=15,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Invalid run ID", result.stdout)
        (directory / "manifest.json").unlink()
        previous = self.snapshot_all()
        self.assertIn("missing journal", self.history_command("rollback", directory.name, 2))
        self.assertEqual(previous, self.snapshot_all())

    def test_restore_failure_compensates_its_own_deletions(self):
        from tools.eidos.recovery import rollback_run

        self.cli("apply", "APPLIED")
        directory, _ = self.journal()

        def fail_replace(staged, target, create):
            if target.name == "demo.py":
                raise OSError("injected historical restoration failure")
            original_publish(staged, target, create)

        original_publish = transaction.publish
        captured = io.StringIO()
        with patch.object(transaction, "publish", side_effect=fail_replace), patch.dict(
            os.environ, {"LOCALAPPDATA": str(self.local)}
        ), redirect_stdout(captured):
            self.assertEqual(rollback_run(self.root, directory.name), 1)
        self.assertIn("Files restored: 2", captured.getvalue())
        self.assertEqual((self.source / "demo.py").read_bytes(), self.new)
        self.assertEqual((self.source / "one.txt").read_bytes(), b"one\n")
        self.assertEqual((self.source / "two.txt").read_bytes(), b"two\n")
        self.assertEqual(list(self.source.glob(".eidos-*")), [])

    def test_backup_failure_prevents_all_publication(self):
        with patch.object(transaction, "create_backups", side_effect=OSError("backup unavailable")):
            self.apply_in_process(1, "ROLLED_BACK")
        self.assertEqual((self.source / "demo.py").read_bytes(), self.old)
        self.assertFalse((self.source / "one.txt").exists())
        self.assertTrue(self.path.exists())
