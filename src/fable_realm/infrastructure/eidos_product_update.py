"""Review strict v1 product replacements and stage a verified managed installation."""
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import uuid

from tools.eidos.package import parse_package, MAX_PACKAGE_BYTES
from tools.eidos.planner import FileCheck, digest, replaced, validate
from tools.eidos.repository import inspect, SEGMENT
from tools.eidos.storage import local_appdata
from tools.eidos.history import project_delivery, working_delivery, inspect_directory, verified_archive_file
from tools.eidos.repository import require_project_path

CATEGORIES = {"engine-update", "extension-update"}
MARKER = "install-manifest.txt"
HEADER = "EIDOS ENGINE managed installation v1"


def managed_root():
    return local_appdata() / "Programs/EIDOS ENGINE"


def allowed(relative, category):
    if not isinstance(relative, str) or not all(SEGMENT.fullmatch(p) and not p.endswith(".") and not PureWindowsPath(p).is_reserved() for p in relative.split("/")):
        return False
    suffix = Path(relative).suffix
    if category == "engine-update":
        return (relative.startswith(("eidos_engine/", "tools/eidos/")) and relative != "eidos_engine/_edition.py"
                and suffix in {".py", ".json", ".sql", ".txt"})
    return category == "extension-update" and relative.startswith("eidos-chrome/") and suffix in {".js", ".mjs", ".css", ".html", ".json"}


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(root):
    for directory in (root, *root.parents):
        if inspect(directory) is None:
            raise ValueError("Missing managed installation.")
    marker = root / MARKER
    info = inspect(marker)
    if info is None or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 4_000_000:
        raise ValueError("Invalid managed manifest.")
    raw = marker.read_bytes()
    lines = raw.decode("utf-8").splitlines()
    if not lines or lines[0] != HEADER:
        raise ValueError("Unknown managed installation.")
    files = {}
    identities = set()
    for line in lines[1:]:
        checksum, relative = line.split("|", 1)
        parts = relative.split("/")
        if (not re.fullmatch("[0-9a-f]{64}", checksum) or relative.casefold() in identities or relative.casefold() == MARKER or
                any(not p or p in (".", "..") or p.endswith((".", " ")) or ":" in p or "\\" in p or PureWindowsPath(p).is_reserved() for p in parts)):
            raise ValueError("Invalid manifest entry.")
        identities.add(relative.casefold())
        files[relative] = checksum
    if not {"EIDOS ENGINE.exe", "runtime/python.exe", "eidos_engine/__main__.py", "distribution-manifest.json", "eidos_engine/_edition.py"} <= files.keys():
        raise ValueError("Incomplete managed installation.")
    seen = set()
    def walk(directory):
        for path in directory.iterdir():
            info = inspect(path)
            relative = path.relative_to(root).as_posix()
            if info is None:
                raise ValueError("Managed file disappeared: " + relative)
            if stat.S_ISDIR(info.st_mode):
                if not any(n.startswith(relative + "/") for n in files):
                    raise ValueError("Unexpected managed directory: " + relative)
                walk(path)
            elif relative == MARKER:
                continue
            elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or relative not in files or file_hash(path) != files[relative]:
                raise ValueError("Managed file mismatch: " + relative)
            else:
                seen.add(relative)
    walk(root)
    if seen != files.keys():
        raise ValueError("Missing managed files.")
    if (root / "eidos_engine/_edition.py").read_bytes() != b"EDITION = 'dev'\n":
        raise PermissionError("Developer edition required.")
    return digest(raw), files


