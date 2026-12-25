"""Manage the loopback EIDOS server and its private Windows pairing channel."""

from contextlib import contextmanager
from http.server import HTTPServer
import json
from multiprocessing import AuthenticationError
from multiprocessing.connection import Client, Listener
import msvcrt
import os
from pathlib import Path
import re
import secrets
from time import monotonic
import socket
from tempfile import NamedTemporaryFile
from threading import Event, Thread

from tools.eidos.history import repository_key
from tools.eidos.tool_server import MAX_SNAPSHOTS, RequestHandler, Tools
from tools.eidos.tool_session import ToolSessionStore, session_directory


PORT = 8765
PIPE_PREFIX = r"\\.\pipe\fable-eidos-"
BRIDGE_REQUEST = b"eidos-pairing-v1"
REPORT_ID = re.compile(r"[a-p]{32}")
REPORT_VERSION = re.compile(r"[0-9]{1,5}(?:\.[0-9]{1,5}){0,3}")


def valid_chrome_version(value):
    return isinstance(value, str) and REPORT_VERSION.fullmatch(value) and all(int(part) <= 65535 for part in value.split("."))


def pairing_directory(root):
    local = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    if not local.is_absolute():
        raise ValueError("LOCALAPPDATA must be an absolute path.")
    legacy = local / "FableRealm" / "eidos-chrome" / repository_key(root)
    directory = (legacy if legacy.exists() else local / "EIDOS" / "chrome" / repository_key(root)).resolve()
    if directory.is_relative_to(root.resolve()):
        raise ValueError("EIDOS Chrome configuration must stay outside the workspace.")
    return directory


def atomic_write(path, data):
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
            stream.flush()
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


@contextmanager
def workspace_lock(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "server.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise OSError("EIDOS is already running in another desktop window.") from None
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


class ExclusiveLoopbackServer(HTTPServer):
    allow_reuse_address = False
    allow_reuse_port = False

    def server_bind(self):
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class DesktopServer:
    def __init__(self, root, port=PORT, *, host_root=None, native_workspace=None):
        self.root = root
        self.host_root = root if host_root is None else host_root
        self.native_workspace = (self.root == self.host_root if native_workspace is None
                                 else native_workspace)
        self.port = port
        self.stopping = Event()
        self.thread = None
        self.chrome_report = None

    def start(self):
        # Wait for the worker result, so the UI only reports a successful bind.
        ready = Event()
        errors = []
        self.stopping = Event()
        self.chrome_report = None
        self.thread = Thread(target=self.run, args=(ready, errors), daemon=True)
        self.thread.start()
        ready.wait()
        if errors:
            error = errors[0]
            if getattr(error, "winerror", None) == 10048:
                message = f"Port {self.port} is occupied. Close the other EIDOS server first."
            elif getattr(error, "winerror", None) == 10013:
                message = f"Windows denied access to port {self.port}. Check another server or Windows restrictions."
            else:
                message = f"The local server could not start: {error}"
            raise RuntimeError(message) from error

    def run(self, ready, errors):
        try:
            directory = pairing_directory(self.host_root)
            with workspace_lock(directory):
                self.serve(directory, ready)
        except Exception as error:
            if not ready.is_set():
                errors.append(error)
        finally:
            ready.set()

    def serve(self, directory, ready):
        endpoint = directory / "active.json"
        endpoint.unlink(missing_ok=True)
        profiles = self.root / "eidos-context-profiles.json"
        profile_path = profiles if profiles.is_file() else None
        with ExclusiveLoopbackServer(("127.0.0.1", self.port), RequestHandler) as server:
            sessions = ToolSessionStore(session_directory(), self.root, MAX_SNAPSHOTS)
            if self.native_workspace:
                server.tools = Tools(self.root, [], [], profile_path, project_context=True, session_store=sessions)
            else:
                from ..infrastructure.eidos_workspace_tools import WorkspaceTools

                server.tools = WorkspaceTools(self.root, [], [], project_context=True, session_store=sessions)
            server.token = sessions.token()
            pipe = PIPE_PREFIX + secrets.token_hex(16)
            credentials = secrets.token_bytes(32)
            with Listener(pipe, family="AF_PIPE", authkey=credentials) as listener:
                payload = json.dumps({"port": server.server_port, "token": server.token,
                                      "workspace": self.root.name[:48],
                                      "workspace_id": repository_key(self.root),
                                      "portable": not self.native_workspace},
                                     ensure_ascii=False).encode("utf-8")
                Thread(target=self.bridge, args=(listener, payload, self.stopping), daemon=True).start()
                try:
                    atomic_write(endpoint, json.dumps({"pipe": pipe, "key": credentials.hex()}).encode("ascii"))
                    # handle_request returns regularly even when Chrome is idle.
                    server.timeout = 0.2
                    ready.set()
                    while not self.stopping.is_set():
                        server.handle_request()
                finally:
                    self.stopping.set()
                    endpoint.unlink(missing_ok=True)
                    # Release the pending accept without beginning authentication.
                    try:
                        Client(pipe, family="AF_PIPE").close()
                    except OSError:
                        pass

    def bridge(self, listener, payload, stopping):
        while not stopping.is_set():
            try:
                with listener.accept() as client:
                    if client.poll(2) and not stopping.is_set():
                        request = client.recv_bytes(256)
                        response = self.bridge_response(request, payload)
                        if response is not None and not stopping.is_set():
                            client.send_bytes(response)
            except (OSError, AuthenticationError, EOFError):
                if stopping.is_set():
                    return

    def bridge_response(self, request, payload):
        if request == BRIDGE_REQUEST:
            return payload
        try:
            report = json.loads(request)
            if not isinstance(report, dict) or set(report) != {"extension_id", "version"}:
                return None
            identity, version = report["extension_id"], report["version"]
            if not isinstance(identity, str) or not REPORT_ID.fullmatch(identity) or not valid_chrome_version(version):
                return None
        except (ValueError, RecursionError):
            return None
        self.chrome_report = (identity, version, monotonic())
        # Only the managed, matching identity gets a verified disk version.
        from ..infrastructure.eidos_setup import managed_extension
        try:
            managed = managed_extension(self.host_root)
        except (OSError, ValueError):
            managed = None
        if not managed or managed[0] != identity or not valid_chrome_version(managed[1]):
            return payload
        response = json.loads(payload)
        response["managed_version"] = managed[1]
        return json.dumps(response, ensure_ascii=False).encode("utf-8")

    def reported_chrome_version(self, identity):
        report = self.chrome_report
        if not self.running() or self.stopping.is_set() or not report or report[0] != identity:
            return None
        return report[1], max(0, int(monotonic() - report[2]))

    def stop(self):
        if self.thread is not None:
            self.stopping.set()

    def running(self):
        return self.thread is not None and self.thread.is_alive()
