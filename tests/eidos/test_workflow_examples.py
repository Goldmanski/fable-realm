"""Verify the documented package examples against the legacy delivery method."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from tools.eidos.analytics.baseline import render

PROJECT = Path(__file__).resolve().parents[2]
FIXTURES = Path("tests/eidos/fixtures/workflow")
EXAMPLES = PROJECT / "docs/eidos/examples"


class WorkflowExamplesTests(unittest.TestCase):
    def make_workspace(self, directory):
        (directory / "src/fable_realm").mkdir(parents=True)
        (directory / "main.py").touch()
        shutil.copytree(PROJECT / FIXTURES, directory / FIXTURES)
        return directory

    def execute(self, cwd, storage, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-B", *args], cwd=cwd,
            env=dict(os.environ, LOCALAPPDATA=str(storage), PYTHONIOENCODING="utf-8"),
            encoding="utf-8", capture_output=True, timeout=20,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def contents(self, root):
        return {p.name: p.read_bytes() for p in (root / FIXTURES).iterdir()}

    def test_examples_match_legacy_output(self):
        for name, result in (
            ("edit_text", {"status.txt": b"Status: ready"}),
            ("create_note", {"note.txt": b"Prepared by EIDOS.\n"}),
            ("multi_file", {
                "status.txt": b"Status: ready",
                "settings.json": b'{"enabled": true}',
                "note.txt": b"Prepared by EIDOS.\n",
            }),
        ):
            with self.subTest(example=name), tempfile.TemporaryDirectory() as temporary:
                home = Path(temporary).resolve()
                eidos = self.make_workspace(home / "eidos")
                legacy = self.make_workspace(home / "legacy")
                before = self.contents(eidos)
                shutil.copyfile(PROJECT / "eidos.py", eidos / "eidos.py")
                shutil.copytree(PROJECT / "tools", eidos / "tools", ignore=shutil.ignore_patterns("__pycache__"))
                package = EXAMPLES / f"{name}.eidos.json"
                eidos_data = home / "eidos-data"
                self.assertIn("RESULT: READY", self.execute(eidos, eidos_data, "eidos.py", "check", str(package)))
                self.assertIn("RESULT: READY", self.execute(eidos, eidos_data, "eidos.py", "preview", str(package)))
                self.assertEqual(self.contents(eidos), before)
                self.assertFalse(eidos_data.exists())
                self.assertIn("RESULT: APPLIED", self.execute(eidos, eidos_data, "eidos.py", "apply", str(package)))
                manifest = next(eidos_data.glob("FableRealm/update-backups/eidos-*/manifest.json"))
                legacy_script = render(manifest.parent, json.loads(package.read_bytes()))
                (legacy / "update_legacy_test.py").write_bytes(legacy_script)
                self.execute(legacy, home / "legacy-data", "update_legacy_test.py")
                self.assertEqual(self.contents(eidos), before | result)
                self.assertEqual(self.contents(eidos), self.contents(legacy))

    def test_missing_hashes_refuse_strict_package(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary).resolve()
            project = self.make_workspace(home / "repo")
            shutil.copyfile(PROJECT / "eidos.py", project / "eidos.py")
            shutil.copytree(PROJECT / "tools", project / "tools", ignore=shutil.ignore_patterns("__pycache__"))
            raw = (EXAMPLES / "edit_text.eidos.json").read_bytes()
            storage = home / "local"
            before = self.contents(project)
            for field in ("before", "after"):
                with self.subTest(field=field):
                    package = json.loads(raw)
                    del package["files"][0][field]
                    path = project / "package.json"
                    path.write_text(json.dumps(package), encoding="utf-8")
                    report = self.execute(project, storage, "eidos.py", "check", str(path), code=2)
                    self.assertIn("RESULT: ERROR", report)
                    self.assertEqual(self.contents(project), before)
                    self.assertFalse(storage.exists())
