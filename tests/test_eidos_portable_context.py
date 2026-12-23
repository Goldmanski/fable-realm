"""Proposals on an isolated project, no network or data export."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from src.fable_realm.infrastructure import eidos_portable_context as context


class PortableContextTest(unittest.TestCase):
    def test_rank_and_dependencies(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources = {"src/example/button.py":"from .helper import value\n",
                       "src/example/helper.py":"value = 1\n",
                       "tests/test_button.py":"pass\n","AGENTS.md":"rules\n",
                       "unrelated.py":"pass\n","secret_button.py":"not exported\n"}
            for path, body in sources.items():
                target = root/path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text(body,encoding="utf-8")
            with patch.object(context.portable,"project_root",return_value=root), patch.object(
                    context,"tracked_sources",return_value=[p for p in sources if not p.startswith("secret")]):
                rows=context.propose(root,"Fix src/example/button.py")
                names=[row["path"] for row in rows]
                self.assertEqual(names[0],"src/example/button.py")
                self.assertIn("src/example/helper.py",names)
                self.assertIn("tests/test_button.py",names)
                self.assertIn("AGENTS.md",names)
                self.assertNotIn("unrelated.py",names)
                self.assertEqual(context.propose(root,"quuxxyz"),[])

    def test_inventory_excludes_data_and_secrets(self):
        from types import SimpleNamespace
        job=SimpleNamespace(returncode=0,stderr=b"",stdout=b"button.py\0secret_button.py\0data/button.py\0button.json\0.git/config\0")
        with patch.object(context.subprocess,"run",return_value=job):
            self.assertEqual(context.tracked_sources(Path.cwd()),["button.py"])


if __name__=="__main__":
    unittest.main()
