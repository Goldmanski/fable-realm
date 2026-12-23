"""Restricted local reads for the EIDOS dashboard."""

from pathlib import Path
import re
import stat

try:
    from tools.eidos import __version__ as ENGINE_VERSION
    from tools.eidos.history import inspect_directory, local_storage, read_run, repository_key
    from tools.eidos.package import read_package, read_package_bytes
    from tools.eidos.planner import digest, plan
    from tools.eidos.recovery import check_run_workspace, reviewed_targets, target_states
    from tools.eidos.repository import filesystem_path, inspect, workspace_root
except ImportError:
    ENGINE_VERSION = None


WORKSPACE = Path(__file__).resolve().parents[3]
PACKAGE_LIMIT = 100
HISTORY_LIMIT = 50
READ_ERRORS = (OSError, ValueError, RecursionError)


def package_catalog(root):
    packages = {}
    unavailable = 0
    sources = (
        (root, "update_*.eidos.json"),
        (root / "docs" / "eidos" / "examples", "*.eidos.json"),
    )
    for directory, pattern in sources:
        try:
            if not inspect_directory(directory):
                continue
            for path in directory.glob(pattern):
                packages[path.relative_to(root).as_posix()] = path
        except READ_ERRORS:
            unavailable += 1
    names = sorted(packages)
    return {name: packages[name] for name in names[:PACKAGE_LIMIT]}, unavailable, len(names)


def regular_package(path):
    if not inspect_directory(path.parent):
        raise ValueError("Package folder unavailable.")
    metadata = inspect(path)
    if metadata is None or not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
        raise ValueError("Package is not a regular file.")


def package_check(root, path):
    regular_package(path)
    package = read_package(path)
    status, rows = plan(root, package["files"])
    return {
        "Update": package["id"],
        "Format": package["format"],
        "Minimum engine": package["min_engine"],
        "Status": status,
    }, [{"File": row.path, "Status": row.status, "Validation": row.details} for row in rows]


def desktop_preview(root, path):
    regular_package(path)
    package = read_package(path)
    return preview_lines(*plan(root, package["files"]))


def preview_lines(status, rows):
    from difflib import unified_diff
    from tools.eidos.preview import diff_lines

    if status != "READY":
        return status, [f"{row.path}  ·  {row.status}  ·  {row.details}" for row in rows]

    lines = []
    size = 0
    for row in rows:
        left = "/dev/null" if row.before is None else "a/" + row.path
        right = "/dev/null" if row.after is None else "b/" + row.path
        operation = "DELETE" if row.after is None else "CREATE" if row.before is None else "MODIFY"
        lines.append(f"{operation} {row.path}")
        changes = unified_diff(diff_lines(row.before), diff_lines(row.after), left, right)
        for line in changes:
            size += len(line)
            if size > 250000 or len(lines) >= 5000:
                return "Partial preview", lines + ["Preview truncated. Use CLI preview for the full diff."]
            body = line.removesuffix("\n")
            lines.append("".join(ch if ch.isprintable() or ch == "\t" else ascii(ch)[1:-1] for ch in body))
            if not line.endswith("\n"):
                lines.append(r"\ No newline at end of file")
    return status, lines


def execution_history(root, storage):
    journal_root = filesystem_path(storage / "update-backups")
    if not inspect_directory(journal_root):
        return [], 0
    key = repository_key(root)
    prefix = f"eidos-{key}-"
    records = []
    skipped = 0
    for candidate in journal_root.glob(f"{prefix}*"):
        if not re.fullmatch(rf"{prefix}[0-9a-f]{{32}}", candidate.name):
            continue
        try:
            _, manifest = read_run(storage, key, candidate.name)
            check_run_workspace(root, manifest)
        except READ_ERRORS:
            skipped += 1
            continue
        records.append({
            "Run ID": candidate.name,
            "State": manifest["state"],
            "Kind": str(manifest.get("kind", "apply")),
            "Started UTC": str(manifest.get("started_at") or ""),
            "Updated UTC": str(manifest.get("updated_at") or manifest.get("started_at") or ""),
            "Update": str(manifest.get("update_id") or ""),
            "Archive": str(manifest.get("archive_status") or "N/A"),
        })
    records.sort(key=lambda row: (row["Started UTC"], row["Run ID"]), reverse=True)
    return records, skipped


def execution_details(root, storage, run_id):
    directory, manifest = read_run(storage, repository_key(root), run_id)
    check_run_workspace(root, manifest)
    targets = reviewed_targets(root, manifest)
    rows = [
        {"File": path, "Operation": operation, "Publication": publication, "Current": current, "Backup": backup}
        for path, operation, publication, current, backup in target_states(root, directory, targets)
    ]
    return rows, archive_state(storage, run_id, manifest)


def archive_state(storage, run_id, manifest):
    expected = manifest.get("package_sha256")
    if expected is None or manifest.get("archive_status") == "NOT_APPLICABLE":
        return "N/A"
    path = filesystem_path(storage / "update-packages" / run_id / "package.eidos.json")
    try:
        regular_package(path)
        raw, _ = read_package_bytes(path)
    except READ_ERRORS:
        return "UNAVAILABLE"
    if digest(raw) != expected:
        return "HASH MISMATCH"
    return "VERIFIED"
