"""Verify the developer reader against isolated executions of the real EIDOS engine."""

from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from tools.eidos import __version__
from tools.eidos.package import read_package, read_package_bytes
from tools.eidos.recovery import rollback_run
from tools.eidos.transaction import apply_package
from src.fable_realm.infrastructure import eidos_reader as reader
from src.fable_realm.ui import coauthor_eidos_engine as panel


class EnginePanelTest(TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.sandbox = Path(temp.name).resolve()
        self.root = self.sandbox / "repo"
        self.root.mkdir()
        (self.root / "main.py").touch()
        (self.root / "src/fable_realm").mkdir(parents=True)
        self.local = self.sandbox / "local"
        self.storage = self.local / "FableRealm"
        env = patch.dict("os.environ", {"LOCALAPPDATA": str(self.local)})
        env.start()
        self.addCleanup(env.stop)

    def test_empty_and_unavailable_data_never_create_storage(self):
        self.assertEqual(reader.package_catalog(self.root), ({}, 0, 0))
        self.assertEqual(reader.execution_history(self.root, self.storage), ([], 0))
        self.assertFalse(self.local.exists())
        with patch.object(panel.reader, "WORKSPACE", self.root / "absent"), patch.object(
            panel.st, "caption"
        ), patch.object(panel.st, "warning") as warning, patch.object(panel, "render_packages") as packages:
            panel.render_eidos_engine()
            warning.assert_called_once_with("The EIDOS workspace is unavailable.")
            packages.assert_not_called()
        with patch.object(panel.reader, "ENGINE_VERSION", None), patch.object(panel.st, "info") as info:
            panel.render_eidos_engine()
            info.assert_called_once_with("EIDOS Engine is unavailable in this installation.")
        self.local.touch()
        with self.assertRaises(ValueError):
            reader.execution_history(self.root, self.storage)

    def test_check_history_and_backups_match_real_execution_without_writes(self):
        fixture = Path(__file__).parent / "eidos/fixtures/workflow/status.txt"
        target = self.root / "tests/eidos/fixtures/workflow/status.txt"
        target.parent.mkdir(parents=True)
        target.write_bytes(fixture.read_bytes())
        example = Path(__file__).resolve().parents[1] / "docs/eidos/examples/edit_text.eidos.json"
        package_path = self.root / "update_status.eidos.json"
        package_path.write_bytes(example.read_bytes())
        # Preserve a second copy as an example; apply archives the working package.
        example_copy = self.root / "docs/eidos/examples/edit_text.eidos.json"
        example_copy.parent.mkdir(parents=True)
        example_copy.write_bytes(package_path.read_bytes())
        ignored = self.root / "ignore.eidos.json"
        ignored.write_bytes(b"{}")
        invalid = self.root / "update_invalid.eidos.json"
        invalid.write_bytes(b"{}")
        visible, unavailable, total = reader.package_catalog(self.root)
        self.assertEqual((unavailable, total), (0, 3))
        actual, unavailable, total = reader.package_catalog(self.root, include_examples=False)
        self.assertEqual((unavailable, total), (0, 2))
        self.assertTrue(all(not reader.is_example_package(self.root, path) for path in actual.values()))
        self.assertTrue(any(reader.is_example_package(self.root, path) for path in visible.values()))
        self.assertNotIn(ignored.name, visible)
        before = self.snapshot()
        self.assertEqual(reader.ENGINE_VERSION, __version__)
        summary, rows = reader.package_check(self.root, package_path)
        self.assertEqual(summary["Status"], "READY")
        self.assertEqual(rows[0]["Status"], "READY")
        with self.assertRaises(ValueError):
            reader.package_check(self.root, invalid)
        self.assertEqual(self.snapshot(), before)

        raw, identity = read_package_bytes(package_path)
        with patch("tools.eidos.transaction.report_delivery"):
            result = apply_package(self.root, package_path, raw, identity, read_package(package_path), lambda *_: None)
        self.assertEqual(result, 0)
        self.assertFalse(package_path.exists())
        # Add an unreadable journal alongside the valid one. It must not hide valid history.
        key = reader.repository_key(self.root)
        foreign = self.storage / "update-backups" / ("eidos-" + "0" * 24 + "-" + "0" * 32)
        foreign.mkdir()
        bad = foreign.with_name(f"eidos-{key}-{'0' * 32}")
        bad.mkdir()
        (bad / "manifest.json").write_bytes(b"{}")
        before = self.snapshot()
        history, skipped = reader.execution_history(self.root, self.storage)
        self.assertEqual((len(history), skipped), (1, 1))
        run_id = history[0]["Run ID"]
        self.assertEqual(history[0]["State"], "APPLIED")
        self.assertEqual(reader.package_check(self.root, example_copy)[0]["Status"], "ALREADY APPLIED")
        rows, archive = reader.execution_details(self.root, self.storage, run_id)
        self.assertEqual((rows[0]["Current"], rows[0]["Backup"], archive), ("RESULT", "PASS", "VERIFIED"))
        self.assertEqual(self.snapshot(), before)

        # CLI deliberately refuses recovery while that invalid journal exists.
        bad.rename(self.sandbox / "quarantined-fixture-journal")
        self.assertEqual(rollback_run(self.root, run_id), 0)
        history, _ = reader.execution_history(self.root, self.storage)
        undone_run = next(row["Run ID"] for row in history if row["Kind"] == "rollback")
        self.assertEqual(reader.execution_details(self.root, self.storage, undone_run)[1], "N/A")
        backup = self.storage / "update-backups" / run_id / "tests/eidos/fixtures/workflow/status.txt.bak"
        backup.unlink()
        (self.storage / "update-packages" / run_id / "package.eidos.json").write_bytes(b"{}")
        target.write_bytes(b"diverged")
        before = self.snapshot()
        self.assertEqual(reader.package_check(self.root, example_copy)[0]["Status"], "CONFLICT")
        rows, archive = reader.execution_details(self.root, self.storage, run_id)
        self.assertEqual((rows[0]["Current"], rows[0]["Backup"], archive), ("DIVERGED", "FAIL", "HASH MISMATCH"))
        with self.assertRaises(ValueError):
            reader.execution_details(self.root, self.storage, "../untrusted")
        self.assertEqual(self.snapshot(), before)

    def snapshot(self):
        return {
            path.relative_to(self.sandbox).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
            if path.is_file() else None
            for path in self.sandbox.rglob("*")
        }
