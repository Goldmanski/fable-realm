"""Show local execution history and plan a historical rollback."""
from pathlib import Path
import stat

from .history import local_storage, previous_runs, read_run, repository_key
from .package import MAX_FILES, SHA256
from .planner import FileCheck, digest, read_current
from .repository import inspect, logical_path, qualify
from .transaction import RecoveryRequired, execute_ready, repository_lock, require_settled_runs


def list_history(root):
    storage = local_storage(root)
    records = sorted(
        previous_runs(storage, repository_key(root)),
        key=lambda item: (str(item[1].get("started_at", "")), item[0].name),
        reverse=True,
    )
    if not records:
        print("No EIDOS executions for this workspace.")
        return 0
    print("Run ID | State | Kind | Started UTC | Update")
    for directory, manifest in records:
        print(
            f"{directory.name} | {manifest['state']} | {manifest.get('kind', 'apply')!r} | "
            f"{manifest.get('started_at')!r} | {manifest.get('update_id')!r}"
        )
    return 0


def reviewed_targets(root, manifest):
    targets = manifest.get("targets")
    if not isinstance(targets, list) or not 1 <= len(targets) <= MAX_FILES:
        raise ValueError("Invalid journal target list.")
    seen = set()
    for entry in targets:
        required = {"path", "operation", "before_sha256", "after_sha256", "backup"}
        if not isinstance(entry, dict) or not required.issubset(entry) or not isinstance(entry["path"], str):
            raise ValueError("Invalid journal target entry.")
        relative = entry["path"]
        if relative.casefold() in seen:
            raise ValueError("Duplicate journal target.")
        seen.add(relative.casefold())
        before = entry.get("before_sha256")
        after = entry.get("after_sha256")
        for value in (before, after):
            if value is not None and (not isinstance(value, str) or not SHA256.fullmatch(value)):
                raise ValueError("Invalid journal SHA-256.")
        operation = entry.get("operation")
        expected = "create" if before is None else "delete" if after is None else "replace"
        if before == after or operation != expected or entry.get("backup") != (
            relative + ".bak" if before is not None else None
        ):
            raise ValueError("Inconsistent journal target.")
        qualify(root, relative)
    return targets


def read_backup(directory, entry):
    relative = Path(entry["path"] + ".bak")
    path = directory
    for part in relative.parts[:-1]:
        path /= part
        metadata = inspect(path)
        if metadata is None or not stat.S_ISDIR(metadata.st_mode):
            raise ValueError(f"Missing or invalid backup directory: {entry['path']}")
    path /= relative.name
    metadata = inspect(path)
    if metadata is None or not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
        raise ValueError(f"Missing or invalid backup file: {entry['path']}")
    raw = read_current(path)
    if raw is None or digest(raw) != entry["before_sha256"]:
        raise ValueError(f"Backup SHA-256 mismatch: {entry['path']}")
    return raw


def check_run_workspace(root, manifest):
    if manifest.get("repository_root") != str(root):
        raise ValueError("The journal belongs to a different workspace.")


def show_run(root, run_id):
    directory, manifest = read_run(local_storage(root), repository_key(root), run_id)
    check_run_workspace(root, manifest)
    targets = reviewed_targets(root, manifest)
    print(f"Run ID: {run_id}\nState: {manifest['state']}")
    for key in ("kind", "update_id", "engine_version", "started_at", "updated_at", "package_sha256",
                "archive_status", "reverts_run_id"):
        if key in manifest:
            print(f"{key}: {manifest[key]!r}")
    archive_path = manifest.get("archive_path")
    if isinstance(archive_path, str) and archive_path.isprintable():
        print(f"Archive: {archive_path}")
    print(f"Journal and backups: {logical_path(directory)}")
    for relative, operation, publication, state, backup in target_states(root, directory, targets):
        print(f"{relative} | {operation} | publication={publication!r} | current={state} | backup={backup}")
    return 0


def target_states(root, directory, targets):
    """Compare live targets and verify backups without changing the workspace."""
    for target in targets:
        relative = target["path"]
        try:
            current = read_current(qualify(root, relative))
            checksum = digest(current) if current is not None else None
            if checksum == target.get("before_sha256"):
                state = "BASE"
            elif checksum == target.get("after_sha256"):
                state = "RESULT"
            else:
                state = "DIVERGED"
        except (OSError, ValueError):
            state = "UNAVAILABLE"
        backup = "N/A"
        if target.get("before_sha256") is not None:
            try:
                read_backup(directory, target)
                backup = "PASS"
            except (OSError, ValueError):
                backup = "FAIL"
        yield relative, target["operation"], target.get("publication"), state, backup


def plan_restore(root, directory, source):
    rows = []
    targets = reviewed_targets(root, source)
    for entry in reversed(targets):
        relative = entry["path"]
        current = read_current(qualify(root, relative))
        expected = entry.get("after_sha256")
        if expected != (digest(current) if current is not None else None):
            raise ValueError(f"CONFLICT: target no longer matches the applied result: {relative}")
        restored = None
        details = "PASS current state | N/A backup"
        if entry.get("before_sha256") is not None:
            restored = read_backup(directory, entry)
            details = "PASS current state and backup SHA-256"
            # Restore the exact previous bytes, including historical syntax errors.
        rows.append(FileCheck(relative, "READY", details, current, restored))
    return rows


def rollback_run(root, run_id):
    storage = local_storage(root)
    repo_id = repository_key(root)
    # Invalid IDs and unknown runs must fail without creating local directories.
    read_run(storage, repo_id, run_id)
    with repository_lock(storage, repo_id):
        try:
            for _ in require_settled_runs(storage, repo_id):
                pass
        except RecoveryRequired as error:
            print(f"{error}\nFiles written: 0\nRESULT: RECOVERY_REQUIRED")
            return 4
        directory, source = read_run(storage, repo_id, run_id)
        check_run_workspace(root, source)
        if source["state"] != "APPLIED":
            raise ValueError("Only a completed execution can be rolled back.")
        try:
            rows = plan_restore(root, directory, source)
        except ValueError as error:
            if str(error).startswith("CONFLICT:"):
                print(f"{error}\nFiles written: 0\nRESULT: CONFLICT")
                return 3
            raise
        for row in rows:
            print(f"[READY] {row.path}: {row.details}")
        result = execute_ready(root, storage, repo_id, rows, {
            "kind": "rollback",
            "reverts_run_id": run_id,
            "update_id": source.get("update_id"),
            "package_sha256": source.get("package_sha256"),
            "archive_status": "NOT_APPLICABLE",
        })
        if isinstance(result, int):
            return result
        print("Rollback completed. The restoration has its own manifest and backups.")
        return 0
