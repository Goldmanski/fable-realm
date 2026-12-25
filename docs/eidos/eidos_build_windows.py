"""Build the developer Windows installer locally; no network, signing or user writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
DOCS = Path(__file__).resolve().parent
RUNTIME_FILES = (
    "python.exe", "pythonw.exe", "python311.dll", "python3.dll", "LICENSE_PYTHON.txt",
    "vcruntime140.dll", "vcruntime140_1.dll", "vcruntime140_threads.dll", "msvcp140.dll",
    "msvcp140_1.dll", "msvcp140_2.dll", "msvcp140_atomic_wait.dll",
    "msvcp140_codecvt_ids.dll", "zlib.dll",
)
DLL_FILES = ("libbz2.dll", "liblzma.dll", "ffi-8.dll", "ffi-7.dll", "ffi.dll",
             "libcrypto-3-x64.dll", "libssl-3-x64.dll", "sqlite3.dll", "tcl86t.dll", "tk86t.dll")
COMPONENTS = {"python", "tk", "sqlite", "openssl", "libffi", "xz", "bzip2",
              "zlib", "libzlib", "vs2015_runtime", "vc14_runtime"}


def safe_extract(archive, target, prefix=None):
    seen = set()
    with ZipFile(archive) as source:
        for member in source.infolist():
            name = member.filename
            relative = PurePosixPath(name)
            if (relative.is_absolute() or "\\" in name or ":" in name or
                    any(part in ("", ".", "..") or part.endswith((".", " ")) for part in name.rstrip("/").split("/")) or
                    (prefix is not None and relative.parts[0] != prefix) or
                    stat.S_ISLNK(member.external_attr >> 16)):
                raise ValueError(f"Unsafe archive member: {name}")
            key = name.rstrip("/").casefold()
            if key in seen:
                raise ValueError(f"Duplicate archive entry: {name}")
            seen.add(key)
            if not member.is_dir():
                file = target.joinpath(*relative.parts)
                file.parent.mkdir(parents=True, exist_ok=True)
                with source.open(member) as content, file.open("xb") as output:
                    shutil.copyfileobj(content, output)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def ignored(directory, names):
    return {name for name in names if name in {
        "site-packages", "__pycache__", "test", "tests", "ensurepip", "idlelib",
        "turtledemo", "venv", "lib2to3", "distutils"
    } or name.endswith((".pyc", ".pyo", ".pdb", ".pth"))}


def copy_runtime(source, cache, target):
    """Allowlisted Python 3.11 Windows runtime, without third-party site-packages."""
    target.mkdir()
    for name in RUNTIME_FILES:
        shutil.copyfile(source / name, target / name)
    for name in DLL_FILES:
        shutil.copyfile(source / "Library/bin" / name, target / name)
    shutil.copytree(source / "Lib", target / "Lib", ignore=ignored)
    shutil.copytree(source / "DLLs", target / "DLLs", ignore=lambda d, names: {
        n for n in names if n.startswith(("_test", "xxlimited", "_ctypes_test")) or n.endswith(".pdb")
    })
    for name in ("tcl8", "tcl8.6", "tk8.6"):
        shutil.copytree(source / "Library/lib" / name, target / "Library/lib" / name, ignore=ignored)
    notices = target / "licenses"
    notices.mkdir()
    versions = []
    for record in sorted((source / "conda-meta").glob("*.json")):
        data = json.loads(record.read_text(encoding="utf-8"))
        if data.get("name") not in COMPONENTS:
            continue
        versions.append({k: data.get(k) for k in ("name", "version", "build", "license")})
        cached = cache / record.stem / "info/licenses"
        if cached.is_dir():
            shutil.copytree(cached, notices / record.stem)
    python = next((v for v in versions if v["name"] == "python"), None)
    if not python or not python["version"].startswith("3.11."):
        raise ValueError("This developer build requires the selected Conda Python 3.11 runtime.")
    (target / "runtime-components.json").write_text(json.dumps(versions, indent=2), encoding="utf-8")


def compile_csharp(csc, sources, output, icon, resource=None):
    command = [str(csc), "/nologo", "/target:winexe", "/platform:x64", "/optimize+",
               "/r:System.Windows.Forms.dll", "/r:System.Drawing.dll", "/r:System.Core.dll", "/r:Microsoft.CSharp.dll",
               "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll",
               "/out:" + str(output), "/win32icon:" + str(icon)]
    if resource:
        command.append("/resource:" + str(resource) + ",eidos.payload.zip")
    subprocess.run(command + [str(p) for p in sources], check=True)


def build(runtime, cache, output, work, *, edition="user"):
    sys.path.insert(0, str(ROOT))
    from src.fable_realm.infrastructure.eidos_distribution import export_distribution
    source = export_distribution(ROOT, work / "standalone.zip", edition=edition)
    app = work / "payload"
    app.mkdir()
    safe_extract(source, app)
    source_manifest = json.loads((app / "distribution-manifest.json").read_text(encoding="utf-8"))
    for name, digest in source_manifest.items():
        if sha(app / name) != digest:
            raise ValueError(f"Invalid source distribution: {name}")
    copy_runtime(runtime, cache, app / "runtime")
    safe_extract(app / "eidos-chrome-0.2.36.zip", app, "eidos-chrome")
    csc = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    sources = {}
    for name in ("ManagedInstall", "Launcher", "Installer"):
        path = work / (name + ".cs")
        path.write_text((DOCS / ("EIDOS_" + name + ".cs.txt")).read_text(encoding="utf-8"), encoding="utf-8-sig")
        sources[name] = path
    icon = app / "eidos-branding/eidos-engine.ico"
    compile_csharp(csc, (sources["ManagedInstall"], sources["Launcher"]), app / "EIDOS ENGINE.exe", icon)
    files = sorted(f for f in app.rglob("*") if f.is_file())
    manifest = "EIDOS ENGINE managed installation v1\n" + "".join(
        sha(f) + "|" + f.relative_to(app).as_posix() + "\n" for f in files)
    (app / "install-manifest.txt").write_bytes(manifest.encode("utf-8"))
    archive = work / "payload.zip"
    with ZipFile(archive, "x", ZIP_DEFLATED, compresslevel=6) as z:
        for f in sorted(app.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(app).as_posix())
    digest_source = work / "PayloadDigest.cs"
    digest_source.write_text('static class PayloadDigest { public const string Value = "' + sha(archive) + '"; }', encoding="ascii")
    result = work / "EIDOS-ENGINE-Setup.exe"
    compile_csharp(csc, (sources["ManagedInstall"], sources["Installer"], digest_source), result, icon, archive)
    with result.open("rb") as src, output.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    return sha(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=("user", "dev"), default="user")
    parser.add_argument("--runtime", required=True, type=Path)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    output = args.output.absolute()
    if output.suffix.lower() != ".exe" or output.exists():
        parser.error("Choose a new EXE path.")
    with tempfile.TemporaryDirectory(prefix="eidos-build-") as work:
        print(build(args.runtime.resolve(strict=True), args.cache.resolve(strict=True), output, Path(work), edition=args.edition))


if __name__ == "__main__":
    main()
