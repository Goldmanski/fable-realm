"""Compile change drafts to strict v1 packages against a local snapshot."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .package import (
    MAX_FILES, MAX_PACKAGE_BYTES, METADATA, SHA256, exact_fields, parse_package,
    reject_constant, unique_object, valid_text,
)
from .planner import digest, plan, read_current, replaced
from .repository import filesystem_path, qualify


def encode_document(value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if len(raw) > MAX_PACKAGE_BYTES:
        raise ValueError("Document exceeds the byte limit.")
    return raw


def decode_document(raw):
    if len(raw) > MAX_PACKAGE_BYTES:
        raise ValueError("Document exceeds the byte limit.")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=reject_constant)


def source_digest(root, relative):
    current = read_current(qualify(root, relative))
    if current is None:
        raise ValueError(f"{relative!r}: Expected source is missing.")
    return digest(current)


def snapshot_sources(root: Path, paths: list[str]) -> bytes:
    """Capture selected source digests locally before sharing the source files."""
    if not len(paths) <= MAX_FILES:
        raise ValueError("Invalid snapshot path count.")
    entries = {}
    seen = set()
    for relative in paths:
        identity = valid_text(relative).casefold()
        if identity in seen:
            raise ValueError(f"Duplicate snapshot path {relative!r}.")
        seen.add(identity)
        entries[relative] = source_digest(root, relative)
    return encode_document({"format": 1, "sources": entries})


def build_package(root: Path, draft_raw: bytes, snapshot_raw: bytes) -> bytes:
    """Return checked strict v1 bytes. Callers choose a trusted root and snapshot."""
    snapshot = decode_document(snapshot_raw)
    exact_fields(snapshot, {"format", "sources"})
    sources = snapshot["sources"]
    if (type(snapshot["format"]) is not int or snapshot["format"] != 1
            or not isinstance(sources, dict) or not len(sources) <= MAX_FILES):
        raise ValueError("Invalid snapshot.")
    for value in sources.values():
        if not SHA256.fullmatch(valid_text(value)):
            raise ValueError("Invalid SHA-256 in snapshot.")

    draft = decode_document(draft_raw)
    exact_fields(draft, METADATA | {"files"})
    files = draft["files"]
    if not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES:
        raise ValueError("Invalid draft target count.")
    for target in files:
        if isinstance(target, dict) and "create" in target:
            exact_fields(target, {"path", "create"})
        else:
            exact_fields(target, {"path", "replace"})
            # Distinct placeholders let the existing parser validate edits first.
            target["before"] = "0" * 64
            target["after"] = "1" * 64
    package = parse_package(encode_document({"format": 1, "min_engine": "1.0.0", **draft}))

    for target in package["files"]:
        relative = target["path"]
        if "replace" not in target:
            continue
        if relative not in sources:
            raise ValueError(f"{relative!r}: Source is absent from the trusted snapshot.")
        try:
            current = read_current(qualify(root, relative))
            if current is None or digest(current) != sources[relative].lower():
                raise ValueError("Source differs from the trusted snapshot.")
            target["before"] = digest(current)
            target["after"] = digest(replaced(current, target["replace"]))
            if target["before"] == target["after"]:
                raise ValueError("Replacement produces no changes.")
        except (ValueError, OSError) as error:
            raise ValueError(f"{relative!r}: {error}") from None

    raw = encode_document(package)
    status, rows = plan(root, parse_package(raw)["files"])
    if status != "READY":
        details = "; ".join(f"{row.path}: {row.details}" for row in rows if row.status != "READY")
        raise ValueError(f"{status}. {details}")
    return raw


def write_new(path: Path, raw: bytes) -> None:
    """Publish complete bytes without overwriting an existing destination."""
    path = filesystem_path(path.absolute())
    temp = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=".eidos-build-", delete=False) as stream:
            temp = Path(stream.name)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