def review(access, root, raw):
    access.require()
    if root.resolve() != managed_root().resolve():
        raise PermissionError("Managed DEV installation required.")
    if len(raw) > MAX_PACKAGE_BYTES:
        raise ValueError("Package exceeds limit.")
    package = parse_package(raw)
    category = package["category"]
    if category not in CATEGORIES:
        raise ValueError("Unknown product package category.")
    manifest, files = inventory(root)
    rows = []
    seen = set()
    inverse = []
    for entry in package["files"]:
        relative = entry["path"]
        if relative in seen or not allowed(relative, category) or relative not in files or "create" in entry:
            raise ValueError("Only existing, allowed product files may be replaced: " + relative)
        seen.add(relative)
        old = (root / relative).read_bytes()
        if digest(old) != entry["before"] or files[relative] != entry["before"]:
            raise ValueError("Product source conflict: " + relative)
        new = replaced(old, entry["replace"])
        if not new or digest(new) != entry["after"]:
            raise ValueError("Product result hash mismatch: " + relative)
        detail = validate(new, relative)
        if relative == "eidos-chrome/manifest.json":
            previous, following = json.loads(old), json.loads(new)
            if {k:v for k,v in previous.items() if k != "version"} != {k:v for k,v in following.items() if k != "version"}:
                raise ValueError("Manifest permission or configuration changes require a full installer.")
        # Whole-file inverse is safe for exact hashes, with preserved EOL via replaced().
        inverse.append({"path": relative, "before": digest(new), "after": digest(old), "replace": [{"old": new.decode("utf-8").replace("\r\n", "\n"), "new": old.decode("utf-8").replace("\r\n", "\n")}]})
        rows.append(FileCheck(relative, "READY", detail, old, new))
    rollback = dict(package, id="rollback-" + uuid.uuid4().hex, name="Roll back " + package["name"], files=inverse)
    rollback_raw = json.dumps(rollback, ensure_ascii=False).encode("utf-8")
    if len(rollback_raw) > MAX_PACKAGE_BYTES:
        raise ValueError("Inverse package exceeds size limit; use a smaller update.")
    parse_package(rollback_raw)
    for row, inverse_entry in zip(rows, inverse):
        if replaced(row.after, inverse_entry["replace"]) != row.before:
            raise ValueError("Inverse package could not be verified.")
    return rows, digest(raw + manifest.encode("ascii")), rollback_raw, manifest, files


def pending_paths(root):
    return root.with_name(root.name + ".pending-product"), root.with_name(root.name + ".pending-product.ticket")


def pending_product_present(root):
    # A UI hint only. The recovery operation revalidates the actual objects.
    return root == managed_root() and any(os.path.lexists(path) for path in pending_paths(root))


def recovery_review(access, root):
    """Review only the managed DEV installation; never adopt pending code."""
    access.require()
    if root.resolve() != managed_root().resolve() or root != managed_root():
        raise PermissionError("Managed DEV installation required.")
    stage, ticket = pending_paths(root)
    stage_info, ticket_info = inspect(stage), inspect(ticket)
    if stage_info is None and ticket_info is None:
        return None
    active_manifest, _ = inventory(root)
    if stage_info is not None and not stat.S_ISDIR(stage_info.st_mode):
        raise ValueError("Unexpected pending product path.")
    if ticket_info is not None and (not stat.S_ISREG(ticket_info.st_mode) or ticket_info.st_nlink != 1):
        raise ValueError("Unexpected pending product ticket.")
    stage_manifest = None
    if stage_info is not None:
        try:
            stage_manifest, _ = inventory(stage)
        except (OSError, ValueError):
            pass  # An incomplete copy may be preserved, but never installed.
    raw = None
    fields = None
    if ticket_info is not None and 0 < ticket_info.st_size <= 4096:
        raw = ticket.read_bytes()
        try:
            candidate = raw.decode("ascii").splitlines()
            if (len(candidate) == 3 and all(re.fullmatch(r"[a-f0-9]{64}", part) for part in candidate[:2])
                    and re.fullmatch(r"[a-f0-9]{32}", candidate[2])):
                fields = candidate
        except UnicodeError:
            pass
    if stage_info is None and fields and active_manifest == fields[1]:
        state = "Product was published; only its ticket remains."
    elif stage_manifest and fields and active_manifest == fields[0] and stage_manifest == fields[1]:
        state = "Verified pending product update; publication did not complete."
    elif ticket_info is None:
        state = "Pending product copy without a ticket."
    elif stage_info is None:
        state = "Pending ticket without a product copy."
    else:
        state = "Incomplete or inconsistent product update."
    def stamp(info):
        return None if info is None else [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]
    signature = digest(json.dumps([active_manifest, stage_manifest, stamp(stage_info),
                                    stamp(ticket_info), digest(raw) if raw is not None else None]).encode("ascii"))
    return {"state": state, "paths": [path.name for path, info in ((stage, stage_info), (ticket, ticket_info)) if info is not None],
            "signature": signature}


