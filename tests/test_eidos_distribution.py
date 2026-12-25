"""Local export and installation/project boundary regression checks."""
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import Future
from unittest import TestCase
from unittest.mock import patch, Mock
from zipfile import ZipFile
import os

from src.fable_realm.infrastructure import eidos_distribution as distribution
from src.fable_realm.infrastructure.eidos_runtime import installation_root, legacy_project
from src.fable_realm.ui import eidos_desktop_window as ui


class DistributionTest(TestCase):
    def test_export_allowlist_and_no_overwrite(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            for source in distribution.SOURCES:
                path = root / source
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"# test source\n" if path.suffix==".py" else b"fixture")
            (root / "private-token.txt").write_text("synthetic private file")
            target = root / "release.zip"
            distribution.export_distribution(root, target)
            before = target.read_bytes()
            with ZipFile(target) as archive:
                self.assertNotIn("private-token.txt", archive.namelist())
                self.assertIn("eidos_engine/__main__.py", archive.namelist())
                self.assertIn("distribution-manifest.json", archive.namelist())
                self.assertFalse(any(name.startswith("src/fable_realm") for name in archive.namelist()))
            with self.assertRaises(FileExistsError):
                distribution.export_distribution(root, target)
            self.assertEqual(target.read_bytes(), before)

    def test_runner_uses_installation_not_project(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            result = Future()
            with patch.object(ui.subprocess, "run", return_value=Mock(returncode=0, stdout="done")) as command:
                ui.run_change(root, "apply", "package.eidos.json", "signature", result)
            args = command.call_args.args[0]
            self.assertEqual(command.call_args.kwargs["cwd"], installation_root())
            self.assertIn("--workspace", args)
            self.assertIn(str(root), args)
            self.assertEqual(result.result(), (0, "done"))

    def test_legacy_mode_requires_expected_layout(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            (root / "main.py").touch()
            (root / "src/fable_realm").mkdir(parents=True)
            self.assertFalse(legacy_project(root))
            (root / "eidos.py").touch()
            (root / "docs/eidos").mkdir(parents=True)
            (root / "docs/eidos/EIDOS_PACKAGE_FORMAT.md").touch()
            self.assertTrue(legacy_project(root))
