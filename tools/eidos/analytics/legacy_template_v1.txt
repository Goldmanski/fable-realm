"""Apply reviewed Fable Realm changes from the repository root."""
from pathlib import Path
from hashlib import sha256
import os
import shutil
import sys
import tempfile

# SHA-256 pairs for reviewed existing files.
HASHES = {}
# Path to (newline, [(old_text, new_text)]) with unique replacement contexts.
EDITS = {}
# Path to complete UTF-8 source. Parent directories must already exist.
ADDS = {}


def digest(data):
    return sha256(data).hexdigest()


def read_target(root, relative):
    relative_path = Path(relative)
    if relative_path.is_absolute() or relative_path.anchor or ".." in relative_path.parts:
        raise ValueError(f"Expected a repository-relative path: {relative}")
    path = root / relative_path
    if path.resolve() != path or not path.parent.is_dir():
        raise ValueError(f"Unexpected target path: {relative}")
    if path.exists():
        if not path.is_file():
            raise ValueError(f"Expected a regular file: {relative}")
        return path.read_bytes()
    return None


def plan(root):
    changes = {}
    for relative, (newline, replacements) in EDITS.items():
        current = read_target(root, relative)
        before_hash, after_hash = HASHES[relative]
        if current is None or digest(current) not in (before_hash, after_hash):
            raise ValueError(f"Conflict: {relative} does not match the reviewed base or result.")
        if digest(current) == after_hash:
            continue
        result = current
        for old, new in replacements:
            old_bytes = old.replace("\n", newline).encode("utf-8")
            new_bytes = new.replace("\n", newline).encode("utf-8")
            if result.count(old_bytes) != 1:
                raise ValueError(f"Unexpected replacement context: {relative}")
            result = result.replace(old_bytes, new_bytes, 1)
        if digest(result) != after_hash:
            raise ValueError(f"Unexpected result: {relative}")
        if relative.endswith(".py"):
            compile(result, relative, "exec")
        changes[relative] = (current, result)
    for relative, source in ADDS.items():
        current = read_target(root, relative)
        result = source.encode("utf-8")
        if relative.endswith(".py"):
            compile(result, relative, "exec")
        if current != result:
            if current is not None:
                raise ValueError(f"Conflict: {relative} already exists with different content.")
            changes[relative] = (None, result)
    return changes


def apply(root):
    root = root.resolve()
    if not (root / "main.py").is_file() or not (root / "src/fable_realm").is_dir():
        raise ValueError("Run this script from the Fable Realm repository root.")
    changes = plan(root)
    if not changes:
        print("Already applied. No files changed.")
        return
    for relative, (current, _) in changes.items():
        if read_target(root, relative) != current:
            raise ValueError(f"Target changed before backup: {relative}")
    local_data = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
    parent = (Path(local_data) / "FableRealm" / "update-backups").resolve()
    if parent == root or parent.is_relative_to(root):
        raise ValueError("The backup directory must be outside the repository.")
    parent.mkdir(parents=True, exist_ok=True)
    backups = Path(tempfile.mkdtemp(prefix=Path(__file__).stem + "-", dir=parent))
    print(f"Backups: {backups}", flush=True)
    written = []
    try:
        for relative, (current, result) in changes.items():
            backup = backups / (relative + ".bak")
            if current is not None:
                backup.parent.mkdir(parents=True, exist_ok=True)
                with backup.open("xb") as stream:
                    stream.write(current)
        for relative, (current, result) in changes.items():
            path = root / relative
            # Stage beside the target so publishing works even across volumes.
            with tempfile.TemporaryDirectory(prefix=".fable_update_", dir=path.parent) as staging:
                staged = Path(staging) / path.name
                staged.write_bytes(result)
                if read_target(root, relative) != current:
                    raise ValueError(f"Target changed during update: {relative}")
                if current is None:
                    os.link(staged, path)
                else:
                    shutil.copymode(path, staged)
                    os.replace(staged, path)
                written.append(relative)
    except BaseException:
        failures = []
        for relative in reversed(written):
            current, result = changes[relative]
            try:
                if read_target(root, relative) != result:
                    raise ValueError("File changed after update")
                path = root / relative
                if current is None:
                    path.unlink()
                else:
                    backup = backups / (relative + ".bak")
                    with tempfile.TemporaryDirectory(prefix=".fable_restore_", dir=path.parent) as staging:
                        staged = Path(staging) / path.name
                        shutil.copyfile(backup, staged)
                        shutil.copymode(path, staged)
                        os.replace(staged, path)
            except Exception:
                failures.append(relative)
        if failures:
            raise RuntimeError(f"Rollback incomplete: {', '.join(failures)}") from None
        raise
    print(f"Updated {len(written)} files.")


def archive_script(root, script, original):
    local_data = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
    parent = (Path(local_data) / "FableRealm" / "update-scripts").resolve()
    if parent.is_relative_to(root):
        raise ValueError("The script archive must be outside the repository.")
    if script.resolve() != script or script.read_bytes() != original:
        raise ValueError("The update script changed while running.")

    parent.mkdir(parents=True, exist_ok=True)
    destination = Path(tempfile.mkdtemp(prefix=script.stem + "-", dir=parent)) / script.name
    with destination.open("xb") as stream:
        stream.write(original)
    if destination.read_bytes() != original or script.read_bytes() != original:
        raise OSError("Script archive verification failed.")
    script.unlink()
    return destination


def main():
    root = Path.cwd().resolve()
    script = Path(os.path.abspath(__file__))
    should_archive = (
        bool(EDITS or ADDS)
        and script.parent == root
        and script.name.startswith("update_")
        and script.suffix == ".py"
    )
    original = script.read_bytes() if should_archive else None
    apply(root)
    if should_archive:
        try:
            destination = archive_script(root, script, original)
        except (OSError, ValueError) as error:
            sys.exit(f"Update complete, but script archiving failed. The script remains in the repository: {error}")
        print(f"Archived script: {destination}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, SyntaxError) as error:
        sys.exit(f"Update stopped: {error}")
