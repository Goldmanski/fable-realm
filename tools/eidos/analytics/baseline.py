"""Render the legacy update script as bytes without executing its contents."""
from pathlib import Path
import stat

from ..planner import digest, read_current
from ..repository import inspect

METHOD = "legacy-template-v1"
TEMPLATE_SHA256 = "e6540987315360e5953376c2affb7462757ae323184b73b2c24e9e2a30e8d944"


def verified_backup(directory, relative, expected):
    path = directory
    parts = Path(relative + ".bak").parts
    for part in parts[:-1]:
        path = path / part
        metadata = inspect(path)
        if metadata is None or not stat.S_ISDIR(metadata.st_mode):
            raise ValueError("Missing or invalid backup directory.")
    path = path / parts[-1]
    metadata = inspect(path)
    if metadata is None or not stat.S_ISREG(metadata.st_mode):
        raise ValueError("Missing or invalid backup file.")
    raw = read_current(path)
    if raw is None or digest(raw) != expected:
        raise ValueError("Backup SHA-256 no longer matches the original package.")
    return raw


def assignment(name, data):
    lines = [name + " = {\n"]
    for key, value in data.items():
        lines.append(f"    {key!r}: {value!r},\n")
    lines.append("}\n")
    return "".join(lines)


def render(directory, package):
    template = Path(__file__).with_name("legacy_template_v1.txt").read_bytes()
    if digest(template) != TEMPLATE_SHA256:
        raise ValueError("Invalid frozen legacy template.")
    text = template.decode("utf-8")
    hashes = {}
    edits = {}
    adds = {}
    for target in package["files"]:
        path = target["path"]
        if "create" in target:
            adds[path] = target["create"]
        else:
            hashes[path] = (target["before"], target["after"])
            before = verified_backup(directory, path, target["before"])
            newline = "\r\n" if b"\r\n" in before else "\n"
            changes = [(item["old"], item["new"]) for item in target["replace"]]
            edits[path] = (newline, changes)
    fields = assignment("HASHES", hashes) + assignment("EDITS", edits) + assignment("ADDS", adds)
    start = text.index("HASHES = {}")
    end = text.index("def digest")
    return (text[:start] + fields + "\n\n" + text[end:]).encode("utf-8")
