"""Preview or explicitly copy EIDOS data to its independent local directory."""
import argparse
from contextlib import closing, contextmanager
import hashlib
import os
from pathlib import Path
import shutil
import socket
import sqlite3
import stat
import tempfile

from .repository import inspect
from .storage import MARKER, storage_locations

ITEMS = ("update-backups", "update-packages", "eidos/analytics.db",
         "eidos-tool-sessions/sessions.sqlite3")
DATABASES = ("eidos/analytics.db", "eidos-tool-sessions/sessions.sqlite3")


def checked(path):
    for parent in (*reversed(path.parents), path):
        info = inspect(parent)
        if info is None:
            return None
        if parent != path and not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Invalid directory: {parent}")
    return info


def fingerprint(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return path.stat().st_size, digest.hexdigest()


def inventory(root):
    result = {}
    def visit(path):
        info = checked(path)
        if info is None:
            return
        if stat.S_ISDIR(info.st_mode):
            for child in sorted(path.iterdir()):
                visit(child)
        elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
            result[path.relative_to(root).as_posix()] = fingerprint(path)
        else:
            raise ValueError(f"Unsupported migration source: {path}")
    for relative in DATABASES:
        info = checked(root / relative)
        if info is not None and not stat.S_ISREG(info.st_mode):
            raise ValueError(f"Not a database file: {relative}")
        for suffix in ("-wal", "-shm", "-journal"):
            if checked(root / (relative + suffix)) is not None:
                raise ValueError("SQLite sidecar found. Close all EIDOS processes; resolve the database before copying.")
    for relative in ITEMS:
        visit(root / relative)
    return result


def verify_databases(root):
    for relative in DATABASES:
        path = root / relative
        if path.is_file():
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)) as connection:
                if connection.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                    raise ValueError(f"SQLite integrity check failed: {relative}")


@contextmanager
def quiet_server():
    with socket.socket() as guard:
        if os.name == "nt":
            guard.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            guard.bind(("127.0.0.1", 8765))
        except OSError as error:
            raise ValueError("Cannot reserve port 8765. Stop every EIDOS server before migration.") from error
        yield


def ensure_destination(target):
    marker = target.parent / "storage-v1.json"
    if checked(marker) is not None or checked(target) is not None:
        raise ValueError("Destination or activation marker already exists; no merge or overwrite is allowed.")
    if checked(target.parent / "migration.lock") is not None:
        raise ValueError("An existing migration lock requires manual inspection.")


def migrate(source, target, expected):
    ensure_destination(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    lock = target.parent / "migration.lock"
    with quiet_server():
        with lock.open("xb") as stream:
            stream.write(b"EIDOS storage migration\n")
        try:
            ensure = inventory(source)
            if ensure != expected:
                raise ValueError("Source changed since preview.")
            with tempfile.TemporaryDirectory(prefix=".eidos-copy-", dir=target.parent) as temp:
                staged = Path(temp) / "data"
                staged.mkdir()
                for relative, signature in expected.items():
                    destination = staged / relative
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source / relative, destination)
                    if fingerprint(destination) != signature:
                        raise ValueError(f"Copy verification failed: {relative}")
                verify_databases(staged)
                if inventory(staged) != expected or inventory(source) != expected:
                    raise ValueError("Source or destination changed during copying.")
                if checked(target) is not None:
                    raise ValueError("Destination appeared during copying.")
                staged.rename(target)
                # Publish only after verification. Never overwrite an existing marker.
                marker = target.parent / "storage-v1.json"
                with marker.open("xb") as stream:
                    stream.write(MARKER)
                    stream.flush()
                    os.fsync(stream.fileno())
        finally:
            lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "apply"))
    args = parser.parse_args()
    source, target = storage_locations()
    try:
        ensure_destination(target)
        files = inventory(source)
        print(f"Source: {source}\nDestination: {target}")
        print(f"{len(files)} files, {sum(size for size, _ in files.values())} bytes.")
        print("Original files and Chrome configuration will remain untouched.")
        if args.mode == "apply":
            print("Close all old and new EIDOS windows and CLI operations before continuing.")
            if input("Type COPY to activate verified copies: ").strip() != "COPY":
                print("Cancelled.")
                return 0
            migrate(source, target, files)
            print("Migration complete. Original data was retained. Restart updated EIDOS only.")
        return 0
    except (OSError, ValueError, sqlite3.Error) as error:
        print(f"ERROR: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
