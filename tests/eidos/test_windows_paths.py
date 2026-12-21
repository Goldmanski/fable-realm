"""Run the CLI cycle with the backup path length that previously failed on Windows."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parents[2]
PREFIX = "\\\\?\\"
WORKFLOW = Path("tests/eidos/fixtures/workflow/status.txt")
EXAMPLE = PROJECT / "docs/eidos/examples/edit_text.eidos.json"


@unittest.skipUnless(os.name == "nt", "Windows extended paths")
class WindowsPathTests(unittest.TestCase):
    def test_apply_and_rollback_at_the_reported_backup_path_length(self):
        # The cleanup path must itself support walking the long fixture.
        with tempfile.TemporaryDirectory(prefix="eidos-windows-", dir=PREFIX + tempfile.gettempdir()) as tmp:
            sandbox = Path(tmp.removeprefix(PREFIX))
            root = sandbox / "repo"
            (root / "src/fable_realm").mkdir(parents=True)
            (root / "main.py").touch()
            shutil.copyfile(PROJECT / "eidos.py", root / "eidos.py")
            shutil.copytree(PROJECT / "tools", root / "tools", ignore=shutil.ignore_patterns("__pycache__"))
            original = (PROJECT / WORKFLOW).read_bytes()
            target = root / WORKFLOW
            target.parent.mkdir(parents=True)
            target.write_bytes(original)

            placeholder = "eidos-" + "0" * 24 + "-" + "0" * 32
            storage = sandbox / "local"
            example_parent = storage / "FableRealm/update-backups" / placeholder / WORKFLOW.parent
            padding = 254 - len(str(example_parent))
            self.assertGreaterEqual(padding, 0, "Use a shorter TEMP root for the exact regression case")
            storage = storage.with_name(storage.name + "x" * padding)
            backup_root = Path(PREFIX + str(storage)) / "FableRealm/update-backups"
            package = root / "update_regression.eidos.json"
            package.write_bytes(EXAMPLE.read_bytes())
            environment = dict(os.environ, LOCALAPPDATA=str(storage), PYTHONIOENCODING="utf-8")

            def command(*args):
                run = subprocess.run(
                    [sys.executable, "-B", "eidos.py", *args], cwd=root,
                    env=environment, capture_output=True, encoding="utf-8", timeout=20,
                )
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                return run.stdout

            self.assertIn("RESULT: READY", command("check", package.name))
            self.assertFalse(backup_root.exists())
            self.assertIn("RESULT: APPLIED", command("apply", package.name))
            after = target.read_bytes()
            self.assertNotEqual(after, original)
            manifest_path = next(backup_root.glob("eidos-*/manifest.json"))
            manifest = json.loads(manifest_path.read_bytes())
            run_id = manifest["run_id"]
            self.assertEqual(manifest["repository_root"], str(root))
            expected_key = hashlib.sha256(os.path.normcase(str(root)).encode()).hexdigest()[:24]
            self.assertEqual(manifest["repository_id"], expected_key)
            backup = manifest_path.parent / (WORKFLOW.as_posix() + ".bak")
            self.assertEqual(len(str(backup).removeprefix(PREFIX)), 269)
            self.assertEqual(backup.read_bytes(), original)
            self.assertEqual(manifest["archive_status"], "COMPLETED")
            archive = manifest["archive_path"]
            self.assertFalse(archive.startswith(PREFIX))
            self.assertEqual(Path(PREFIX + archive).read_bytes(), EXAMPLE.read_bytes())
            self.assertFalse(package.exists())
            self.assertIn(run_id, command("history"))
            self.assertIn("current=RESULT | backup=PASS", command("show", run_id))
            self.assertIn("1 | 7,402 | 547 | 6,855", command("report", "--group-by", "category"))

            self.assertIn("Rollback completed.", command("rollback", run_id))
            self.assertEqual(target.read_bytes(), original)
            self.assertIn("current=BASE | backup=PASS", command("show", run_id))
            restored_run = next(
                path for path in backup_root.glob("eidos-*/manifest.json") if path != manifest_path
            )
            rollback_manifest = json.loads(restored_run.read_bytes())
            self.assertEqual(rollback_manifest["reverts_run_id"], run_id)
            self.assertEqual((restored_run.parent / (WORKFLOW.as_posix() + ".bak")).read_bytes(), after)
