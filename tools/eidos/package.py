"""Read and validate the strict EIDOS package format."""
import json
import os
import re

from . import __version__
from .repository import filesystem_path

MAX_PACKAGE_BYTES = 2 * 1024 * 1024
MAX_FILES = 32
MAX_OPERATIONS = 256
MAX_FILE_BYTES = 2 * 1024 * 1024
METADATA = {"id", "name", "description", "category"}
VERSION = re.compile(r"(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})")
SHA256 = re.compile(r"[0-9a-f]{64}", re.IGNORECASE)


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate JSON key {key!r}.")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"Invalid JSON constant {value}.")


def exact_fields(value, fields):
    if not isinstance(value, dict) or value.keys() != fields:
        raise ValueError(f"Expected fields {', '.join(sorted(fields))}.")


def valid_text(value):
    if not isinstance(value, str):
        raise ValueError("Expected a text value.")
    value.encode("utf-8")
    return value


def read_package_bytes(path):
    path = filesystem_path(path.absolute())
    if not path.is_file():
        raise ValueError("Expected a regular package file.")
    with path.open("rb") as stream:
        identity = os.fstat(stream.fileno())
        raw = stream.read(MAX_PACKAGE_BYTES + 1)
    if len(raw) > MAX_PACKAGE_BYTES:
        raise ValueError("Package exceeds the byte limit.")
    return raw, identity


def read_package(path):
    raw, _ = read_package_bytes(path)
    return parse_package(raw)


def parse_package(raw):
    package = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=reject_constant)
    exact_fields(package, METADATA | {"format", "min_engine", "files"})
    if type(package["format"]) is not int or package["format"] != 1:
        raise ValueError("Unsupported package format.")
    version = VERSION.fullmatch(valid_text(package["min_engine"]))
    if not version or tuple(map(int, version.groups())) > tuple(map(int, __version__.split("."))):
        raise ValueError("Incompatible engine version.")
    for key in METADATA:
        if not valid_text(package[key]).strip():
            raise ValueError(f"Empty {key}.")
    files = package["files"]
    if not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES:
        raise ValueError("Invalid target count.")
    count = 0
    for target in files:
        if isinstance(target, dict) and "create" in target:
            exact_fields(target, {"path", "create"})
            valid_text(target["create"])
            count += 1
        else:
            exact_fields(target, {"path", "before", "after", "replace"})
            before = valid_text(target["before"]).lower()
            after = valid_text(target["after"]).lower()
            if not SHA256.fullmatch(before) or not SHA256.fullmatch(after) or before == after:
                raise ValueError("Expected distinct SHA-256 values.")
            target["before"], target["after"] = before, after
            edits = target["replace"]
            if not isinstance(edits, list) or not edits:
                raise ValueError("Expected at least one replacement.")
            count += len(edits)
            if count > MAX_OPERATIONS:
                raise ValueError("Package exceeds the operation limit.")
            for edit in edits:
                exact_fields(edit, {"old", "new"})
                if not valid_text(edit["old"]):
                    raise ValueError("Empty replacement context.")
                if "\r" in edit["old"] or "\r" in valid_text(edit["new"]):
                    raise ValueError("Use LF in replacement fragments.")
        valid_text(target["path"])
    if count > MAX_OPERATIONS:
        raise ValueError("Package exceeds the operation limit.")
    return package
