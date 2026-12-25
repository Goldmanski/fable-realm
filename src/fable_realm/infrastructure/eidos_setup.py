"""Read-only setup diagnostics and explicitly approved local configuration."""
import json
import hashlib
import stat
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
from tempfile import NamedTemporaryFile

from tools.eidos.history import repository_key
from tools.eidos.storage import local_appdata, storage_locations, storage_root
from tools.eidos import storage_migration

EXTENSION_ID = re.compile(r"[a-p]{32}")
ORIGIN = re.compile(r"chrome-extension://([a-p]{32})/")
PAIR_KEY = re.compile(r"[0-9a-f]{24}")


def receipt_path(root):
    return local_appdata() / "EIDOS" / "setup" / (repository_key(root) + ".json")


def review_settings(root):
    path = receipt_path(root)
    if storage_migration.checked(path) is None:
        return None
    data = read_json(path, limit=1024)
    if (not isinstance(data, dict) or set(data) != {"version", "setup", "auto_start"}
            or type(data["version"]) is not int or data["version"] != 1
            or data["setup"] != "reviewed" or type(data["auto_start"]) is not bool):
        raise ValueError("An unknown setup record already exists.")
    return data


def setup_reviewed(root):
    try:
        return review_settings(root) is not None
    except (OSError, ValueError):
        return False


def auto_start_enabled(root):
    try:
        settings = review_settings(root)
        return bool(settings and settings["auto_start"])
    except (OSError, ValueError):
        return False


