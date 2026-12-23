"""Start the Windows desktop viewer for the local EIDOS Engine."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

from ..infrastructure import eidos_reader as reader


MODULE = "src.fable_realm.ui.eidos_desktop"
SHORTCUT_NAME = "EIDOS ENGINE.lnk"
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


def desktop_command():
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    if not pythonw.is_file():
        raise RuntimeError("Run setup with the Windows Python interpreter used by THE AION.")
    return [str(pythonw), "-B", "-m", MODULE]


def create_shortcut(root, *, desktop=None):
    command = desktop_command()
    environment = dict(
        os.environ,
        EIDOS_SHORTCUT_DIRECTORY=str(desktop) if desktop is not None else "",
        EIDOS_SHORTCUT_NAME=SHORTCUT_NAME,
        EIDOS_SHORTCUT_DESCRIPTION=SHORTCUT_DESCRIPTION,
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
    parser.add_argument("--setup", action="store_true", help="create or repair the Desktop shortcut")
    args = parser.parse_args()
    if os.name != "nt":
        raise RuntimeError("The EIDOS desktop viewer is available on Windows.")
    if reader.ENGINE_VERSION is None:
        raise RuntimeError("EIDOS Engine is unavailable in this workspace.")
    root = reader.workspace_root(reader.WORKSPACE)
    from .eidos_desktop_window import show_window

    if args.setup:
        create_shortcut(root)
        print(f"Desktop shortcut ready: {SHORTCUT_NAME}")
    else:
        show_window(root)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, ImportError, subprocess.SubprocessError) as error:
        print(f"EIDOS ENGINE: {error}", file=sys.stderr)
        raise SystemExit(1) from None
