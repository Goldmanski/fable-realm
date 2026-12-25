"""Isolated inbox, project scope and existing archive/analytics integration."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.fable_realm.infrastructure import eidos_reader as reader
from tests.eidos.test_apply import ApplyTests


class InboxTests(unittest.TestCase):
    def test_project_and_dev_catalogs(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            with patch.dict(os.environ, {"LOCALAPPDATA": str(base / "local")}):
                first, second = base / "a" / "same", base / "b" / "same"
                folder = reader.prepare_inbox(first)
                other = reader.prepare_inbox(second)
                self.assertNotEqual(folder, other)
                dev = reader.prepare_inbox(first, product=True)
                self.assertEqual(dev, reader.inbox_directory(second, product=True))
                def put(where, name, category):
                    (where / name).write_text(json.dumps({"category": category}), encoding="utf8")
                put(folder, "one.eidos.json", "testing")
                put(folder, "wrong.eidos.json", "engine-update")
                put(other, "two.eidos.json", "testing")
                put(dev, "engine.eidos.json", "engine-update")
                put(dev, "wrong.eidos.json", "testing")
                (folder / "broken.eidos.json").write_text("not json", encoding="utf8")
                visible, unavailable, total = reader.inbox_catalog(first)
                self.assertEqual(list(visible), ["inbox/one.eidos.json"])
                self.assertEqual((unavailable, total), (1, 1))
                visible, _, _ = reader.inbox_catalog(first, include_product=True)
                self.assertEqual(list(visible), ["inbox/one.eidos.json", "product/engine.eidos.json"])
                visible, _, _ = reader.inbox_catalog(second)
                self.assertEqual(list(visible), ["inbox/two.eidos.json"])
                (folder / "one.eidos.json").unlink()
                self.assertEqual(reader.inbox_catalog(first)[0], {})

    def test_local_inbox_preserves_existing_inboxes_and_dev_scope(self):
        from tools.eidos.history import working_delivery
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            with patch.dict(os.environ, {"LOCALAPPDATA": str(base / "local")}):
                first, second = base / "first", base / "second"
                first.mkdir()
                second.mkdir()
                legacy = reader.prepare_inbox(first)
                (legacy / "same.eidos.json").write_text('{"category":"testing"}', encoding="utf8")
                (first / ".eidos-packages").mkdir()
                local = reader.prepare_inbox(first)
                product = reader.prepare_inbox(first, product=True)
                self.assertEqual(local, first / ".eidos-packages" / "projects")
                self.assertEqual(product, first / ".eidos-packages" / "product")
                (local / "same.eidos.json").write_text('{"category":"testing"}', encoding="utf8")
                (product / "engine.eidos.json").write_text('{"category":"engine-update"}', encoding="utf8")
                visible, unavailable, total = reader.inbox_catalog(first)
                self.assertEqual(set(visible), {"inbox/same.eidos.json", "inbox/legacy/same.eidos.json"})
                self.assertEqual((unavailable, total), (0, 2))
                self.assertIn("product/engine.eidos.json", reader.inbox_catalog(first, include_product=True)[0])
                self.assertEqual(reader.inbox_catalog(second)[0], {})
                self.assertTrue(working_delivery(first, local / "same.eidos.json"))
                self.assertTrue(working_delivery(first, legacy / "same.eidos.json"))
                self.assertTrue(working_delivery(first, product / "engine.eidos.json", product=True))
                self.assertFalse(working_delivery(second, local / "same.eidos.json"))
                self.assertFalse(working_delivery(first, product / "engine.eidos.json"))

    def test_external_inbox_keeps_verified_archive_and_delivery_metrics(self):
        case = ApplyTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        with patch.dict(os.environ, {"LOCALAPPDATA": str(case.local)}):
            folder = reader.prepare_inbox(case.root)
            path = folder / case.path.name
            case.path.rename(path)
            case.path = path
            self.assertEqual(reader.inbox_catalog(case.root)[0]["inbox/" + path.name], path)
            case.apply_in_process(0, "APPLIED")
            _, manifest = case.journal()
            self.assertEqual(manifest["archive_status"], "COMPLETED")
            self.assertEqual(Path(manifest["archive_path"]).read_bytes(), case.raw)
            self.assertEqual(path.read_bytes(), case.raw)
            self.assertEqual(case.read_metrics("SELECT package_bytes FROM delivery_metrics"), [(len(case.raw),)])
            case.apply_in_process(0, "ALREADY APPLIED")
            self.assertEqual(case.read_metrics("SELECT package_bytes FROM delivery_metrics"), [(len(case.raw),)])


if __name__ == "__main__":
    unittest.main()
