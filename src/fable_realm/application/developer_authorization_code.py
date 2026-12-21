"""Single-use approval for the paired account in one local Streamlit process."""

from hmac import compare_digest
import json
import os
import re
import runpy
from secrets import randbelow, token_urlsafe
import sys
from threading import Lock, Thread
from time import monotonic, sleep


CODE_LIFETIME_SECONDS = 300
MAX_ATTEMPTS = 3
_CODE_FORMAT = re.compile(r"[0-9]{6}")


def issue_code():
    return f"{randbelow(1_000_000):06d}", monotonic() + CODE_LIFETIME_SECONDS


class DeveloperAuthorizationCode:
    def __init__(self, owner, code, expires_at, *, clock=monotonic):
        self._owner = owner
        self._code = code
        self._expires_at = expires_at
        self._clock = clock
        self._attempts_left = MAX_ATTEMPTS
        self._grant = None
        self._revoked = False
        self._lock = Lock()

    def redeem(self, verified_account_id, candidate):
        """Check a server-verified account ID supplied by the UI authorization gate."""
        with self._lock:
            if verified_account_id != self._owner:
                return "denied", None
            if self._revoked:
                return "revoked", None
            if self._grant is not None:
                return "used", None
            if not self._attempts_left:
                return "locked", None
            if self._clock() >= self._expires_at:
                self._code = None
                return "expired", None
            if isinstance(candidate, str) and _CODE_FORMAT.fullmatch(candidate):
                if compare_digest(self._code, candidate):
                    self._grant = token_urlsafe(24)
                    self._code = None
                    return "accepted", self._grant
            self._attempts_left -= 1
            if not self._attempts_left:
                self._code = None
                return "locked", None
            return "invalid", None

    def grant_is_active(self, verified_account_id, grant):
        with self._lock:
            return (
                verified_account_id == self._owner
                and self._grant is not None
                and self._grant == grant
            )

    def revoke(self, verified_account_id):
        with self._lock:
            if verified_account_id == self._owner:
                self._revoked = True
                self._grant = None
                self._code = None


_current_code = None
_current_code_lock = Lock()


def redeem_developer_code(verified_account_id, candidate):
    """Redeem the challenge registered by the launcher in this server process."""
    with _current_code_lock:
        if _current_code is None:
            return "unavailable", None
        return _current_code.redeem(verified_account_id, candidate)


def developer_grant_is_active(verified_account_id, grant):
    with _current_code_lock:
        return _current_code is not None and _current_code.grant_is_active(verified_account_id, grant)


def revoke_developer_access(verified_account_id):
    # Invalidate the owner's grant and any unused code in this process.
    with _current_code_lock:
        if _current_code is not None:
            _current_code.revoke(verified_account_id)


def install_launcher_code(owner, line):
    global _current_code
    if len(line) > 128 or not line.endswith(b"\n"):
        raise ValueError("Incomplete launcher message.")
    code, expires_at = json.loads(line)
    if not isinstance(code, str) or not _CODE_FORMAT.fullmatch(code):
        raise ValueError("Invalid launcher code.")
    if type(expires_at) not in (int, float) or not 0 <= expires_at <= monotonic() + CODE_LIFETIME_SECONDS:
        raise ValueError("Invalid launcher code deadline.")
    with _current_code_lock:
        _current_code = DeveloperAuthorizationCode(owner, code, expires_at, clock=monotonic)


def make_pipe_reader(stream):
    import ctypes
    from ctypes import wintypes
    import msvcrt

    peek = ctypes.WinDLL("kernel32", use_last_error=True).PeekNamedPipe
    peek.argtypes = (
        wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD, wintypes.LPDWORD,
        wintypes.LPDWORD, wintypes.LPDWORD,
    )
    peek.restype = wintypes.BOOL
    handle = msvcrt.get_osfhandle(stream.fileno())

    def read_chunk():
        available = wintypes.DWORD()
        if not peek(handle, None, 0, None, ctypes.byref(available), None):
            error = ctypes.get_last_error()
            if error in (109, 232):  # Broken pipe or closed writer.
                return None
            raise ctypes.WinError(error)
        if not available.value:
            return b""
        return stream.read(min(128, available.value)) or None

    return read_chunk


def listen_for_launcher_codes(owner, stream, read_chunk):
    pending = b""
    try:
        with stream:
            while (chunk := read_chunk()) is not None:
                if not chunk:
                    sleep(0.1)
                    continue
                pending += chunk
                while b"\n" in pending:
                    line, pending = pending.split(b"\n", 1)
                    install_launcher_code(owner, line + b"\n")
                if len(pending) >= 128:
                    raise ValueError("Invalid launcher message size.")
    except (ValueError, OSError):
        print("Local DEV: authorization channel stopped.", file=sys.stderr, flush=True)
    finally:
        revoke_developer_access(owner)

def serve_with_launcher_code():
    """Read the private launcher pipe at startup and keep listening for new codes."""
    owner = os.environ.get("FABLE_REALM_DEV_ACCOUNT_ID")
    if os.environ.get("FABLE_REALM_ENV") != "local" or not owner:
        raise RuntimeError("The authorization code requires a paired local launch.")
    # Poll the Windows pipe before reading so the listener never blocks DLL loading.
    stream = os.fdopen(os.dup(sys.stdin.fileno()), "rb", buffering=0)
    try:
        install_launcher_code(owner, stream.readline(128))
    except BaseException:
        stream.close()
        raise
    read_chunk = make_pipe_reader(stream)
    Thread(target=listen_for_launcher_codes, args=(owner, stream, read_chunk), daemon=True).start()
    sys.argv[0] = "streamlit"
    runpy.run_module("streamlit", run_name="__main__")