def quarantine_pending_product(access, root, expected):
    review = recovery_review(access, root)
    if review is None or review["signature"] != expected:
        raise ValueError("Product recovery preview changed. Review again.")
    access.require()
    parent = root.parent.resolve(strict=True)
    # The recovered copy path must not be longer than the pending copy path.
    archive = root.parent / ("EIDOS-recovery-" + uuid.uuid4().hex[:8])
    if archive.parent.resolve(strict=True) != parent or inspect(archive) is not None:
        raise ValueError("Invalid product recovery destination.")
    archive.mkdir()
    moved = []
    try:
        for path in pending_paths(root):
            if path.name not in review["paths"]:
                continue
            if (inspect(path) is None or path.resolve(strict=True).parent != parent
                    or archive.resolve(strict=True).parent != parent):
                raise ValueError("Product recovery preview changed. Review again.")
            destination = archive / ("ticket" if path.name.endswith(".ticket") else "copy")
            if destination.parent.resolve(strict=True) != archive.resolve(strict=True) or inspect(destination) is not None:
                raise ValueError("Invalid product recovery destination.")
            # Same-volume rename, not recursive copy or removal.
            path.rename(destination)
            moved.append((path, destination))
    except (OSError, ValueError) as error:
        # If the second move fails, restore the first without overwriting anything.
        for path, destination in reversed(moved):
            try:
                if inspect(path) is not None or inspect(destination) is None or destination.resolve(strict=True).parent != archive.resolve(strict=True):
                    raise ValueError("Recovery path changed.")
                destination.rename(path)
            except (OSError, ValueError) as rollback_error:
                raise OSError("Product recovery partially moved files. Preserve: " + str(archive)) from rollback_error
        raise OSError("Product recovery stopped. Original files retained: " + str(archive)) from error
    return archive


def stage(access, root, raw, expected, *, workspace=None, source=None, source_identity=None):
    rows, signature, rollback, old_manifest, files = review(access, root, raw)
    if signature != expected:
        raise ValueError("Product preview changed. Preview again.")
    stage_root, ticket = pending_paths(root)
    if inspect(stage_root) is not None or inspect(ticket) is not None:
        raise ValueError("An unfinished product update exists. Keep it for recovery.")
    access.require()
    stage_root.mkdir()
    changes = {row.path:row.after for row in rows}
    for relative, checksum in files.items():
        target = stage_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        installed_source = root / relative
        if file_hash(installed_source) != checksum:
            raise ValueError("Installation changed during staging.")
        if relative in changes:
            target.write_bytes(changes[relative])
        else:
            shutil.copyfile(installed_source, target)
    distribution = stage_root / "distribution-manifest.json"
    doc = json.loads(distribution.read_bytes())
    for relative in changes:
        if relative in doc:
            doc[relative] = file_hash(stage_root / relative)
    distribution.write_bytes((json.dumps(doc, indent=2) + "\n").encode("utf-8"))
    marker = stage_root / MARKER
    marker.write_bytes((HEADER + "\n" + "".join(file_hash(stage_root / rel) + "|" + rel + "\n" for rel in sorted(files))).encode("utf-8"))
    new_manifest, _ = inventory(stage_root)
    if inventory(root)[0] != old_manifest:
        raise ValueError("Installation changed during staging.")
    archive = local_appdata() / "EIDOS" / "product-updates" / uuid.uuid4().hex
    for parent in archive.parents:
        inspect(parent)
    archive.mkdir(parents=True)
    (archive / "package.eidos.json").write_bytes(raw)
    (archive / "rollback.eidos.json").write_bytes(rollback)
    if workspace is not None and source is not None and source_identity is not None:
        workspace = require_project_path(workspace)
        if working_delivery(workspace, source, product=True):
            receipt = {"workspace": str(workspace), "source": str(source),
                       "identity": [source_identity.st_dev, source_identity.st_ino],
                       "manifest_sha256": new_manifest, "package_sha256": digest(raw)}
            verified_archive_file(archive / "delivery-pending.json",
                                  (json.dumps(receipt, sort_keys=True) + "\n").encode())
    access.require()
    with ticket.open("x", encoding="ascii", newline="\n") as stream:
        stream.write(old_manifest + "\n" + new_manifest + "\n" + archive.name + "\n")
    return archive / "rollback.eidos.json"


