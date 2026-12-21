"""Identify the workspace and qualify every target before reading content."""
import os
import re
import stat
from pathlib import Path, PureWindowsPath

SOURCE_ROOTS = ("src/fable_realm/", "docs/", "tests/")
ROOT_FILES = {"main.py", "ARCHITECTURE.md", "MANUAL_TESTS.md", "AGENTS.md", "AGENTS_INSTANT.md"}
EXTENSIONS = {".py", ".md", ".txt", ".json", ".toml", ".html", ".css", ".js", ".sql"}
SEGMENT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*")


WINDOWS_EXTENDED_PREFIX = "\\\\?\\"


def filesystem_path(path):
    """Use Win32 extended paths for validated absolute paths on local drives."""
    if os.name == "nt" and path.is_absolute() and re.fullmatch(r"[a-zA-Z]:", path.drive):
        # The extended namespace does not normalize names or interpret parent traversal.
        if all(not part.endswith((" ", ".")) and not PureWindowsPath(part).is_reserved()
               for part in path.parts[1:]):
            return Path(WINDOWS_EXTENDED_PREFIX + str(path))
    return path


def logical_path(path):
    """Drop the I/O prefix from drive paths shown or persisted by EIDOS."""
    if os.name == "nt" and re.fullmatch(r"\\\\\?\\[a-zA-Z]:", path.drive):
        return Path(str(path).removeprefix(WINDOWS_EXTENDED_PREFIX))
    return path


def inspect(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("Links and reparse points are excluded.")
    return info


def workspace_root(start=None):
    root = (Path.cwd() if start is None else Path(start)).resolve(strict=True)
    for path, predicate in (
        (root / "main.py", stat.S_ISREG),
        (root / "src", stat.S_ISDIR),
        (root / "src/fable_realm", stat.S_ISDIR),
    ):
        info = inspect(path)
        if info is None or not predicate(info.st_mode):
            raise ValueError("Run check from the Fable Realm repository root.")
    return root


def qualify(root, relative):
    parts = relative.split("/")
    for part in parts:
        name = part.casefold()
        if (
            not SEGMENT.fullmatch(part)
            or part.endswith(".")
            or PureWindowsPath(part).is_reserved()
            or "secret" in name
            or name in {"venv", "env", "node_modules", "__pycache__", "credentials", "auth.toml"}
        ):
            raise ValueError("Target contains an excluded path segment.")
    if relative not in ROOT_FILES and (
        not relative.startswith(SOURCE_ROOTS)
        or Path(relative).suffix not in EXTENSIONS
        or relative.startswith("tests/eidos/") and not relative.startswith("tests/eidos/fixtures/")
    ):
        raise ValueError("Target lies outside allowed project sources.")
    path = filesystem_path(root)
    for index, part in enumerate(parts):
        # Check both exact spelling and ambiguity on case-insensitive filesystems.
        matches = [entry.name for entry in path.iterdir() if entry.name.casefold() == part.casefold()]
        if matches and matches != [part]:
            raise ValueError("Target uses a path alias.")
        path = path / part
        info = inspect(path)
        if index < len(parts) - 1:
            if info is None or not stat.S_ISDIR(info.st_mode):
                raise ValueError("Target parent must be an existing directory.")
        elif info is not None and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
            raise ValueError("Target must be a regular file with one link.")
    return path
