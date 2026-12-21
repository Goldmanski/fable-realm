"""Exercise the CLI in an isolated workspace with no external services."""
import copy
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
JOURNEY_PACKAGE = PROJECT / "docs/eidos/examples/journey_hover.eidos.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


class PreflightTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        shutil.copyfile(PROJECT / "eidos.py", self.root / "eidos.py")
        shutil.copytree(PROJECT / "tools", self.root / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        (self.root / "main.py").touch()
        (self.root / "src/fable_realm").mkdir(parents=True)
        self.file = self.root / "src/fable_realm/sample.py"
        self.package = json.loads(JOURNEY_PACKAGE.read_text(encoding="utf-8"))
        self.package["files"] = [{
            "path": "src/fable_realm/sample.py",
            "before": digest(b"\xef\xbb\xbfvalue = 1\r\n"),
            "after": digest(b"\xef\xbb\xbfvalue = 2\r\n"),
            "replace": [{"old": "value = 1\n", "new": "value = 2\n"}],
        }]
        self.file.write_bytes(b"\xef\xbb\xbfvalue = 1\r\n")

    def snapshot(self):
        state = {}
        for path in self.root.rglob("*"):
            state[path.relative_to(self.root)] = path.read_bytes() if path.is_file() else None
        return state

    def execute(self, args, code, result):
        before = self.snapshot()
        environment = dict(os.environ, LOCALAPPDATA=str(self.root / "local-data"), PYTHONIOENCODING="utf-8")
        process = subprocess.run(
            [sys.executable, "eidos.py", *args], cwd=self.root, env=environment,
            capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(process.returncode, code, process.stdout + process.stderr)
        self.assertIn(result, process.stdout)
        self.assertEqual(before, self.snapshot())
        return process.stdout

    def check(self, code, status, raw=None, mode="check"):
        (self.root / "package.json").write_text(
            json.dumps(self.package) if raw is None else raw, encoding="utf-8",
        )
        return self.execute([mode, "package.json"], code, f"RESULT: {status}")

    def test_version(self):
        self.execute(["version"], 0, "EIDOS ENGINE 1.0.0")

    def test_replace_bom_crlf_and_idempotency(self):
        self.assertIn("PASS Python syntax", self.check(0, "READY"))
        self.file.write_bytes(b"\xef\xbb\xbfvalue = 2\r\n")
        self.check(0, "ALREADY APPLIED")

    def test_preview_multifile(self):
        before = b"\xef\xbb\xbfvalue = 1\r\n"
        self.package["files"][0]["before"] = digest(before)
        extra = self.root / "src/fable_realm/label.txt"
        extra.write_bytes("Zażółć".encode())
        self.package["files"] += [
            {
                "path": "src/fable_realm/label.txt",
                "before": digest("Zażółć".encode()),
                "after": digest("Gęślą".encode()),
                "replace": [{"old": "Zażółć", "new": "Gęślą"}],
            },
            {"path": "src/fable_realm/new.json", "create": '{ "new": true }\n'},
            {"path": "src/fable_realm/empty.txt", "create": ""},
        ]
        check = self.check(0, "READY")
        preview = self.check(0, "READY", mode="preview")
        self.assertEqual(check.split("Validation")[1].split("Files written")[0],
                         preview.split("Validation")[1].split("Diff")[0].rstrip() + "\n")
        for text in (
            "MODIFY src/fable_realm/sample.py", "--- a/src/fable_realm/sample.py",
            "-value = 1", "+value = 2", "UTF-8, BOM, CRLF",
            "-Zażółć", "+Gęślą", r"\ No newline at end of file",
            "CREATE src/fable_realm/new.json", "--- /dev/null", '+{ "new": true }',
            "PASS JSON syntax", "UTF-8, no BOM, LF", "CREATE src/fable_realm/empty.txt",
            "No textual hunks", "Ready to modify: 2 | Ready to create: 2",
        ):
            self.assertIn(text, preview)

        (self.root / "src/fable_realm/empty.txt").write_bytes(b"author")
        rejected = self.check(3, "CONFLICT", mode="preview")
        self.assertIn("Preview unavailable", rejected)
        self.assertNotIn("--- a/", rejected)

    def test_preview_invalid_python(self):
        self.package["files"].append({"path": "src/fable_realm/broken.py", "create": "if :\n"})
        preview = self.check(2, "ERROR", mode="preview")
        self.assertIn("Python syntax", preview)
        self.assertNotIn("--- a/", preview)

    def test_create_and_last_target_conflict(self):
        rel = "src/fable_realm/new.py"
        self.package["files"].append({"path": rel, "create": "pass\n"})
        self.check(0, "READY")
        (self.root / rel).write_bytes(b"print(1)\n")
        self.check(3, "CONFLICT")
        (self.root / rel).write_bytes(b"pass\n")
        self.check(3, "CONFLICT / PARTIAL_STATE")

    def test_reject_syntax_and_wrong_result(self):
        self.package["files"][0]["after"] = "0" * 64
        self.assertIn("Result SHA-256 mismatch", self.check(2, "ERROR"))
        self.package["files"][0]["replace"][0]["new"] = "value =\n"
        self.package["files"][0]["after"] = digest(b"\xef\xbb\xbfvalue =\r\n")
        self.assertIn("Python syntax", self.check(2, "ERROR"))

    def test_paths_and_missing_parent(self):
        for relative in (
            ".streamlit/secrets.toml", "src/fable_realm/../main.py", "src/FABLE_REALM/sample.py",
            "src/fable_realm/missing/file.py", "src/fable_realm/CON.txt", "C:/file.py",
            "//host/share/file.py", "src/fable_realm/file.py:stream", "eidos.py",
        ):
            with self.subTest(relative=relative):
                self.package["files"] = [{"path": relative, "create": ""}]
                self.check(2, "ERROR")

    def test_hard_link_and_duplicate_target(self):
        entry = self.package["files"][0]
        self.package["files"].append(copy.deepcopy(entry))
        self.assertIn("Duplicate target", self.check(2, "ERROR"))
        self.package["files"].pop()
        os.link(self.file, self.file.with_name("other.py"))
        self.check(2, "ERROR")

    def test_invalid_packages(self):
        for raw in ('{"format":1,"format":1}', '{"format":NaN}', '{'):
            self.check(2, "ERROR", raw)
        self.package["min_engine"] = "999.0.0"
        self.check(2, "ERROR")

    def test_overlap(self):
        self.file.write_bytes(b"aaa")
        self.package["files"][0].update(
            before=digest(b"aaa"), after=digest(b"ba"), replace=[{"old": "aa", "new": "b"}],
        )
        self.assertIn("exactly one match", self.check(2, "ERROR"))

    def test_limits(self):
        size = 2 * 1024 * 1024
        raw = json.dumps(self.package)
        padded = raw + " " * (size - len(raw))
        self.check(0, "READY", padded)
        self.check(2, "ERROR", padded + " ")
        self.package["files"] = [
            {"path": f"src/fable_realm/new_{index}.txt", "create": ""}
            for index in range(32)
        ]
        self.check(0, "READY")
        self.package["files"].append({"path": "src/fable_realm/too_many.txt", "create": ""})
        self.check(2, "ERROR")
        before = b"a"
        self.file.write_bytes(before)
        self.package["files"] = [{
            "path": "src/fable_realm/sample.py",
            "before": digest(before),
            "after": digest(b"b"),
            "replace": [{"old": "a", "new": "c"}, {"old": "c", "new": "a"}] * 127
                       + [{"old": "a", "new": "c"}, {"old": "c", "new": "b"}],
        }]
        self.check(0, "READY")
        self.package["files"].append({"path": "src/fable_realm/extra.txt", "create": ""})
        self.assertIn("operation limit", self.check(2, "ERROR"))
        self.package["files"].pop()
        entry = self.package["files"][0]
        before = b"# " + b"x" * (size - 3) + b"\n"
        self.file.write_bytes(before)
        entry.update(
            before=digest(before), after=digest(b"# y" + before[3:]),
            replace=[{"old": "# x", "new": "# y"}],
        )
        self.check(0, "READY")
        entry["replace"][0]["new"] = "# yy"
        self.assertIn("Result exceeds", self.check(2, "ERROR"))
        self.file.write_bytes(before + b"\n")
        self.assertIn("Source exceeds", self.check(2, "ERROR"))

    @unittest.skipUnless(os.environ.get("EIDOS_JOURNEY_BASELINE"), "Set EIDOS_JOURNEY_BASELINE to the archived .bak.")
    def test_journey_hover(self):
        self.package = json.loads(JOURNEY_PACKAGE.read_text(encoding="utf-8"))
        entry = self.package["files"][0]
        path = self.root / entry["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        before = Path(os.environ["EIDOS_JOURNEY_BASELINE"]).read_bytes()
        self.assertEqual(len(before), 78515)
        self.assertEqual(digest(before), entry["before"])
        path.write_bytes(before)
        self.assertIn("5/5 replacements", self.check(0, "READY"))
        preview = self.check(0, "READY", mode="preview")
        self.assertIn(f"--- a/{entry['path']}", preview)
        self.assertIn("-            max-height: 0;", preview)
        self.assertIn("+            margin-top: 2px;", preview)
        expected = before
        for edit in entry["replace"]:
            old, new = (edit[key].replace("\n", "\r\n").encode() for key in ("old", "new"))
            expected = expected.replace(old, new, 1)
        self.assertEqual(len(expected), 78387)
        self.assertEqual(digest(expected), entry["after"])
        path.write_bytes(expected)
        self.check(0, "ALREADY APPLIED")
        preview = self.check(0, "ALREADY APPLIED", mode="preview")
        self.assertIn("No changes to preview", preview)
        self.assertNotIn("--- a/", preview)
        path.write_bytes(b"!" + before)
        self.check(3, "CONFLICT")
        path.write_bytes(before)
        entry["after"] = "0" * 64
        self.check(2, "ERROR")


if __name__ == "__main__":
    unittest.main()
