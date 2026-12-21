"""Verify that check accepts the ordinary Windows path printed in a journal."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PREFIX = "\\\\?\\"
PACKAGE = ROOT / "docs/eidos/examples/create_note.eidos.json"


@unittest.skipUnless(os.name == "nt", "Windows extended paths")
class LongArchiveTest(unittest.TestCase):
    def test_check_archive_without_manual_prefix(self):
        with tempfile.TemporaryDirectory(prefix="eidos-archive-", dir=PREFIX + tempfile.gettempdir()) as tmp:
            lab = Path(tmp.removeprefix(PREFIX))
            root = lab / "repo"
            (root / "src/fable_realm").mkdir(parents=True)
            (root / "tests/eidos/fixtures/workflow").mkdir(parents=True)
            (root / "main.py").touch()
            shutil.copyfile(ROOT / "eidos.py", root / "eidos.py")
            shutil.copytree(ROOT / "tools", root / "tools", ignore=shutil.ignore_patterns("__pycache__"))
            storage = lab / ("local-" + "x" * 115)
            package = root / "update_archive_test.eidos.json"
            package.write_bytes(PACKAGE.read_bytes())
            env = dict(os.environ, LOCALAPPDATA=str(storage), PYTHONIOENCODING="utf-8")

            def command(*args):
                run = subprocess.run(
                    [sys.executable, "-B", "eidos.py", *args], cwd=root,
                    env=env, encoding="utf-8", capture_output=True, timeout=20,
                )
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                return run.stdout

            self.assertIn("RESULT: APPLIED", command("apply", package.name))
            archives = Path(PREFIX + str(storage)) / "FableRealm/update-packages"
            archived = next(archives.glob("eidos-*/package.eidos.json"))
            plain_path = str(archived).removeprefix(PREFIX)
            self.assertGreater(len(plain_path), 260)
            self.assertIn("RESULT: ALREADY APPLIED", command("check", plain_path))
            self.assertIn("Rollback completed.", command("rollback", archived.parent.name))
            self.assertIn("RESULT: READY", command("check", plain_path))