def finalize_deliveries(root, workspace):
    """Archive only after managed publication is proven, including restart recovery."""
    messages = []
    base = local_appdata() / "EIDOS" / "product-updates"
    if root != managed_root() or not inspect_directory(base) or any(os.path.lexists(p) for p in pending_paths(root)):
        return messages
    marker = root / MARKER
    if inspect(marker) is None:
        return messages
    current_manifest = file_hash(marker)
    workspace = require_project_path(workspace)
    for folder in sorted(base.iterdir()):
        try:
            if not re.fullmatch(r"[a-f0-9]{32}", folder.name) or not inspect_directory(folder):
                continue
            receipt_path = folder / "delivery-pending.json"
            if inspect(folder / "delivery-completed.json") is not None:
                continue
            if inspect(receipt_path) is None:
                # Bootstrap: the old engine did not record the selected path.
                # Recognize only the one named migration package, with exact archived bytes.
                source = workspace / "update_eidos_archive_lifecycle_engine.eidos.json"
                info = inspect(source)
                archived = folder / "package.eidos.json"
                archived_info = inspect(archived)
                if (info is None or archived_info is None or not stat.S_ISREG(info.st_mode)
                        or not stat.S_ISREG(archived_info.st_mode) or info.st_nlink != 1
                        or archived_info.st_nlink != 1 or info.st_size > MAX_PACKAGE_BYTES
                        or archived_info.st_size != info.st_size):
                    continue
                candidate = source.read_bytes()
                if candidate != archived.read_bytes() or parse_package(candidate)["id"] != "eidos-archive-lifecycle-engine":
                    continue
                receipt = {"workspace": str(workspace), "source": str(source),
                           "identity": [info.st_dev, info.st_ino], "manifest_sha256": current_manifest,
                           "package_sha256": digest(candidate)}
            else:
                if receipt_path.stat().st_size > 8192:
                    raise ValueError("Invalid product archive receipt.")
                receipt = json.loads(receipt_path.read_bytes())
            if receipt["workspace"] != str(workspace) or receipt["manifest_sha256"] != current_manifest:
                continue
            source = Path(receipt["source"])
            if not working_delivery(workspace, source, product=True):
                raise ValueError("Invalid product delivery source.")
            for artifact in (folder / "package.eidos.json", folder / "rollback.eidos.json"):
                info = inspect(artifact)
                if info is None or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_PACKAGE_BYTES:
                    raise ValueError("Invalid archived product package.")
            raw = (folder / "package.eidos.json").read_bytes()
            rollback = (folder / "rollback.eidos.json").read_bytes()
            if digest(raw) != receipt["package_sha256"]:
                raise ValueError("Product delivery checksum changed.")
            package = parse_package(raw)
            parse_package(rollback)
            if package["category"] not in CATEGORIES or any(
                not allowed(row["path"], package["category"])
                or not inspect_directory((root / row["path"]).parent)
                or inspect(root / row["path"]) is None
                or file_hash(root / row["path"]) != row["after"] for row in package["files"]
            ):
                raise ValueError("Product publication could not be verified.")
            location, removed = project_delivery(workspace, "product", folder.name, source, raw,
                receipt["identity"], {"package_sha256": digest(raw), "original_name": source.name,
                "canonical_rollback": str(folder / "rollback.eidos.json"),
                "manifest_sha256": current_manifest}, rollback)
            if removed:
                verified_archive_file(folder / "delivery-completed.json",
                                      (json.dumps({"archive": str(location)}) + "\n").encode())
                messages.append("Archived product delivery: " + source.name)
            else:
                messages.append("Working package retained because it changed: " + source.name)
        except (OSError, ValueError, KeyError, TypeError) as error:
            messages.append("Product archive incomplete: " + str(error))
    return messages
