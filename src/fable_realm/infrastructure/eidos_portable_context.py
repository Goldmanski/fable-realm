"""Recommend tracked local project sources without sharing or executing them."""
import ast
from importlib.util import resolve_name
from pathlib import PurePosixPath
import subprocess

from tools.eidos import portable
from tools.eidos.context_resolver import mentioned_files, task_terms, terms
from tools.eidos.planner import read_current
from tools.eidos.repository import portable_path, portable_scope, qualify, inspect


MAX_PROPOSED = 12
MAX_TRACKED = 20_000
AUTO_SUFFIXES = {".py", ".js", ".css", ".html", ".md", ".sql"}
INSTRUCTIONS = ("AGENTS_INSTANT.md", "AGENTS.md", "README.md")
SKIP = {"backup", "backups", "vendor", "dist", "build", "generated", "data", "datasets"}


def tracked_sources(root):
    try:
        job = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached"],
                             capture_output=True, timeout=10,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.SubprocessError as error:
        raise ValueError("Git inventory failed.") from error
    if job.returncode or job.stderr:
        raise ValueError("Git inventory failed or issued a warning.")
    raw = job.stdout.split(b"\0")
    if len(raw) > MAX_TRACKED + 1:
        raise ValueError("Project inventory is too large; select sources manually.")
    paths = []
    for value in raw:
        if not value:
            continue
        try:
            path = portable_path(value.decode("utf-8"))
        except (ValueError, UnicodeError):
            continue
        p = PurePosixPath(path)
        if p.suffix.casefold() in AUTO_SUFFIXES and not any(part.casefold() in SKIP for part in p.parts):
            paths.append(path)
    return sorted(set(paths))


def modules(paths):
    result = {}
    for path in paths:
        p = PurePosixPath(path)
        if p.suffix != ".py":
            continue
        parts = p.with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        for name in { ".".join(parts), ".".join(parts[1:]) if parts and parts[0] == "src" else "" } - {""}:
            result.setdefault(name, set()).add(path)
    return result


def direct_imports(root, path, index):
    if not path.endswith(".py"):
        return set()
    try:
        with portable_scope(root, [path]):
            raw = read_current(qualify(root, path))
        if raw is None:
            return set()
        tree = ast.parse(raw)
    except (ValueError, OSError, SyntaxError, RecursionError):
        return set()
    parts = PurePosixPath(path).parts[:-1]
    if parts and parts[0] == "src":
        parts = parts[1:]
    package = ".".join(parts)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            try:
                base = resolve_name("." * node.level + (node.module or ""), package) if node.level else node.module
            except (ImportError, ValueError):
                continue
            if base:
                names.add(base)
                names.update(base + "." + alias.name for alias in node.names)
    return {next(iter(index[name])) for name in names if name in index and len(index[name]) == 1}


def propose(root, task):
    root = portable.project_root(root)
    if not isinstance(task, str) or not task.strip() or len(task) > 4000:
        raise ValueError("Enter a task of 1–4000 characters.")
    paths = tracked_sources(root)
    named = mentioned_files(paths, task)
    query = task_terms(task)
    ranked = []
    for path in paths:
        if path in INSTRUCTIONS:
            continue
        item = PurePosixPath(path)
        filename = query & terms(item.stem)
        location = query & terms(str(item.parent))
        score = 100 * (path in named) + 10 * len(filename) + len(location)
        if score:
            ranked.append((-score, path))
    ranked.sort()
    result = []
    total = 0

    def add(path, reason):
        nonlocal total
        if len(result) >= MAX_PROPOSED or any(row["path"] == path for row in result):
            return False
        try:
            with portable_scope(root, [path]):
                meta = inspect(qualify(root, path))
            if meta is None or total + meta.st_size > portable.MAX_CONTEXT:
                return False
        except (ValueError, OSError):
            return False
        result.append({"path": path, "size_bytes": meta.st_size, "reason": reason})
        total += meta.st_size
        return True

    anchors = []
    for _, path in ranked[:60]:
        if add(path, "named file" if path in named else "task match"):
            anchors.append(path)
        if len(anchors) >= 5:
            break
    if not anchors:
        return []
    for path in INSTRUCTIONS:
        if path in paths:
            add(path, "project instructions")
    index = modules(paths)
    for path in anchors:
        for target in sorted(direct_imports(root, path, index)):
            add(target, "local Python import")
        stem = PurePosixPath(path).stem
        for test in paths:
            if PurePosixPath(test).stem == "test_" + stem:
                add(test, "matching test")
    return result
