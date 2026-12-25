"""Resolve the local EIDOS data location without implicit migration."""
import os
from pathlib import Path

from .repository import inspect

MARKER = b'{"version":1,"location":"data"}\n'


def local_appdata():
    path = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    if not path.is_absolute():
        raise ValueError("LOCALAPPDATA must be an absolute path.")
    return path


def storage_locations():
    local = local_appdata()
    return local / "FableRealm", local / "EIDOS" / "data"


def storage_root():
    legacy, target = storage_locations()
    inspect(target.parent)
    marker = target.parent / "storage-v1.json"
    if inspect(target.parent / "migration.lock") is not None:
        raise ValueError("EIDOS storage migration is in progress or interrupted.")
    if inspect(marker) is None:
        if inspect(target) is not None:
            raise ValueError("EIDOS destination exists without an activation marker.")
        return legacy
    if not marker.is_file() or marker.read_bytes() != MARKER:
        raise ValueError("Invalid EIDOS storage activation marker.")
    if inspect(target) is None or not target.is_dir():
        raise ValueError("Activated EIDOS storage directory is missing.")
    return target
