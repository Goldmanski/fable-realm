"""Isolated static quality checks; never execute package source."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.eidos.planner import FileCheck
from src.fable_realm.infrastructure import eidos_quality as quality


def row(path, before, after):
    return FileCheck(path, "READY", "", before, after)


class QualityTest(unittest.TestCase):
    def test_valid_package_and_suggested_test_without_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = "src/fable_realm/sample.py"
            test = "tests/test_sample.py"
            proposed = b"from .helper import value\nraise RuntimeError('not executed')\n"
            with patch.object(quality, "inventory", return_value=(
                    {path, test}, {path, test, "src/fable_realm/helper.py"})):
                errors, lines = quality.quality_report(root, [row(path, b"x = 1", proposed)])
            self.assertEqual(errors, [])
            self.assertIn("QUALITY · PASS", lines)
            self.assertIn(test, lines)
            self.assertFalse((root / path).exists())

    def test_invalid_json_and_new_missing_import(self):
        path = "src/fable_realm/sample.py"
        with patch.object(quality, "inventory", return_value=({path}, {path})):
            errors, lines = quality.quality_report(Path.cwd(), [
                row(path, b"from .old import x", b"from .old import x\nfrom .new import y"),
                row("src/fable_realm/data.json", None, b'{"name": 1, "name": 2}'),
            ])
        self.assertEqual(len(errors), 2)
        self.assertIn("QUALITY · FAIL", lines)
        self.assertTrue(any("src.fable_realm.new" in line for line in lines))
        self.assertFalse(any("src.fable_realm.old" in line for line in lines))

    def test_unavailable_inventory_is_not_a_pass(self):
        with patch.object(quality, "inventory", side_effect=ValueError("Git unavailable")):
            errors, lines = quality.quality_report(Path.cwd(), [row("main.py", None, b"x = 1")])
        self.assertFalse(errors)
        self.assertIn("QUALITY · WARN", lines)
        self.assertTrue(any("UNVERIFIED" in line for line in lines))


if __name__ == "__main__":
    unittest.main()
