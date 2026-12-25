"""Start the Windows desktop viewer for the local EIDOS Engine."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

from ..infrastructure import eidos_reader as reader
from ..infrastructure.eidos_runtime import STANDALONE, installation_root


MODULE = __package__ + ".eidos_desktop"
UNINSTALL_EXIT = 32
SHORTCUT_NAME = "EIDOS ENGINE Standalone.lnk" if STANDALONE else "EIDOS ENGINE.lnk"
SHORTCUT_DESCRIPTION = "Open the local EIDOS Engine dashboard"
SHORTCUT_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
$desktop = $env:EIDOS_SHORTCUT_DIRECTORY
if (-not $desktop) { $desktop = $shell.SpecialFolders.Item('Desktop') }
if (-not (Test-Path -LiteralPath $desktop -PathType Container)) {
    throw 'The Windows Desktop folder does not exist.'
}
$path = Join-Path $desktop $env:EIDOS_SHORTCUT_NAME
$shortcut = $shell.CreateShortcut($path)
if ((Test-Path -LiteralPath $path) -and (
        $shortcut.Description -ne $env:EIDOS_SHORTCUT_DESCRIPTION -or
        $shortcut.WorkingDirectory -ne $env:EIDOS_SHORTCUT_ROOT)) {
    throw 'An unrelated shortcut already uses this name.'
}
$shortcut.TargetPath = $env:EIDOS_SHORTCUT_TARGET
$shortcut.Arguments = $env:EIDOS_SHORTCUT_ARGUMENTS
$shortcut.WorkingDirectory = $env:EIDOS_SHORTCUT_ROOT
$shortcut.Description = $env:EIDOS_SHORTCUT_DESCRIPTION
$shortcut.Save()
"""


def managed_launcher():
    root = installation_root()
    launcher = root / "EIDOS ENGINE.exe"
    if STANDALONE and (root / "install-manifest.txt").is_file() and launcher.is_file():
        return launcher
    return None


def can_request_uninstall():
    # The managed launcher owns the lifecycle and handles the exit request
    # after releasing its mutex. A source/CLI start cannot retire an install.
    return (managed_launcher() is not None and
            os.environ.get("EIDOS_MANAGED_LAUNCHER") == "1")


def desktop_command():
    launcher = managed_launcher()
    if launcher is not None:
        return [str(launcher)]
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    if not pythonw.is_file():
        raise RuntimeError("Run setup with the Windows Python interpreter used by EIDOS.")
    return [str(pythonw), "-E", "-s", "-B", "-m", MODULE]


def create_shortcut(root, *, desktop=None):
    command = desktop_command()
    managed = managed_launcher() is not None
    environment = dict(
        os.environ,
        EIDOS_SHORTCUT_DIRECTORY=str(desktop) if desktop is not None else "",
        EIDOS_SHORTCUT_NAME="EIDOS ENGINE 1.0.lnk" if managed else SHORTCUT_NAME,
        EIDOS_SHORTCUT_DESCRIPTION="EIDOS ENGINE 1.0" if managed else SHORTCUT_DESCRIPTION,
        EIDOS_SHORTCUT_TARGET=command[0],
        EIDOS_SHORTCUT_ARGUMENTS=subprocess.list2cmdline(command[1:]),
        EIDOS_SHORTCUT_ROOT=str(root),
    )
    powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run(
        [str(powershell), "-NoProfile", "-NonInteractive", "-Command", SHORTCUT_SCRIPT],
        env=environment, capture_output=True, text=True, errors="replace", timeout=15,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Windows could not create the EIDOS shortcut.")


def open_desktop(root):
    return subprocess.Popen(
        desktop_command(), cwd=root, stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    setup_mode = parser.add_mutually_exclusive_group()
    setup_mode.add_argument("--setup", action="store_true", help="create or repair the Desktop shortcut")
    setup_mode.add_argument("--wizard", action="store_true", help="open setup before choosing a project")
    if STANDALONE:
        setup_mode.add_argument("--resume", action="store_true", help="resume the last project after a managed update")
        parser.add_argument("--import-codex", type=Path, help="import one explicitly selected Codex JSONL session")
        parser.add_argument("--workspace", type=Path, help="Git root for the explicit Codex import")
        parser.add_argument("--workflow", choices=("legacy", "eidos"), default=None)
    args = parser.parse_args()
    if STANDALONE and args.import_codex is not None:
        if args.setup or args.wizard or args.resume or args.workspace is None:
            parser.error("--import-codex requires --workspace and cannot be combined with --setup")
        from tools.eidos.portable import project_root
        from tools.eidos.analytics.session_reader import import_session

        root = project_root(args.workspace.absolute())
        _, lines, pending, _, turns = import_session(root, args.import_codex.absolute(), args.workflow)
        print(f"Imported {lines} metadata lines; {turns} turns; {pending} pending.")
        return 0
    if STANDALONE and (args.workspace is not None or args.workflow is not None):
        parser.error("--workspace and --workflow require --import-codex")
    if STANDALONE and args.resume and not can_request_uninstall():
        parser.error("--resume requires the managed EIDOS launcher")
    if os.name != "nt":
        raise RuntimeError("The EIDOS desktop viewer is available on Windows.")
    if reader.ENGINE_VERSION is None:
        raise RuntimeError("EIDOS Engine is unavailable in this workspace.")
    root = installation_root() if STANDALONE else reader.workspace_root(reader.WORKSPACE)
    from .eidos_desktop_window import show_window

    if args.setup:
        create_shortcut(root)
        print(f"Desktop shortcut ready: {SHORTCUT_NAME}")
    else:
        return show_window(root, standalone=STANDALONE, force_setup=args.wizard,
                           resume=STANDALONE and args.resume) or 0
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, ImportError, subprocess.SubprocessError) as error:
        print(f"EIDOS ENGINE: {error}", file=sys.stderr)
        raise SystemExit(1) from None
