"""Read-only JSON-RPC client for an owned Codex app-server process."""
from contextlib import contextmanager, suppress
import json
from queue import Empty, Full, Queue
import subprocess
from threading import Thread
from time import monotonic

MAX_MESSAGE_BYTES = 16 * 1024 * 1024
METHODS = {"initialize", "thread/read", "account/usage/read", "account/rateLimits/read"}


class ConnectionLost(RuntimeError):
    """The transport closed, timed out or sent an invalid response."""


class RequestDenied(ValueError):
    def __init__(self, error):
        details = error if isinstance(error, dict) else {}
        code = details.get("code")
        message = details.get("message")
        if isinstance(message, str) and "authentication required" in message:
            reason = "authenticated Codex account required"
        else:
            reason = f"RPC error {code}" if type(code) is int else "RPC error"
        super().__init__(reason)


class AppServer:
    def __init__(self, process, timeout):
        self.process = process
        self.timeout = timeout
        self.responses = Queue(maxsize=32)
        self.next_id = 1
        self.reader = Thread(target=self.read_responses, daemon=True)
        self.reader.start()

    def read_responses(self):
        try:
            while raw := self.process.stdout.readline(MAX_MESSAGE_BYTES + 1):
                if len(raw) > MAX_MESSAGE_BYTES:
                    raise ConnectionLost("App Server response exceeds the read limit.")
                if not raw.endswith(b"\n"):
                    raise ConnectionLost("App Server closed a partial response.")
                try:
                    message = json.loads(raw)
                except (ValueError, RecursionError):
                    raise ConnectionLost("Invalid App Server JSON response.") from None
                if isinstance(message, dict) and type(message.get("id")) is int and "method" not in message:
                    self.responses.put_nowait(message)
            failure = ConnectionLost("App Server closed the connection.")
        except (OSError, ValueError, Full, ConnectionLost):
            failure = ConnectionLost("App Server transport could not be read.")
        with suppress(Full):
            self.responses.put_nowait(failure)

    def send(self, message):
        try:
            self.process.stdin.write(json.dumps(message).encode("utf-8") + b"\n")
            self.process.stdin.flush()
        except (OSError, ValueError):
            raise ConnectionLost("App Server connection is no longer writable.") from None

    def request(self, method, params):
        if method not in METHODS:
            raise ValueError("Method is outside the read-only App Server contract.")
        identifier = self.next_id
        self.next_id += 1
        self.send({"method": method, "id": identifier, "params": params})
        deadline = monotonic() + self.timeout
        while monotonic() < deadline:
            try:
                reply = self.responses.get(timeout=max(0, deadline - monotonic()))
            except Empty:
                break
            if isinstance(reply, ConnectionLost):
                raise reply
            if reply["id"] != identifier:
                continue
            if "error" in reply:
                raise RequestDenied(reply["error"])
            if not isinstance(reply.get("result"), dict):
                raise ConnectionLost("App Server returned an invalid result.")
            return reply["result"]
        raise ConnectionLost(f"App Server request timed out ({method}).")

    def initialize(self):
        self.request("initialize", {"clientInfo": {"name": "eidos", "title": "EIDOS", "version": "1.0.0"}})
        self.send({"method": "initialized", "params": {}})


@contextmanager
def connect(command, timeout):
    process = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    server = AppServer(process, timeout)
    try:
        try:
            server.initialize()
        except RequestDenied as error:
            raise ConnectionLost(f"App Server initialization refused: {error}.") from None
        yield server
    finally:
        with suppress(OSError):
            process.stdin.close()
        try:
            process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            process.terminate()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        server.reader.join(timeout=1)
        process.stdout.close()
