"""Manual, provider-neutral workbench for explicitly selected local Git projects."""
from io import BytesIO
from pathlib import Path
import stat
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from .builder import build_package, decode_document, encode_document
from .cli import report
from .history import local_storage, read_run, repository_key
from .package import exact_fields, parse_package, read_package_bytes
from .planner import digest, plan, read_current
from .repository import inspect, portable_path, portable_scope, qualify, require_project_path
from .recovery import check_run_workspace, plan_restore, rollback_run
from .transaction import apply_package

PROVIDERS = ("ChatGPT", "Claude")
MAX_CONTEXT = 750_000
ENVELOPE = "eidos-workspace-v1"


def project_root(value):
    root = Path(value)
    if not root.is_absolute():
        raise ValueError("Select an absolute folder.")
    for directory in (*reversed(root.parents), root):
        info = inspect(directory)
        if info is None or not stat.S_ISDIR(info.st_mode):
            raise ValueError("Project must be a regular local directory.")
    root = root.resolve(strict=True)
    require_project_path(root)
    try:
        job = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"],
                             capture_output=True, timeout=10, encoding="utf-8", errors="strict",
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.SubprocessError as error:
        raise ValueError("Git project check failed.") from error
    if job.returncode or job.stderr or Path(job.stdout.strip()).resolve() != root:
        raise ValueError("Select the root of a local Git project.")
    return root


def prepare(root, paths):
    root = project_root(root)
    paths = list(paths)
    if len({path.casefold() for path in paths}) != len(paths):
        raise ValueError("Select unique files.")
    archive = BytesIO()
    sources = {}
    total = 0
    with portable_scope(root, paths), ZipFile(archive, "w", ZIP_DEFLATED) as output:
        for relative in paths:
            raw = read_current(qualify(root, relative))
            if raw is None:
                raise ValueError("A selected source is missing.")
            total += len(raw)
            if total > MAX_CONTEXT:
                raise ValueError("Selected context exceeds 750 KB.")
            sources[relative] = digest(raw)
            output.writestr(relative, raw)
    return archive.getvalue(), encode_document({"format": 1, "sources": sources})


def prompt(provider, task):
    if provider not in PROVIDERS or not task.strip() or len(task) > 4000:
        raise ValueError("Select a provider and enter a task of 1–4000 characters.")
    return (task.strip() + "\n\nUse only the attached ZIP. Modify existing attached files only. "
            "Return one JSON object with id, name, description, category, files. "
            "Each files entry contains path and replace, a list of exact old/new text pairs. "
            "Use LF in replacements. No create targets, hashes, format or min_engine. "
            "If source is missing, ask for it instead of guessing. "
            "Do not execute the change.")


def build(root, provider, draft, snapshot):
    root = project_root(root)
    if provider not in PROVIDERS:
        raise ValueError("Unknown provider.")
    sources = decode_document(snapshot)["sources"]
    request = decode_document(draft)
    if not isinstance(request, dict) or not isinstance(request.get("files"), list):
        raise ValueError("Expected a JSON draft.")
    for target in request["files"]:
        if not isinstance(target, dict) or set(target) != {"path", "replace"} or not isinstance(target["path"], str) or target["path"] not in sources:
            raise ValueError("Only replacements in selected sources are allowed.")
    with portable_scope(root, sources):
        package = parse_package(build_package(root, draft, snapshot))
    return encode_document({"kind": ENVELOPE, "workspace": repository_key(root),
                            "provider": provider, "package": package})


def unpack(root, raw):
    document = decode_document(raw)
    exact_fields(document, {"kind", "workspace", "provider", "package"})
    if document["kind"] != ENVELOPE or document["workspace"] != repository_key(root):
        raise ValueError("Package belongs to a different project.")
    if document["provider"] not in PROVIDERS:
        raise ValueError("Unknown provider.")
    package = parse_package(encode_document(document["package"]))
    if any("replace" not in file for file in package["files"]):
        raise ValueError("Portable workbench supports replacements only.")
    return package


def review(root, raw):
    root = project_root(root)
    package = unpack(root, raw)
    paths = [file["path"] for file in package["files"]]
    with portable_scope(root, paths):
        status, rows = plan(root, package["files"])
    return status, rows


def install(root, raw):
    root = project_root(root)
    package = unpack(root, raw)
    paths = [file["path"] for file in package["files"]]
    with portable_scope(root, paths), tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "portable.eidos.json"
        path.write_bytes(raw)
        saved, identity = read_package_bytes(path)
        # Keep the workspace-bound envelope in the normal EIDOS archive.
        return apply_package(root, path, saved, identity, package, report)


def rollback_preview(root, run_id):
    root = project_root(root)
    storage = local_storage(root)
    directory, manifest = read_run(storage, repository_key(root), run_id)
    check_run_workspace(root, manifest)
    if manifest["state"] != "APPLIED" or manifest.get("kind") != "apply":
        raise ValueError("Select a completed portable installation.")
    archive = storage / "update-packages" / run_id / "package.eidos.json"
    raw, _ = read_package_bytes(archive)
    if digest(raw) != manifest.get("package_sha256"):
        raise ValueError("Archive hash mismatch.")
    package = unpack(root, raw)
    paths = [file["path"] for file in package["files"]]
    with portable_scope(root, paths):
        rows = plan_restore(root, directory, manifest)
    return rows, paths, digest(encode_document(manifest))


def rollback(root, run_id, expected):
    rows, paths, signature = rollback_preview(root, run_id)
    if signature != expected:
        raise ValueError("The reviewed rollback changed.")
    with portable_scope(root, paths):
        return rollback_run(root, run_id)
