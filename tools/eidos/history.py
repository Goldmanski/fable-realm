"""Persist the filesystem journal and the original update package."""
from datetime import datetime, timezone
import json
import os
import re
import stat
from pathlib import Path
import tempfile

from .package import reject_constant, unique_object
from .planner import digest
from .repository import filesystem_path, inspect, logical_path, require_project_path
from .storage import storage_root, local_appdata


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
    path = storage_root()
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


def delivery_directories(root, *, product=False):
    """Project-local opt-in inbox and the existing per-user inbox."""
    root = logical_path(root)
    local = root / ".eidos-packages" / ("product" if product else "projects")
    base = local_appdata() / "EIDOS" / "packages"
    name = re.sub(r"[^A-Za-z0-9_-]", "_", root.name)[:40] or "project"
    legacy = base / "product" if product else base / "projects" / f"{name}-{repository_key(root)}"
    return local, legacy


def working_delivery(root, source, *, product=False):
    """Only explicitly selected packages in the workspace or EIDOS inbox are disposable."""
    source = logical_path(source)
    root = logical_path(root)
    return (work_package(root, source) or
            (source.parent in delivery_directories(root, product=product)
             and source.name.endswith(".eidos.json")))


def verified_archive_file(path, data):
    ensure_directory(path.parent)
    info = inspect(path)
    if info is None:
        with tempfile.TemporaryDirectory(prefix=".delivery-", dir=path.parent) as temp:
            staged = Path(temp) / path.name
            write_file(staged, data)
            os.link(staged, path)
        info = inspect(path)
    if (info is None or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or info.st_size != len(data) or path.read_bytes() != data):
        raise ValueError("Archived delivery differs from the original.")


def project_delivery(root, kind, run_id, source, raw, identity, metadata, rollback=None):
    """Mirror an authenticated delivery; the canonical journal/backups stay in EIDOS storage."""
    root = logical_path(root)
    require_project_path(root)
    if kind not in {"project", "product"} or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", run_id):
        raise ValueError("Invalid archive identity.")
    location = filesystem_path(root / "archive" / "eidos-updates" / kind / run_id)
    verified_archive_file(location / "package.eidos.json", raw)
    if rollback is not None:
        verified_archive_file(location / "rollback.eidos.json", rollback)
    verified_archive_file(location / "delivery.json", (json.dumps(metadata, indent=2, sort_keys=True) + "\n").encode())
    if source is not None and working_delivery(root, source, product=kind == "product"):
        source = filesystem_path(logical_path(source))
        if not inspect_directory(source.parent):
            raise ValueError("Package folder unavailable.")
        current = inspect(source)
        if current is not None:
            if (not stat.S_ISREG(current.st_mode) or current.st_nlink != 1
                    or [current.st_dev, current.st_ino] != identity or source.read_bytes() != raw):
                print("Working package retained because it changed.")
                return location, False
            source.unlink()
    return location, True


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
        if working_delivery(root, source):
            location, _ = project_delivery(root, "project", directory.name, source, raw,
                [original_identity.st_dev, original_identity.st_ino],
                {"run_id": directory.name, "package_sha256": digest(raw),
                 "original_name": source.name, "canonical_backup": str(logical_path(directory)),
                 "canonical_package": str(logical_path(file))})
            print(f"Project delivery archive: {logical_path(location)}")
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
