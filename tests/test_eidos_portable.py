"""Isolated manual-workspace contract; no real user data or model calls."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
from io import BytesIO

from tools.eidos import portable
from tools.eidos.repository import qualify, portable_scope
from tools.eidos.builder import encode_document
from tools.eidos.history import repository_key


class PortableTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.a, self.b = base / "a", base / "b"
        for root in (self.a, self.b):
            root.mkdir()
            (root / "sample.py").write_bytes(b"x = 1\n")
        mock = patch.object(portable, "project_root", side_effect=lambda root: Path(root))
        mock.start()
        self.addCleanup(mock.stop)
        self.env = patch.dict(os.environ, {"LOCALAPPDATA": str(base / "local")})
        self.env.start()
        self.addCleanup(self.env.stop)

    def draft(self, path="sample.py"):
        return encode_document({"id":"portable","name":"Portable","description":"Example","category":"ui",
                                "files":[{"path":path,"replace":[{"old":"x = 1","new":"x = 2"}]}]})

    def test_scope_and_cross_project_refusal(self):
        with self.assertRaises(ValueError):
            qualify(self.a, "sample.py")
        archive, snapshot = portable.prepare(self.a, ["sample.py"])
        with ZipFile(BytesIO(archive)) as zip_file:
            self.assertEqual(zip_file.namelist(), ["sample.py"])
        raw = portable.build(self.a, "Claude", self.draft(), snapshot)
        self.assertEqual(portable.review(self.a, raw)[0], "READY")
        with self.assertRaises(ValueError):
            portable.review(self.b, raw)
        with self.assertRaises(ValueError):
            portable.install(self.b, raw)
        self.assertEqual((self.b / "sample.py").read_bytes(), b"x = 1\n")
        with self.assertRaises(ValueError):
            qualify(self.a, "sample.py")

    def test_snapshot_conflict_and_unselected_file(self):
        _, snapshot = portable.prepare(self.a, ["sample.py"])
        with self.assertRaises(ValueError):
            portable.build(self.a, "ChatGPT", self.draft("other.py"), snapshot)
        (self.a / "sample.py").write_bytes(b"x = 3\n")
        with self.assertRaises(ValueError):
            portable.build(self.a, "Claude", self.draft(), snapshot)
        with self.assertRaises(ValueError):
            portable.prepare(self.a, ["credentials.json"])

    def test_apply_and_rollback(self):
        _, snapshot = portable.prepare(self.a, ["sample.py"])
        raw = portable.build(self.a, "Claude", self.draft(), snapshot)
        self.assertEqual(portable.install(self.a, raw), 0)
        self.assertEqual((self.a / "sample.py").read_bytes(), b"x = 2\n")
        from tools.eidos.history import local_storage
        runs = list((local_storage(self.a) / "update-backups").glob("eidos-" + repository_key(self.a) + "-*"))
        self.assertEqual(len(runs), 1)
        _, _, signature = portable.rollback_preview(self.a, runs[0].name)
        with self.assertRaises(ValueError):
            portable.rollback_preview(self.b, runs[0].name)
        self.assertEqual(portable.rollback(self.a, runs[0].name, signature), 0)
        self.assertEqual((self.a / "sample.py").read_bytes(), b"x = 1\n")
        self.assertEqual((self.b / "sample.py").read_bytes(), b"x = 1\n")


if __name__ == "__main__":
    unittest.main()
