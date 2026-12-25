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


def require_project_path(path):
    """Project packages never target installed EIDOS or its private storage."""
    path = logical_path(Path(path)).resolve(strict=False)
    local = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    if not local.is_absolute():
        raise ValueError("LOCALAPPDATA must be an absolute path.")
    protected = [local / "Programs/EIDOS ENGINE", local / "EIDOS", local / "FableRealm"]
    own_root = Path(__file__).resolve().parents[2]
    if (own_root / "eidos_engine/__main__.py").is_file():
        protected.append(own_root)
    for directory in protected:
        if path.is_relative_to(directory.resolve(strict=False)):
            raise ValueError("EIDOS installation and private data are not project package targets.")
    # Other standalone copies are also not project workspaces, even under Git.
    for directory in (path, *path.parents):
        if (directory / "eidos_engine/__main__.py").is_file() and (directory / "distribution-manifest.json").is_file():
            raise ValueError("Standalone EIDOS installations are not project package targets.")
    return path


def workspace_root(start=None):
    root = (Path.cwd() if start is None else Path(start)).resolve(strict=True)
    require_project_path(root)
    for path, predicate in (
        (root / "main.py", stat.S_ISREG),
        (root / "src", stat.S_ISDIR),
        (root / "src/fable_realm", stat.S_ISDIR),
    ):
        info = inspect(path)
        if info is None or not predicate(info.st_mode):
            raise ValueError("Run check from the Fable Realm repository root.")
    return root


from contextlib import contextmanager
from contextvars import ContextVar

# Additional projects are available only inside the locally selected workbench
# scope, never to the existing HTTP server or ordinary Fable Realm CLI.
_portable = ContextVar("eidos_portable_scope", default=None)


def portable_path(relative):
    if not isinstance(relative, str) or not relative or len(relative) > 240:
        raise ValueError("Invalid source path.")
    parts = relative.split("/")
    blocked = ("secret", "credential", "password", "token", "api_key", "private_key")
    if any(not SEGMENT.fullmatch(part) or part.endswith(".")
           or PureWindowsPath(part).is_reserved()
           or any(word in part.casefold() for word in blocked)
           or Path(part).stem.casefold() in {"venv", "env", "node_modules", "__pycache__", "auth", "tools"}
           for part in parts):
        raise ValueError("Excluded portable source.")
    if relative.casefold().startswith("tests/eidos/"):
        raise ValueError("Engine tests are protected.")
    if Path(relative).suffix.casefold() not in {".py", ".md", ".txt", ".json", ".html", ".css", ".js", ".sql"}:
        raise ValueError("Unsupported portable file type.")
    return relative


def portable_active(root):
    scope = _portable.get()
    return scope is not None and Path(root) == scope[0]


@contextmanager
def portable_scope(root, paths):
    root = Path(root)
    if not root.is_absolute():
        raise ValueError("Expected an absolute project root.")
    paths = frozenset(portable_path(path) for path in paths)
    if not 1 <= len(paths) <= 32:
        raise ValueError("Select 1–32 project files.")
    token = _portable.set((root, paths))
    try:
        yield
    finally:
        _portable.reset(token)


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
    scope = _portable.get()
    if scope is not None:
        if Path(root) != scope[0] or relative not in scope[1]:
            raise ValueError("Target outside selected portable sources.")
    elif relative not in ROOT_FILES and (
        not relative.startswith(SOURCE_ROOTS)
        or Path(relative).suffix not in EXTENSIONS
        or relative.startswith("tests/eidos/") and not relative.startswith("tests/eidos/fixtures/")
    ):
        raise ValueError("Target lies outside allowed project sources.")
    require_project_path(Path(root).joinpath(*parts))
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
