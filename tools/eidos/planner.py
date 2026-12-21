"""Compute and validate proposed files in memory."""
from dataclasses import dataclass
import hashlib
import json
import tomllib
from pathlib import Path

from .package import MAX_FILE_BYTES, reject_constant, unique_object
from .repository import qualify


@dataclass(frozen=True)
class FileCheck:
    path: str
    status: str
    details: str
    before: bytes | None = None
    after: bytes | None = None


def file_format(raw):
    bom = "BOM" if raw.startswith(b"\xef\xbb\xbf") else "no BOM"
    remaining = raw.replace(b"\r\n", b"")
    if b"\r" in remaining or b"\r\n" in raw and b"\n" in remaining:
        endings = "mixed or bare CR"
    elif b"\r\n" in raw:
        endings = "CRLF"
    elif b"\n" in raw:
        endings = "LF"
    else:
        endings = "no line breaks"
    return f"UTF-8, {bom}, {endings}, {len(raw)} bytes"


def checked_format(current, result):
    if current is None or current == result:
        return file_format(result)
    return f"{file_format(current)} -> {file_format(result)}"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def validate(raw, relative):
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError("Result exceeds the file byte limit.")
    contents = raw.decode("utf-8-sig")
    suffix = Path(relative).suffix
    if suffix == ".py":
        try:
            compile(raw, relative, "exec", dont_inherit=True)
        except SyntaxError as error:
            raise ValueError(f"Python syntax at line {error.lineno}: {error.msg}.") from None
        return "PASS Python syntax"
    if suffix == ".json":
        json.loads(contents, object_pairs_hook=unique_object, parse_constant=reject_constant)
        return "PASS JSON syntax"
    if suffix == ".toml":
        tomllib.loads(contents)
        return "PASS TOML syntax"
    return "PASS UTF-8 | SKIPPED file syntax (text checks only)"


def read_current(path):
    try:
        with path.open("rb") as stream:
            raw = stream.read(MAX_FILE_BYTES + 1)
    except FileNotFoundError:
        return None
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError("Source exceeds the file byte limit.")
    return raw


def replaced(raw, edits):
    raw.decode("utf-8-sig")
    stripped = raw.replace(b"\r\n", b"")
    if b"\r" in stripped or b"\r\n" in raw and b"\n" in stripped:
        raise ValueError("Unsupported mixed line endings.")
    newline = b"\r\n" if b"\r\n" in raw else b"\n"
    for index, edit in enumerate(edits, 1):
        old = edit["old"].encode("utf-8").replace(b"\n", newline)
        new = edit["new"].encode("utf-8").replace(b"\n", newline)
        position = raw.find(old)
        if position < 0 or raw.find(old, position + 1) >= 0:
            raise ValueError(f"Replacement {index} requires exactly one match.")
        if len(raw) - len(old) + len(new) > MAX_FILE_BYTES:
            raise ValueError("Result exceeds the file byte limit.")
        raw = raw[:position] + new + raw[position + len(old):]
    return raw


def check_target(root, target):
    relative = target["path"]
    current = read_current(qualify(root, relative))
    if "create" in target:
        result = target["create"].encode("utf-8")
        if current is not None and current != result:
            return FileCheck(relative, "CONFLICT", "Create target already has different bytes.")
        status = "READY" if current is None else "ALREADY APPLIED"
        details = f"PASS create state | {validate(result, relative)} | {file_format(result)}"
        return FileCheck(relative, status, details, after=result if status == "READY" else None)
    if current is None:
        return FileCheck(relative, "CONFLICT", "Expected source is missing.")
    state = digest(current)
    if state == target["after"]:
        details = f"PASS result SHA-256 | {validate(current, relative)} | {file_format(current)}"
        return FileCheck(relative, "ALREADY APPLIED", details)
    if state != target["before"]:
        return FileCheck(relative, "CONFLICT", "Source matches neither declared SHA-256.")
    edits = target["replace"]
    result = replaced(current, edits)
    if digest(result) != target["after"]:
        raise ValueError("Result SHA-256 mismatch.")
    details = (
        f"PASS source and result SHA-256 | PASS {len(edits)}/{len(edits)} replacements | "
        f"{validate(result, relative)} | {checked_format(current, result)}"
    )
    return FileCheck(relative, "READY", details, before=current, after=result)


def plan(root, files):
    seen = set()
    for target in files:
        relative = target["path"]
        identity = relative.casefold()
        if identity in seen:
            raise ValueError(f"Duplicate target {relative!r}.")
        seen.add(identity)
        try:
            qualify(root, relative)
        except (ValueError, OSError) as error:
            raise ValueError(f"{relative!r}: {error}.") from None

    rows = []
    for target in files:
        try:
            rows.append(check_target(root, target))
        except (ValueError, OSError, RecursionError) as error:
            rows.append(FileCheck(target["path"], "ERROR", str(error)))
    statuses = {row.status for row in rows}
    if "ERROR" in statuses:
        return "ERROR", rows
    if "CONFLICT" in statuses:
        return "CONFLICT", rows
    if len(statuses) > 1:
        return "CONFLICT / PARTIAL_STATE", rows
    return statuses.pop(), rows
