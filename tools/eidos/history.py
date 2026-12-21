"""Persist the filesystem journal and the original update package."""
from datetime import datetime, timezone
import json
import os
import re
from pathlib import Path
import tempfile

from .package import reject_constant, unique_object
from .planner import digest
from .repository import filesystem_path, inspect, logical_path


def now():
    return datetime.now(timezone.utc).isoformat()


def ensure_directory(path):
    if path == path.parent:
        return
    ensure_directory(path.parent)
    if inspect(path) is None:
        path.mkdir(exist_ok=True)
    if inspect(path) is None or not path.is_dir():
        raise ValueError(f"Expected a local directory: {path}")


def local_storage(root):
    path = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    if not path.is_absolute():
        raise ValueError("LOCALAPPDATA must be an absolute path.")
    path = Path(os.path.abspath(path)) / "FableRealm"
    if path.resolve().is_relative_to(root):
        raise ValueError("EIDOS storage must be outside the repository.")
    return path


def write_file(path, data):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def save_manifest(directory, manifest):
    manifest["updated_at"] = now()
    data = (json.dumps(manifest, indent=2, ensure_ascii=True) + "\n").encode()
    with tempfile.TemporaryDirectory(prefix=".manifest-", dir=directory) as temporary:
        staged = Path(temporary) / "manifest.json"
        write_file(staged, data)
        os.replace(staged, directory / "manifest.json")


def repository_key(root):
    return digest(os.path.normcase(str(root)).encode())[:24]


def inspect_directory(path):
    for directory in (*reversed(path.parents), path):
        if inspect(directory) is None:
            return False
        if not directory.is_dir():
            raise ValueError(f"Expected a local directory: {directory}")
    return True


def read_run(storage, repository_id, run_id):
    if not re.fullmatch(rf"eidos-{repository_id}-[0-9a-f]{{32}}", run_id):
        raise ValueError("Invalid run ID for this workspace.")
    run = filesystem_path(storage / "update-backups" / run_id)
    path = run / "manifest.json"
    try:
        if not inspect_directory(run) or inspect(path) is None or not path.is_file():
            raise ValueError("Missing or invalid journal.")
        with path.open("rb") as stream:
            raw = stream.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("Journal exceeds its size limit.")
        manifest = json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
        if (
            not isinstance(manifest, dict)
            or manifest.get("format") != 1
            or manifest.get("repository_id") != repository_id
            or manifest.get("run_id") != run_id
            or manifest.get("state") not in ("APPLIED", "ROLLED_BACK", "PREPARED", "APPLYING", "RECOVERY_REQUIRED")
        ):
            raise ValueError("Invalid journal.")
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError(f"Invalid or missing journal: {run}") from error
    return run, manifest


def previous_runs(storage, repository_id):
    directory = filesystem_path(storage / "update-backups")
    if not inspect_directory(directory):
        return
    for run in sorted(directory.glob(f"eidos-{repository_id}-*")):
        yield read_run(storage, repository_id, run.name)


def work_package(root, source):
    return (
        source.parent == root and source.name.startswith("update_")
        and source.name.endswith(".eidos.json")
    )


def archive(root, storage, directory, manifest, source, raw, original_identity):
    location = filesystem_path(storage / "update-packages" / directory.name)
    file = location / "package.eidos.json"
    try:
        if digest(raw) != manifest["package_sha256"]:
            raise ValueError("Package hash does not match the journal.")
        ensure_directory(location)
        info = inspect(file)
        if info is None:
            with tempfile.TemporaryDirectory(prefix=".package-", dir=location) as temporary:
                staged = Path(temporary) / file.name
                write_file(staged, raw)
                os.link(staged, file)
        if not file.is_file() or file.stat().st_size != len(raw) or file.read_bytes() != raw:
            raise ValueError("The archived package is different.")
        manifest["archive_path"] = str(logical_path(file))
        manifest["archive_status"] = "COMPLETED"
        save_manifest(directory, manifest)
        if work_package(root, source):
            identity = inspect(source)
            if (
                identity is not None
                and os.path.samestat(identity, original_identity)
                and source.read_bytes() == raw
            ):
                source.unlink()
            else:
                print("Working package retained because it changed.")
        print(f"Archived package: {logical_path(file)}")
        return 0
    except (OSError, ValueError) as error:
        manifest["archive_status"] = "FAILED"
        try:
            save_manifest(directory, manifest)
        except OSError:
            print("Archive status could not be saved in the journal.")
        print(f"Archive failed. Applied files are intact. {error}")
        return 5
