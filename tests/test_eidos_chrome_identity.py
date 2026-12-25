"""Managed unpacked extension identity and explicit pairing tests."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import unittest
from unittest.mock import MagicMock, patch

from src.fable_realm.infrastructure import eidos_setup as setup
from src.fable_realm.ui import eidos_chrome_host as host


class ManagedChromeTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.local = self.base / "local"
        env = patch.dict(os.environ, {"LOCALAPPDATA": str(self.local)})
        env.start()
        self.addCleanup(env.stop)
        self.root = self.base / "install"
        self.root.mkdir()

    def test_managed_extension_identity_and_integrity(self):
        import hashlib
        self.assertEqual(setup.unpacked_windows_id(r"c:\Test\EIDOS ENGINE\eidos-chrome"), "daomjhfpacmhmgmmlcogifeemididkob")
        root = self.local / "Programs/EIDOS ENGINE"
        path = root / "eidos-chrome/manifest.json"
        path.parent.mkdir(parents=True)
        doc = {"name": "EIDOS - ChatGPT / Claude", "manifest_version": 3,
               "version": "0.2.99", "background": {"type": "module", "service_worker": "background.mjs"},
               "optional_permissions": ["nativeMessaging"]}
        def write_manifest():
            raw = json.dumps(doc).encode("utf8")
            path.write_bytes(raw)
            (root / "install-manifest.txt").write_text("EIDOS ENGINE managed installation v1\n" + hashlib.sha256(raw).hexdigest() + "|eidos-chrome/manifest.json\n", encoding="utf8")
        write_manifest()
        self.assertEqual(setup.managed_extension(root), (setup.unpacked_windows_id(path.parent), "0.2.99"))
        self.assertIsNone(setup.managed_extension(self.root))
        path.write_text("{}", encoding="utf8")
        self.assertIsNone(setup.managed_extension(root))
        doc["key"] = "foreign"
        write_manifest()
        self.assertIsNone(setup.managed_extension(root))

    def test_managed_pairing_is_explicit_and_never_asks_for_id(self):
        from src.fable_realm.ui import eidos_setup_wizard as ui
        app = ui.SetupWizard.__new__(ui.SetupWizard)
        app.refresh = MagicMock()
        app.root = self.root
        app.extension_folder = self.root / "eidos-chrome"
        app.window = MagicMock()
        app.chrome_state = "registered"
        app.managed_extension = ("a" * 32, "0.2.99")
        app.preferred_identity = "b" * 32
        app.registered = None
        with patch.object(host, "register") as register, patch.object(ui.simpledialog, "askstring") as ask:
            with patch.object(ui.messagebox, "askyesno", return_value=False):
                app.configure_chrome()
                register.assert_not_called()
            with patch.object(ui.messagebox, "askyesno", return_value=True):
                app.configure_chrome()
                register.assert_called_once_with(self.root, "a" * 32, replace_registration=None)
            app.chrome_state = "unknown"
            register.reset_mock()
            app.configure_chrome()
            register.assert_not_called()
            ask.assert_not_called()

    def test_extensions_address_copied_without_launching_chrome(self):
        from src.fable_realm.ui import eidos_setup_wizard as ui
        app = ui.SetupWizard.__new__(ui.SetupWizard)
        app.window = MagicMock()
        with patch.object(ui.subprocess, "Popen") as launch, patch.object(ui.messagebox, "showinfo") as info:
            app.copy_chrome_extensions_address()
            app.window.clipboard_append.assert_called_once_with("chrome://extensions/")
            info.assert_called_once()
            launch.assert_not_called()
            info.reset_mock()
            app.window.clipboard_clear.side_effect = ui.tk.TclError("clipboard")
            app.copy_chrome_extensions_address()
            info.assert_called_once()
            self.assertIn("chrome://extensions/", info.call_args.args[1])
            launch.assert_not_called()

    def test_manual_pairing_cancel_does_not_register(self):
        from src.fable_realm.ui import eidos_setup_wizard as ui
        app = ui.SetupWizard.__new__(ui.SetupWizard)
        app.refresh = MagicMock()
        app.root = self.root
        app.extension_folder = self.root / "eidos-chrome"
        app.window = MagicMock()
        app.chrome_state = "missing"
        app.managed_extension = None
        app.preferred_identity = None
        app.identities = []
        app.copy_chrome_extensions_address = MagicMock()
        with patch.object(ui.messagebox, "askyesno", return_value=True), patch.object(ui.simpledialog, "askstring", return_value=None), patch.object(host, "register") as register:
            app.configure_chrome()
            app.copy_chrome_extensions_address.assert_called_once()
            register.assert_not_called()


if __name__ == "__main__":
    unittest.main()
