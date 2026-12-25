"""Product boundaries must apply to the planner, rollback and portable scope."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.eidos import portable, repository
from tools.eidos.planner import plan
from tools.eidos.recovery import reviewed_targets


class ProjectBoundaryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.local = self.root / "local"
        self.managed = self.local / "Programs/EIDOS ENGINE"
        self.data = self.local / "EIDOS/data"
        self.standalone = self.root / "standalone"
        for path in (self.managed / "eidos-chrome", self.data,
                     self.standalone / "eidos_engine", self.root / "src/fable_realm"):
            path.mkdir(parents=True)
        (self.standalone / "eidos_engine/__main__.py").touch()
        (self.standalone / "distribution-manifest.json").write_text("{}")
        (self.root / "main.py").touch()
        environment = patch.dict(os.environ, LOCALAPPDATA=str(self.local))
        environment.start()
        self.addCleanup(environment.stop)

    def test_project_remains_available(self):
        self.assertEqual(repository.workspace_root(self.root), self.root)
        status, _ = plan(self.root, [{"path": "src/fable_realm/demo.py", "create": "x = 1\n"}])
        self.assertEqual(status, "READY")
        with repository.portable_scope(self.root, ["src/fable_realm/demo.py"]):
            self.assertTrue(repository.qualify(self.root, "src/fable_realm/demo.py").name == "demo.py")

    def test_product_and_data_cannot_be_chosen_as_projects(self):
        for root in (self.managed, self.managed / "eidos-chrome", self.data, self.standalone):
            with self.subTest(root=root), patch("tools.eidos.portable.subprocess.run") as git:
                with self.assertRaisesRegex(ValueError, "not project"):
                    portable.project_root(root)
                git.assert_not_called()

    def test_ancestor_project_cannot_reach_private_storage_or_standalone(self):
        for relative in ("local/EIDOS/data/config.json", "standalone/eidos_engine/__main__.py"):
            with self.subTest(relative=relative), repository.portable_scope(self.root, [relative]):
                with self.assertRaisesRegex(ValueError, "not project"):
                    plan(self.root, [{"path": relative, "create": "{}"}])
                manifest = {"targets": [{"path": relative, "operation": "create", "before_sha256": None,
                                         "after_sha256": "a" * 64, "backup": None}]}
                with self.assertRaisesRegex(ValueError, "not project"):
                    reviewed_targets(self.root, manifest)
                self.assertFalse((self.root / "local/EIDOS/data/config.json").exists())


if __name__ == "__main__":
    unittest.main()
