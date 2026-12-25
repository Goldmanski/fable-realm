"""Build a local inventory of Fable Realm sources and Python definitions."""
import argparse
import ast
import json
import stat
import subprocess
from collections import Counter
from pathlib import Path, PureWindowsPath

from .repository import filesystem_path, inspect, workspace_root

ROOT_FILES = (
    "AGENTS.md", "AGENTS_INSTANT.md", "ARCHITECTURE.md", "MANUAL_TESTS.md",
    "main.py", "app.py", "eidos.py", "requirements.txt", "start_the_aion_local_dev.py",
)
SOURCE_SCOPES = ("src/fable_realm", "docs", "tests", "tools/eidos")
SOURCE_SUFFIXES = {
    ".py", ".md", ".txt", ".json", ".html", ".css", ".js", ".svg", ".sql", ".ipynb",
}
EXCLUDED_SEGMENTS = {"env", "venv", "node_modules", "__pycache__", "credentials"}
MAX_PYTHON_BYTES = 1_000_000


def git_output(root, *arguments):
    result = subprocess.run(
        ["git", "-C", str(root), *arguments], capture_output=True, check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode or result.stderr:
        raise ValueError(f"Git {arguments[0]} failed or issued a warning. Check Git and ignore-file access.")
    return result.stdout


def candidate_paths(root):
    if git_output(root, "rev-parse", "--show-prefix").strip():
        raise ValueError("Run Project Index from the root of the Fable Realm Git repository.")
    output = git_output(
        root, "ls-files", "-z", "--cached", "--others", "--exclude-standard",
        "--", *ROOT_FILES, *SOURCE_SCOPES,
    )
    return sorted({name.decode("utf-8", errors="surrogateescape") for name in output.split(b"\0") if name})


def allowed_path(relative):
    if relative not in ROOT_FILES and not any(
        relative.startswith(scope + "/") for scope in SOURCE_SCOPES
    ):
        return False

    for part in relative.split("/"):
        name = part.casefold()
        if (
            not part
            or name.startswith(".")
            or name.endswith((".", " "))
            or any(character in part for character in "\\:\r\n")
            or PureWindowsPath(part).is_reserved()
            or "secret" in name
            or name in EXCLUDED_SEGMENTS
            or Path(name).stem == "credentials"
        ):
            return False
    return Path(relative).suffix.casefold() in SOURCE_SUFFIXES


def source_file(root, relative):
    path = filesystem_path(root)
    parts = relative.split("/")
    for index, part in enumerate(parts):
        path = path / part
        info = inspect(path)
        if info is None:
            return None
        if index < len(parts) - 1 and not stat.S_ISDIR(info.st_mode):
            return None
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        return None
    return path, info.st_size


def file_kind(relative):
    suffix = Path(relative).suffix.casefold()
    if relative in {"AGENTS.md", "AGENTS_INSTANT.md"}:
        return "instructions"
    if relative.startswith("tests/"):
        return "test_fixture" if "/fixtures/" in relative else "test"
    if relative.startswith("docs/") or suffix == ".md":
        return "documentation"
    if suffix in {".html", ".css", ".js", ".svg"}:
        return "frontend"
    if suffix == ".py":
        return "python"
    return "data"


class PythonDefinitions(ast.NodeVisitor):
    def __init__(self):
        self.scope = []
        self.symbols = []

    def record(self, node, kind):
        self.scope.append(node.name)
        self.symbols.append({
            "name": ".".join(self.scope), "kind": kind, "line": node.lineno,
        })
        self.generic_visit(node)
        self.scope.pop()

    def visit_ClassDef(self, node):
        self.record(node, "class")

    def visit_FunctionDef(self, node):
        self.record(node, "function")

    def visit_AsyncFunctionDef(self, node):
        self.record(node, "async_function")


def add_python_symbols(entry, path):
    if entry["size_bytes"] > MAX_PYTHON_BYTES:
        entry["symbols_status"] = "size_limit"
        return
    try:
        with path.open("rb") as source:
            data = source.read(MAX_PYTHON_BYTES + 1)
        if len(data) > MAX_PYTHON_BYTES:
            entry["symbols_status"] = "size_limit"
            return
        tree = ast.parse(data)
        definitions = PythonDefinitions()
        definitions.visit(tree)
    except OSError:
        entry["symbols_status"] = "unreadable"
    except (SyntaxError, ValueError, RecursionError):
        entry["symbols_status"] = "parse_error"
    else:
        entry["symbols_status"] = "ok"
        entry["symbols"] = definitions.symbols


def build_index(start=None):
    """Return a fresh inventory from the working tree."""
    root = workspace_root(start)
    files = []
    skipped = Counter()
    for relative in candidate_paths(root):
        if not allowed_path(relative):
            skipped["excluded_path_or_type"] += 1
            continue
        try:
            source = source_file(root, relative)
        except (OSError, ValueError):
            source = None
        if source is None:
            skipped["missing_or_unsafe"] += 1
            continue
        path, size = source
        entry = {"path": relative, "kind": file_kind(relative), "size_bytes": size}
        if path.suffix.casefold() == ".py":
            add_python_symbols(entry, path)
        files.append(entry)

    return {
        "version": 1,
        "summary": {
            "files": len(files),
            "by_kind": dict(sorted(Counter(entry["kind"] for entry in files).items())),
            "python_symbols": sum(len(entry.get("symbols", [])) for entry in files),
            "python_status": dict(sorted(Counter(
                entry["symbols_status"] for entry in files if "symbols_status" in entry
            ).items())),
            "skipped": dict(sorted(skipped.items())),
        },
        "files": files,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true", help="Print statistics only.")
    args = parser.parse_args()
    try:
        index = build_index()
    except (OSError, ValueError) as error:
        parser.exit(2, f"Project Index: {error}\n")
    print(json.dumps(index["summary"] if args.summary else index, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

