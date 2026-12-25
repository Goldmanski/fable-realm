from io import BytesIO
from pathlib import Path
import http.client
import json
import os
import tempfile
from unittest import skipUnless, TestCase
from unittest.mock import patch


@skipUnless(os.name == "nt", "Windows named pipes")
class EidosChromeHostTest(TestCase):
    def setUp(self):
        from src.fable_realm.ui import eidos_chrome_host as host
        from src.fable_realm.ui.eidos_desktop_server import DesktopServer

        self.host = host
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.root = base / "workspace"
        self.root.mkdir()
        environment = patch.dict(os.environ, {"LOCALAPPDATA": str(base / "local")})
        environment.start()
        self.addCleanup(environment.stop)
        self.origin = "chrome-extension://" + "a" * 32 + "/"
        manifest = host.manifest_path(self.root)
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"allowed_origins": [self.origin]}), encoding="utf-8")
        self.server = DesktopServer(self.root, 0)
        self.addCleanup(self.stop)

    def stop(self):
        self.server.stop()
        if self.server.thread:
            self.server.thread.join(timeout=3)
            self.assertFalse(self.server.running())

    def request(self, version=None):
        request = {"action": "get_connection"}
        if version is not None:
            request["version"] = version
        payload = json.dumps(request).encode("ascii")
        return BytesIO(self.host.FRAME.pack(len(payload)) + payload)

    def test_native_connection_requires_matching_extension_and_running_server(self):
        self.server.start()
        with self.assertRaises(ValueError):
            self.host.reply(self.root, self.origin.replace("aaaa", "bbbb"), self.request())
        with self.assertRaises(ValueError):
            self.host.reply(self.root, self.origin, BytesIO(self.host.FRAME.pack(10000)))
        data = json.loads(self.host.reply(self.root, self.origin, self.request()))
        with patch("sys.stdout"):
            with_connection = http.client.HTTPConnection("127.0.0.1", data["port"], timeout=2)
            self.addCleanup(with_connection.close)
            with_connection.request("POST", "/v1/profiles", b"{}", {"Content-Type": "application/json"})
            denied = with_connection.getresponse()
            self.assertEqual(denied.status, 401)
            denied.read()
            with_connection.request("POST", "/v1/profiles", b"{}", {
                "Content-Type": "application/json", "Authorization": "Bearer " + data["token"],
            })
            allowed = with_connection.getresponse()
            self.assertEqual(allowed.status, 200)
            self.assertEqual(json.loads(allowed.read()), {"profiles": []})
        self.stop()
        with self.assertRaises(OSError):
            self.host.reply(self.root, self.origin, self.request())
        self.server.start()
        restarted = json.loads(self.host.reply(self.root, self.origin, self.request()))
        self.assertEqual(restarted["token"], data["token"])

    def test_version_report_uses_registered_origin_and_resets_on_restart(self):
        identity = "a" * 32
        self.server.start()
        self.assertIsNone(self.server.reported_chrome_version(identity))
        with patch("src.fable_realm.infrastructure.eidos_setup.managed_extension", return_value=(identity, "0.2.25")):
            data = json.loads(self.host.reply(self.root, self.origin, self.request("0.2.24")))
            self.assertEqual(data["managed_version"], "0.2.25")
            self.assertEqual(self.server.reported_chrome_version(identity)[0], "0.2.24")
            self.assertIsNone(self.server.reported_chrome_version("b" * 32))
            with self.assertRaises(ValueError):
                self.host.reply(self.root, self.origin, self.request("not a version"))
            with self.assertRaises(ValueError):
                self.host.reply(self.root, self.origin.replace("aaaa", "bbbb"), self.request("0.2.25"))
            self.assertEqual(self.server.reported_chrome_version(identity)[0], "0.2.24")
            legacy = json.loads(self.host.reply(self.root, self.origin, self.request()))
            self.assertNotIn("managed_version", legacy)
        with patch("src.fable_realm.infrastructure.eidos_setup.managed_extension", return_value=("b" * 32, "0.2.25")):
            self.assertNotIn("managed_version", json.loads(self.host.reply(self.root, self.origin, self.request("0.2.24"))))
        self.stop()
        self.assertIsNone(self.server.reported_chrome_version(identity))
        self.server.start()
        self.assertIsNone(self.server.reported_chrome_version(identity))

    def test_exclusive_tcp_bind_cannot_be_replaced_by_cli_server(self):
        from tools.eidos.tool_server import create_server
        self.server.start()
        pairing = json.loads(self.host.reply(self.root, self.origin, self.request()))
        with self.assertRaises(OSError):
            create_server(self.root, pairing["port"], [], [], project_context=True)

    def test_desktop_cannot_replace_running_cli(self):
        from tools.eidos.tool_server import create_server
        with create_server(self.root, 0, [], [], project_context=True) as cli:
            self.server.port = cli.server_port
            with self.assertRaises(RuntimeError):
                self.server.start()
