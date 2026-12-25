"""Register the EIDOS Chrome native host and relay its pairing request."""

import json
from multiprocessing import AuthenticationError
from multiprocessing.connection import Client
import os
from pathlib import Path
import re
import struct
import sys
from threading import Timer
import winreg

from .eidos_desktop_server import BRIDGE_REQUEST, PIPE_PREFIX, atomic_write, pairing_directory, valid_chrome_version


HOST = "com.theaion.eidos"
REGISTRY_KEY = r"Software\Google\Chrome\NativeMessagingHosts" + "\\" + HOST
EXTENSION_ID = re.compile(r"[a-p]{32}")
FRAME = struct.Struct("<I")
MAX_REQUEST = 256


def manifest_path(root):
    return pairing_directory(root) / "host.json"


def registered_value():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REGISTRY_KEY) as key:
            return winreg.QueryValue(key, None)
    except FileNotFoundError:
        return None


def register(root, extension_id, *, replace_registration=None):
    if not EXTENSION_ID.fullmatch(extension_id):
        raise ValueError("Enter the 32-character ID shown for EIDOS in chrome://extensions.")
    target = manifest_path(root)
    executable = Path(sys.executable).with_name("python.exe")
    if not executable.is_file():
        raise ValueError("Open EIDOS from its Windows Python environment.")
    # Chromium runs Windows batch shims through cmd.exe. Keep interpolated
    # paths literal and reject forms that could be interpreted by the shell.
    for path in (root, executable, target.parent):
        if not re.fullmatch(r"[A-Za-z0-9_ .:\\/-]+", str(path)):
            raise ValueError("Chrome pairing requires project and Python paths without shell metacharacters.")
    registered = registered_value()
    if replace_registration is not None:
        from ..infrastructure.eidos_setup import registration_status
        if registered != replace_registration or registration_status(target, registered)[0] != "other_eidos":
            raise ValueError("The previous EIDOS registration changed or is not recognized. Refresh setup.")
    elif registered and os.path.normcase(registered) != os.path.normcase(str(target)):
        raise ValueError("EIDOS Chrome is paired with another installation. Use Setup Wizard to review it.")
    target.parent.mkdir(parents=True, exist_ok=True)
    shim = target.with_name("chrome-host.cmd")
    # Chrome supplies a validated chrome-extension:// origin as the first argument.
    command = (
        '@echo off\r\nsetlocal DisableDelayedExpansion\r\n'
        f'cd /d "{root}" || exit /b 1\r\n'
        f'"{executable}" -E -s -B -m {__package__}.eidos_chrome_host "%~1"\r\n'
    )
    document = {
        "name": HOST, "description": "EIDOS ENGINE",
        "path": str(shim), "type": "stdio",
        "allowed_origins": [f"chrome-extension://{extension_id}/"],
    }
    atomic_write(shim, command.encode("ascii"))
    atomic_write(target, json.dumps(document).encode("ascii"))
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REGISTRY_KEY) as key:
        try:
            current = winreg.QueryValue(key, None)
        except FileNotFoundError:
            current = None
        if (current or None) != (registered or None):
            raise ValueError("Chrome registration changed during setup. Refresh and retry.")
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, str(target))


def unregister(root):
    target = manifest_path(root)
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REGISTRY_KEY, 0,
                            winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as key:
            registered = winreg.QueryValue(key, None)
            if registered and os.path.normcase(registered) != os.path.normcase(str(target)):
                raise ValueError("The Chrome registration belongs to another workspace.")
            winreg.DeleteValue(key, "")
    except FileNotFoundError:
        pass
    target.unlink(missing_ok=True)


def reply(root, origin, stream):
    target = manifest_path(root)
    configuration = json.loads(target.read_bytes())
    # Check Chrome's registered identity again before using the server bridge.
    if origin not in configuration["allowed_origins"]:
        raise ValueError("Invalid origin.")
    head = stream.read(FRAME.size)
    if len(head) != FRAME.size:
        raise ValueError("Invalid request.")
    size, = FRAME.unpack(head)
    if not 0 < size <= MAX_REQUEST:
        raise ValueError("Invalid request.")
    raw = stream.read(size)
    if len(raw) != size:
        raise ValueError("Invalid request.")
    request = json.loads(raw)
    bridge_request = BRIDGE_REQUEST
    if request != {"action": "get_connection"}:
        if (not isinstance(request, dict) or set(request) != {"action", "version"}
                or request["action"] != "get_connection" or not valid_chrome_version(request["version"])):
            raise ValueError("Invalid request.")
        match = re.fullmatch(r"chrome-extension://([a-p]{32})/", origin)
        if not match:
            raise ValueError("Invalid origin.")
        bridge_request = json.dumps({"extension_id": match[1], "version": request["version"]}).encode("ascii")
    endpoint = json.loads(target.with_name("active.json").read_bytes())
    pipe = endpoint["pipe"]
    if not pipe.startswith(PIPE_PREFIX) or not re.fullmatch(r"[a-f0-9]{32}", pipe[len(PIPE_PREFIX):]):
        raise ValueError("Invalid bridge address.")
    if not re.fullmatch(r"[a-f0-9]{64}", endpoint["key"]):
        raise ValueError("Invalid bridge credential.")
    with Client(pipe, family="AF_PIPE", authkey=bytes.fromhex(endpoint["key"])) as client:
        client.send_bytes(bridge_request)
        if not client.poll(2):
            raise OSError("EIDOS server did not respond.")
        return client.recv_bytes(512)


def main():
    import msvcrt

    for stream in (sys.stdin, sys.stdout):
        msvcrt.setmode(stream.fileno(), os.O_BINARY)
    # Limit the native process lifetime if the Windows pipe stalls.
    timeout = Timer(5, os._exit, args=(1,))
    timeout.daemon = True
    timeout.start()
    try:
        payload = reply(Path.cwd(), sys.argv[1], sys.stdin.buffer)
    except (OSError, ValueError, AuthenticationError, EOFError, IndexError, KeyError, TypeError, RecursionError):
        payload = b'{"error":"EIDOS is stopped or Chrome pairing is unavailable."}'
    finally:
        timeout.cancel()
    sys.stdout.buffer.write(FRAME.pack(len(payload)) + payload)
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