def record_review(root, *, auto_start=False):
    if type(auto_start) is not bool:
        raise ValueError("Invalid auto-start setting.")
    path = receipt_path(root)
    original = review_settings(root)
    data = {"version": 1, "setup": "reviewed", "auto_start": auto_start}
    if original == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(data, separators=(",", ":")) + "\n").encode("utf-8")
    if original is None:
        with path.open("xb") as stream:
            stream.write(raw)
        return
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if review_settings(root) != original:
            raise ValueError("Setup settings changed. Refresh and retry.")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def environment():
    python_ok = os.name == "nt" and sys.version_info >= (3, 11)
    git = shutil.which("git")
    git_version = None
    if git:
        try:
            result = subprocess.run([git, "--version"], capture_output=True, text=True,
                                    timeout=4, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if result.returncode == 0 and result.stdout.startswith("git version "):
                git_version = result.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    return python_ok, sys.version.split()[0], git_version


def storage_status():
    try:
        legacy, target = storage_locations()
        active = storage_root()
        return ("ready" if active == target else "legacy"), active
    except (OSError, ValueError) as error:
        return "blocked", str(error)


def storage_plan():
    source, target = storage_locations()
    storage_migration.ensure_destination(target)
    return source, target, storage_migration.inventory(source)


def port_status(port=8765, *, running_here=False):
    if running_here:
        return "here"
    try:
        with socket.socket() as guard:
            if os.name == "nt":
                guard.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            guard.bind(("127.0.0.1", port))
        return "free"
    except OSError as error:
        if getattr(error, "winerror", None) == 10048 or error.errno in (98, 10048):
            return "occupied"
        return "unavailable"


def read_json(path, limit=65536):
    info = storage_migration.checked(path)
    if info is None or not path.is_file() or info.st_size > limit:
        return None
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        return None
    return json.loads(raw)


def known_pairing_path(path):
    if not path.is_absolute() or path.name != "host.json" or not PAIR_KEY.fullmatch(path.parent.name):
        return False
    local = local_appdata()
    return path.parent.parent in (local / "FableRealm/eidos-chrome", local / "EIDOS/chrome")


def manifest_identity(path):
    """Only recognize this product's own native-host records, never arbitrary registry paths."""
    try:
        if not known_pairing_path(path):
            return None
        doc = read_json(path)
        if not isinstance(doc, dict):
            return None
        if doc.get("name") != "com.theaion.eidos" or doc.get("type") != "stdio":
            return None
        if doc.get("path") != str(path.with_name("chrome-host.cmd")):
            return None
        origins = doc.get("allowed_origins")
        if not isinstance(origins, list) or len(origins) != 1 or not isinstance(origins[0], str):
            return None
        match = ORIGIN.fullmatch(origins[0])
        return match.group(1) if match else None
    except (OSError, ValueError):
        return None


def configured_extensions():
    """Recover IDs from known EIDOS host records, even with an empty registry."""
    local = local_appdata()
    identities = set()
    for directory in (local / "FableRealm/eidos-chrome", local / "EIDOS/chrome"):
        try:
            if storage_migration.checked(directory) is None:
                continue
            for child in directory.iterdir():
                if PAIR_KEY.fullmatch(child.name):
                    identity = manifest_identity(child / "host.json")
                    if identity:
                        identities.add(identity)
        except (OSError, ValueError):
            continue
    return identities


def chrome_executable():
    for variable in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        value = os.environ.get(variable)
        if value:
            path = Path(value) / "Google/Chrome/Application/chrome.exe"
            if path.is_file():
                return path
    return None


def unpacked_windows_id(path):
    """Chromium's path-derived identity for a keyless Windows extension."""
    value = str(path)
    if not re.match(r"^[A-Za-z]:\\", value):
        raise ValueError("An absolute Windows extension path is required.")
    value = value[0].upper() + value[1:]
    return hashlib.sha256(value.encode("utf-16le")).hexdigest()[:32].translate(
        str.maketrans("0123456789abcdef", "abcdefghijklmnop"))


def managed_extension(root):
    """Read the verified managed unpacked manifest, never Chrome profile preferences."""
    if root != local_appdata() / "Programs/EIDOS ENGINE":
        return None
    marker = root / "install-manifest.txt"
    path = root / "eidos-chrome" / "manifest.json"
    for file, limit in ((marker, 4_000_000), (path, 65536)):
        info = storage_migration.checked(file)
        if info is None or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
            return None
    lines = marker.read_text(encoding="utf8").splitlines()
    raw = path.read_bytes()
    entry = hashlib.sha256(raw).hexdigest() + "|eidos-chrome/manifest.json"
    if not lines or lines[0] != "EIDOS ENGINE managed installation v1" or lines.count(entry) != 1:
        return None
    doc = json.loads(raw)
    if (not isinstance(doc, dict) or doc.get("name") != "EIDOS - ChatGPT / Claude"
            or doc.get("manifest_version") != 3 or "key" in doc
            or doc.get("background") != {"type": "module", "service_worker": "background.mjs"}
            or not isinstance(doc.get("optional_permissions"), list)
            or "nativeMessaging" not in doc["optional_permissions"]
            or not isinstance(doc.get("version"), str)
            or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,3}", doc["version"])):
        return None
    return unpacked_windows_id(path.parent), doc["version"]


def installed_extensions():
    """Inspect only extension manifests in standard Chrome profiles, not browsing data."""
    chrome = local_appdata() / "Google/Chrome/User Data"
    candidates = {}
    try:
        if storage_migration.checked(chrome) is None:
            return candidates
        for profile in chrome.iterdir():
            if profile.name != "Default" and not re.fullmatch(r"Profile [0-9]+", profile.name):
                continue
            extensions = profile / "Extensions"
            try:
                if storage_migration.checked(extensions) is None:
                    continue
                for folder in extensions.iterdir():
                    if not EXTENSION_ID.fullmatch(folder.name):
                        continue
                    if storage_migration.checked(folder) is None or not folder.is_dir():
                        continue
                    for version in folder.iterdir():
                        try:
                            doc = read_json(version / "manifest.json")
                            if (isinstance(doc, dict) and doc.get("name") == "EIDOS - ChatGPT / Claude"
                                    and doc.get("manifest_version") == 3
                                    and doc.get("background") == {"type": "module", "service_worker": "background.mjs"}
                                    and isinstance(doc.get("optional_permissions"), list)
                                    and "nativeMessaging" in doc["optional_permissions"]):
                                candidates.setdefault(folder.name, set()).add(str(doc.get("version", "?")))
                        except (OSError, ValueError, TypeError):
                            continue
            except (OSError, ValueError):
                continue
    except (OSError, ValueError):
        pass
    return candidates


def registration_status(target, registered):
    own_id = manifest_identity(target)
    if not registered:
        return ("missing", own_id)
    if not isinstance(registered, str):
        return ("unknown", None)
    if os.path.normcase(registered) == os.path.normcase(str(target)):
        return ("registered" if own_id else "damaged", own_id)
    old_id = manifest_identity(Path(registered))
    return ("other_eidos", old_id) if old_id else ("unknown", None)
