"""Apply a validated package under a repository-scoped operating system lock."""
from contextlib import ExitStack, contextmanager
import os
from pathlib import Path
import shutil
import stat
import tempfile
from uuid import uuid4

from . import __version__
from .history import (
    archive, ensure_directory, local_storage, now, previous_runs, repository_key, save_manifest, write_file,
)
from .planner import digest, plan, read_current
from .repository import filesystem_path, inspect, logical_path, qualify


@contextmanager
def repository_lock(storage, repository_id):
    directory = filesystem_path(storage / "eidos/locks")
    ensure_directory(directory)
    path = directory / (repository_id + ".lock")
    info = inspect(path)
    if info is not None and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
        raise ValueError("Invalid repository lock file.")
    with path.open("a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise ValueError("CONFLICT: another apply holds the repository lock.") from None
        # The OS releases the lock on close or process exit.
        yield


def verified_target(root, row, expected):
    target = qualify(root, row.path)
    if read_current(target) != expected:
        raise ValueError(f"Target changed during apply: {row.path}")
    return target


def new_manifest(directory, root, repository_id, rows, metadata):
    return {
        "format": 1,
        "run_id": directory.name,
        "repository_id": repository_id,
        "repository_root": str(root),
        "engine_version": __version__,
        **metadata,
        "started_at": now(),
        "state": "PREPARED",
        "targets": [
            {
                "path": row.path,
                "operation": "create" if row.before is None else "delete" if row.after is None else "replace",
                "before_sha256": digest(row.before) if row.before is not None else None,
                "after_sha256": digest(row.after) if row.after is not None else None,
                "backup": row.path + ".bak" if row.before is not None else None,
                "publication": "pending",
            }
            for row in rows
        ],
    }


def create_backups(directory, rows):
    for row in rows:
        if row.before is not None:
            backup = directory / (row.path + ".bak")
            backup.parent.mkdir(parents=True, exist_ok=True)
            write_file(backup, row.before)
            if backup.read_bytes() != row.before:
                raise OSError(f"Backup verification failed: {row.path}")


def publish(staged, target, create):
    if create:
        os.link(staged, target)
        staged.unlink()
    else:
        shutil.copymode(target, staged)
        os.replace(staged, target)


def rollback(root, directory, attempted):
    failures = []
    restored = 0
    for row, entry, identity in reversed(attempted):
        try:
            target = qualify(root, row.path)
            current = read_current(target)
            if current == row.before:
                entry["publication"] = "original"
                continue
            if current != row.after or (
                current is not None and (identity is None or not os.path.samestat(target.stat(), identity))
            ):
                raise ValueError("Target no longer matches this publication.")
            if row.before is None:
                target.unlink()
            else:
                backup = directory / entry["backup"]
                if inspect(backup) is None or backup.read_bytes() != row.before:
                    raise ValueError("Backup is missing or different.")
                with tempfile.TemporaryDirectory(prefix=".eidos-restore-", dir=target.parent) as temp:
                    staged = Path(temp) / target.name
                    write_file(staged, row.before)
                    verified_target(root, row, row.after)
                    if row.after is None:
                        staged.chmod(entry["before_mode"])
                        publish(staged, target, create=True)
                    else:
                        if not os.path.samestat(target.stat(), identity):
                            raise ValueError("The published file was replaced.")
                        publish(staged, target, create=False)
            verified_target(root, row, row.before)
            restored += 1
            entry["publication"] = "restored"
        except (OSError, ValueError):
            entry["publication"] = "unresolved"
            failures.append(row.path)
    return restored, failures


def report_delivery(root, directory, manifest, package, raw):
    from .repository import portable_active
    if portable_active(root):
        print("Portable delivery: provider usage and legacy script comparison not measured.")
        return
    try:
        from .analytics.metrics import record_delivery

        inserted, baseline, packed = record_delivery(root, directory, manifest, package, raw)
    except Exception as error:
        # Analytics is independent of the committed files and package archiving.
        print(f"Delivery metrics unavailable ({type(error).__name__}).")
        return
    delta = baseline - packed
    reduction = 100 * delta / baseline
    status = "recorded" if inserted else "already recorded"
    print(f"Delivery metrics {status}: {packed:,} JSON bytes vs {baseline:,} simulated script bytes")
    print(f"Delivery difference: {delta:,} bytes ({reduction:.1f}%). Tokens: unavailable.")


def execute_ready(root, storage, repository_id, rows, metadata):
    backups = filesystem_path(storage / "update-backups")
    ensure_directory(backups)
    directory = backups / f"eidos-{repository_id}-{uuid4().hex}"
    directory.mkdir()
    manifest = new_manifest(directory, root, repository_id, rows, metadata)
    save_manifest(directory, manifest)
    print(f"Backups: {logical_path(directory)}", flush=True)
    attempted = []
    try:
        create_backups(directory, rows)
        with ExitStack() as staging:
            prepared = []
            for row in rows:
                target = verified_target(root, row, row.before)
                if row.after is None:
                    prepared.append(None)
                    continue
                temp = staging.enter_context(tempfile.TemporaryDirectory(prefix=".eidos-stage-", dir=target.parent))
                staged = Path(temp) / target.name
                write_file(staged, row.after)
                if staged.read_bytes() != row.after:
                    raise ValueError(f"Staging verification failed: {row.path}")
                prepared.append(staged)
            manifest["state"] = "APPLYING"
            save_manifest(directory, manifest)
            for row, entry, staged in zip(rows, manifest["targets"], prepared):
                target = verified_target(root, row, row.before)
                if row.before is not None:
                    entry["before_mode"] = stat.S_IMODE(target.stat().st_mode)
                entry["publication"] = "publishing"
                save_manifest(directory, manifest)
                target = verified_target(root, row, row.before)
                attempted.append((row, entry, staged.stat() if staged is not None else None))
                if staged is None:
                    target.unlink()
                else:
                    publish(staged, target, create=row.before is None)
                verified_target(root, row, row.after)
                entry["publication"] = "published"
                save_manifest(directory, manifest)
            for row in rows:
                verified_target(root, row, row.after)
        manifest["state"] = "APPLIED"
        manifest["applied_at"] = now()
        save_manifest(directory, manifest)
    except (Exception, KeyboardInterrupt) as error:
        restored, failures = rollback(root, directory, attempted)
        manifest["state"] = "RECOVERY_REQUIRED" if failures else "ROLLED_BACK"
        manifest["unresolved"] = failures
        try:
            save_manifest(directory, manifest)
        except OSError:
            print(f"Journal update failed. Inspect {logical_path(directory)}.")
            print("RESULT: RECOVERY_REQUIRED")
            return 4
        print(f"Apply interrupted: {error}")
        print(f"Files restored: {restored}")
        if failures:
            print("Unresolved: " + ", ".join(failures))
        print(f"RESULT: {manifest['state']}")
        return 4 if failures else 1

    print(f"Files written: {len(rows)}\nRESULT: APPLIED")
    return directory, manifest


class RecoveryRequired(ValueError):
    """The workspace has an invalid or unfinished journal."""


def require_settled_runs(storage, repository_id):
    try:
        for directory, manifest in previous_runs(storage, repository_id):
            if manifest["state"] not in {"APPLIED", "ROLLED_BACK"}:
                raise ValueError(f"Inspect {directory}.")
            yield directory, manifest
    except ValueError as error:
        raise RecoveryRequired(f"RECOVERY_REQUIRED: {error}") from None


def apply_package(root, source, raw, identity, package, report):
    storage = local_storage(root)
    repository_id = repository_key(root)
    try:
        with repository_lock(storage, repository_id):
            retries = []
            matches = []
            package_hash = digest(raw)
            try:
                for directory, manifest in require_settled_runs(storage, repository_id):
                    if (
                        manifest["state"] == "APPLIED" and manifest.get("kind", "apply") == "apply"
                        and manifest.get("package_sha256") == package_hash
                    ):
                        matches.append((directory, manifest))
                        if manifest.get("archive_status") != "COMPLETED":
                            retries.append((directory, manifest))
            except RecoveryRequired as error:
                print(error)
                print("Files written: 0\nRESULT: RECOVERY_REQUIRED")
                return 4

            status, rows = plan(root, package["files"])
            report(package, rows)
            if status == "READY":
                result = execute_ready(root, storage, repository_id, rows, {
                    "kind": "apply", "update_id": package["id"], "package_sha256": package_hash,
                    "archive_status": "PENDING",
                })
                if isinstance(result, int):
                    return result
                directory, manifest = result
                report_delivery(root, directory, manifest, package, raw)
                return archive(root, storage, directory, manifest, source, raw, identity)
            print(f"Files written: 0\nRESULT: {status}")
            if status == "ALREADY APPLIED":
                if len(matches) == 1:
                    directory, manifest = matches[0]
                    report_delivery(root, directory, manifest, package, raw)
                elif len(matches) > 1:
                    print("Delivery measurement skipped: more than one matching applied run.")
                if len(retries) > 1:
                    print("Archive retry is ambiguous. Inspect the matching journals.")
                    return 5
                if retries:
                    directory, manifest = retries[0]
                    return archive(root, storage, directory, manifest, source, raw, identity)
                return 0
            return 3 if status.startswith("CONFLICT") else 2
    except ValueError as error:
        print(error)
        if str(error).startswith("CONFLICT:"):
            print("Files written: 0\nRESULT: CONFLICT")
            return 3
        print("RESULT: ERROR")
        return 2
    except OSError as error:
        print(f"Apply failed: {error}\nRESULT: ERROR")
        return 1
