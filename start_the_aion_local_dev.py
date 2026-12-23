"""Pair one Windows account and launch THE AION with local developer access."""

import argparse
import json
import msvcrt
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import urlopen
import webbrowser

from src.fable_realm.application.developer_authorization_code import issue_code


ROOT = Path(__file__).resolve().parent
PORT = 8501
ADDRESS = "127.0.0.1"
SHORTCUT_NAME = "THE AION — Local DEV.lnk"
ACCOUNT_ID = re.compile(r"[A-Za-z0-9._-]{1,128}")
SHORTCUT_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
$desktop = $env:FABLE_SHORTCUT_DIRECTORY
if (-not $desktop) { $desktop = $shell.SpecialFolders.Item('Desktop') }
if (-not (Test-Path -LiteralPath $desktop -PathType Container)) {
    throw 'The Windows Desktop folder does not exist.'
}
$path = Join-Path $desktop $env:FABLE_SHORTCUT_NAME
$shortcut = $shell.CreateShortcut($path)
$description = 'Launch THE AION in local developer mode'
if ((Test-Path -LiteralPath $path) -and $shortcut.Description -ne $description) {
    throw 'An unrelated shortcut already uses this name.'
}
$shortcut.TargetPath = $env:FABLE_SHORTCUT_TARGET
$shortcut.Arguments = $env:FABLE_SHORTCUT_ARGUMENTS
$shortcut.WorkingDirectory = $env:FABLE_SHORTCUT_ROOT
$shortcut.Description = $description
$shortcut.Save()
"""


def profile_path(root):
    local_data = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    if not local_data.is_absolute():
        raise ValueError("LOCALAPPDATA must be an absolute path.")
    path = (local_data / "FableRealm/dev/owner.json").resolve()
    if path.is_relative_to(root.resolve()):
        raise ValueError("Keep the local developer profile outside the repository.")
    return path


def validate_owner(value):
    if not isinstance(value, str) or not ACCOUNT_ID.fullmatch(value):
        raise ValueError("Enter the internal account ID shown in ACCOUNT.")
    return value


def load_owner(path):
    try:
        with path.open("rb") as stream:
            raw = stream.read(1025)
    except FileNotFoundError:
        return None
    if len(raw) > 1024:
        raise ValueError("The local developer profile is invalid. Run --replace-owner to replace it.")
    try:
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict) or set(data) != {"account_id"}:
            raise ValueError
        return validate_owner(data["account_id"])
    except (ValueError, RecursionError):
        raise ValueError("The local developer profile is invalid. Run --replace-owner to replace it.") from None


def save_owner(path, account_id, *, replace=False):
    validate_owner(account_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".dev-profile-", dir=path.parent) as temp:
        staged = Path(temp) / path.name
        staged.write_text(json.dumps({"account_id": account_id}) + "\n", encoding="utf-8")
        if replace:
            os.replace(staged, path)
        else:
            # On Windows rename fails if another setup already published an owner.
            staged.rename(path)


def create_shortcut(root, *, desktop=None):
    launcher = root / Path(__file__).name
    environment = dict(
        os.environ,
        FABLE_SHORTCUT_DIRECTORY=str(desktop) if desktop is not None else "",
        FABLE_SHORTCUT_NAME=SHORTCUT_NAME,
        FABLE_SHORTCUT_TARGET=sys.executable,
        FABLE_SHORTCUT_ARGUMENTS=subprocess.list2cmdline([str(launcher)]),
        FABLE_SHORTCUT_ROOT=str(root),
    )
    powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run(
        [str(powershell), "-NoProfile", "-NonInteractive", "-Command", SHORTCUT_SCRIPT],
        env=environment, capture_output=True, text=True, errors="replace", timeout=15,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Windows could not create the DEV shortcut.")


def local_environment(account_id):
    environment = dict(os.environ, FABLE_REALM_ENV="local")
    environment.pop("FABLE_REALM_DEV_ACCOUNT_ID", None)
    if account_id is not None:
        environment["FABLE_REALM_DEV_ACCOUNT_ID"] = validate_owner(account_id)
    return environment


def require_free_port(port):
    with socket.socket() as connection:
        connection.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            connection.bind((ADDRESS, port))
        except OSError as error:
            if error.winerror in (10048, 10013):
                raise RuntimeError(
                    f"Cannot listen on localhost:{port}. If Streamlit is already running, "
                    "press Ctrl+C in the terminal that started it, then reopen THE AION — Local DEV."
                ) from error
            raise


def show_authorization_code(code):
    if sys.stdout.isatty():
        print(f"One-time DEV authorization code: {code} (valid for 5 minutes from issuance).", flush=True)
    else:
        print("Open the Local DEV shortcut in a terminal to see the authorization code.", flush=True)


def send_authorization_code(stream, challenge):
    stream.write(json.dumps(challenge).encode("ascii") + b"\n")
    stream.flush()


def issue_unused_code(issued_codes):
    challenge = issue_code()
    while challenge[0] in issued_codes:
        challenge = issue_code()
    issued_codes.add(challenge[0])
    return challenge


def renewal_key_pressed(*, open_eidos=None):
    if not msvcrt.kbhit():
        return False
    key = msvcrt.getwch()
    if key in ("\x00", "\xe0"):
        msvcrt.getwch()
        return False
    if key.lower() == "e" and open_eidos is not None:
        open_eidos()
    return key.lower() == "n"


def renewal_console_available():
    return sys.stdin.isatty() and sys.stdout.isatty()


def launch_eidos(root):
    from src.fable_realm.ui.eidos_desktop import open_desktop

    return open_desktop(root)


def wait_for_server(server, issued_codes, root):
    if not renewal_console_available():
        return server.wait()
    print("Press E to open EIDOS ENGINE. Press Ctrl+C to stop THE AION.", flush=True)
    if server.stdin is not None:
        print("Press N for a new DEV code.", flush=True)
    eidos = None

    def open_eidos():
        nonlocal eidos
        if eidos is None or eidos.poll() is not None:
            try:
                eidos = launch_eidos(root)
            except (ImportError, OSError, RuntimeError) as error:
                print(f"EIDOS ENGINE could not start: {error}", file=sys.stderr, flush=True)

    while server.poll() is None:
        renew = renewal_key_pressed(open_eidos=open_eidos)
        if renew and server.stdin is not None:
            challenge = issue_unused_code(issued_codes)
            send_authorization_code(server.stdin, challenge)
            show_authorization_code(challenge[0])
        time.sleep(0.1)
    return server.returncode


def launch(root, account_id, port=PORT):
    require_free_port(port)
    if account_id is None:
        print("Developer profile: not configured. Sign in with Google and open ACCOUNT to get your internal ID.")
        print(r"Then stop the server with Ctrl+C and run: python .\start_the_aion_local_dev.py --setup", flush=True)
    else:
        print("Developer profile: configured. Sign in with the paired Google account.", flush=True)
    challenge = None
    issued_codes = set()
    command = [sys.executable, "-m", "streamlit"]
    if account_id is not None:
        challenge = issue_unused_code(issued_codes)
        command = [
            sys.executable, "-c",
            "from src.fable_realm.application.developer_authorization_code import serve_with_launcher_code; serve_with_launcher_code()",
        ]
    command += [
        "run", "main.py",
        "--server.address", ADDRESS, "--server.port", str(port),
        "--browser.serverAddress", "localhost", "--server.headless", "true",
    ]
    stdin = subprocess.PIPE if challenge is not None else None
    with subprocess.Popen(command, cwd=root, env=local_environment(account_id), stdin=stdin) as server:
        try:
            if challenge is not None:
                send_authorization_code(server.stdin, challenge)
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                if server.poll() is not None:
                    raise RuntimeError("Streamlit stopped before startup. Check the console output.")
                try:
                    with urlopen(f"http://{ADDRESS}:{port}/_stcore/health", timeout=1) as response:
                        if response.status == 200:
                            break
                except (URLError, TimeoutError):
                    time.sleep(0.2)
            else:
                raise RuntimeError("Streamlit did not become ready.")
            browser_url = f"http://localhost:{port}"
            print(f"Open {browser_url}. Press Ctrl+C in this window to stop the server.", flush=True)
            if challenge is not None:
                show_authorization_code(challenge[0])
                del challenge
            webbrowser.open(browser_url)
            return wait_for_server(server, issued_codes, root)
        except KeyboardInterrupt:
            return 0
        finally:
            if server.stdin is not None:
                server.stdin.close()
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait(timeout=5)


def configure_owner(root, profile, *, replace=False):
    if not replace and load_owner(profile) is not None:
        create_shortcut(root)
        print("Developer account already paired. Desktop shortcut verified.")
        return
    prompt = "New internal account ID from ACCOUNT: " if replace else "Internal account ID from ACCOUNT: "
    owner = validate_owner(input(prompt).strip())
    create_shortcut(root)
    try:
        save_owner(profile, owner, replace=replace)
    except FileExistsError:
        raise ValueError("An owner was already saved. Run --setup to repair the shortcut.") from None
    print(f"Developer account paired. Open {SHORTCUT_NAME.removesuffix('.lnk')} from the Desktop.")
    print("If the server is running, stop it with Ctrl+C before reopening the shortcut.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--eidos", action="store_true", help="open EIDOS ENGINE without starting THE AION")
    actions.add_argument("--setup", action="store_true", help="pair once or repair the Desktop shortcut")
    actions.add_argument("--replace-owner", action="store_true", help="replace the saved account explicitly")
    args = parser.parse_args()
    if os.name != "nt":
        raise RuntimeError("This launcher is for Windows.")
    if args.eidos:
        try:
            launch_eidos(ROOT)
        except ImportError as error:
            raise RuntimeError("Install the EIDOS desktop package first.") from error
        return 0
    profile = profile_path(ROOT)
    if args.setup or args.replace_owner:
        configure_owner(ROOT, profile, replace=args.replace_owner)
        return 0
    return launch(ROOT, load_owner(profile), PORT)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(0) from None
    except (OSError, ValueError, RuntimeError, EOFError, subprocess.SubprocessError) as error:
        print(f"Local DEV: {error}", file=sys.stderr)
        raise SystemExit(1) from None
