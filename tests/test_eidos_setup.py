"""Setup diagnostics and approved registration changes use synthetic account data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import socket
import unittest
from unittest.mock import MagicMock, patch

from tools.eidos import storage
from tools.eidos.history import repository_key
from src.fable_realm.infrastructure import eidos_setup as setup
from src.fable_realm.ui import eidos_chrome_host as host


class SetupTest(unittest.TestCase):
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
        self.other = self.base / "old"
        self.other.mkdir()

    def make_host(self, root, identity):
        path = self.local / "FableRealm/eidos-chrome" / repository_key(root) / "host.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"name": host.HOST, "type": "stdio",
            "path": str(path.with_name("chrome-host.cmd")),
            "allowed_origins": [f"chrome-extension://{identity}/"]}), encoding="utf-8")
        return path

    def test_receipt_is_per_installation_and_not_automatic(self):
        self.assertFalse(setup.setup_reviewed(self.root))
        self.assertFalse(self.local.exists())
        setup.record_review(self.root)
        setup.record_review(self.root)
        self.assertTrue(setup.setup_reviewed(self.root))
        self.assertFalse(setup.setup_reviewed(self.other))
        self.assertFalse(setup.auto_start_enabled(self.root))
        setup.record_review(self.root, auto_start=True)
        self.assertTrue(setup.auto_start_enabled(self.root))
        self.assertFalse(setup.auto_start_enabled(self.other))

    def test_storage_diagnostics_and_plan_are_read_only(self):
        self.assertEqual(setup.storage_status()[0], "legacy")
        source, target, files = setup.storage_plan()
        self.assertEqual(files, {})
        self.assertEqual((source, target), storage.storage_locations())
        self.assertFalse(self.local.exists())
        target.mkdir(parents=True)
        self.assertEqual(setup.storage_status()[0], "blocked")

    def test_recognizes_current_and_old_manifest_without_registry(self):
        path = self.make_host(self.other, "a" * 32)
        target = host.manifest_path(self.root)
        self.assertEqual(setup.registration_status(target, ""), ("missing", None))
        self.assertEqual(setup.configured_extensions(), {"a" * 32})
        self.assertEqual(setup.registration_status(target, str(path)), ("other_eidos", "a" * 32))
        self.assertEqual(setup.registration_status(path, str(path)), ("registered", "a" * 32))
        self.assertEqual(setup.registration_status(target, str(self.base / "foreign.json")), ("unknown", None))

    def test_explicit_switch_preserves_previous_manifest_and_blocks_stale_registration(self):
        old = self.make_host(self.other, "a" * 32)
        previous = old.read_bytes()
        key = MagicMock()
        key.__enter__.return_value = key
        with patch.object(host.winreg, "OpenKey", return_value=key), patch.object(host.winreg, "CreateKey", return_value=key), patch.object(host.winreg, "SetValueEx") as set_value, patch.object(host.winreg, "QueryValue", return_value=str(old)):
            with self.assertRaises(ValueError):
                host.register(self.root, "a" * 32)
            host.register(self.root, "a" * 32, replace_registration=str(old))
            set_value.assert_called_once()
        self.assertEqual(old.read_bytes(), previous)
        self.assertEqual(setup.manifest_identity(host.manifest_path(self.root)), "a" * 32)
        with patch.object(host, "registered_value", return_value="C:/unrelated/host.json"):
            with self.assertRaises(ValueError):
                host.register(self.root, "a" * 32, replace_registration=str(old))

    def test_registry_change_during_repair_is_not_overwritten(self):
        key = MagicMock()
        key.__enter__.return_value = key
        with patch.object(host.winreg, "OpenKey", return_value=key), patch.object(host.winreg, "CreateKey", return_value=key), patch.object(host.winreg, "SetValueEx") as set_value, patch.object(host.winreg, "QueryValue", side_effect=["", "C:/other/host.json"]):
            with self.assertRaises(ValueError):
                host.register(self.root, "a" * 32)
            set_value.assert_not_called()

    def test_chrome_scan_only_recognizes_matching_manifest(self):
        extensions = self.local / "Google/Chrome/User Data/Default/Extensions"
        for identity, name in (("a" * 32, "EIDOS - ChatGPT / Claude"), ("b" * 32, "Unrelated")):
            path = extensions / identity / "0.2.22" / "manifest.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"name": name, "manifest_version": 3,
                "version": "0.2.22", "background": {"type": "module", "service_worker": "background.mjs"},
                "optional_permissions": ["nativeMessaging"]}), encoding="utf-8")
        self.assertEqual(setup.installed_extensions(), {"a" * 32: {"0.2.22"}})

    def test_port_diagnostics_never_stop_other_process(self):
        with patch.object(socket, "socket") as constructor:
            self.assertEqual(setup.port_status(running_here=True), "here")
            constructor.assert_not_called()
            self.assertEqual(setup.port_status(), "free")
            constructor.return_value.__enter__.return_value.bind.side_effect = OSError(10048, "occupied")
            self.assertEqual(setup.port_status(), "occupied")
            constructor.return_value.__enter__.return_value.bind.side_effect = OSError(10013, "denied")
            self.assertEqual(setup.port_status(), "unavailable")

    def test_first_start_skip_leaves_no_setup_record(self):
        import tkinter as tk
        from src.fable_realm.ui.eidos_setup_wizard import SetupWizard
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        try:
            root.withdraw()
            def close_dialog():
                for child in root.winfo_children():
                    if isinstance(child, tk.Toplevel):
                        child.destroy()
            with patch.object(setup, "environment", return_value=(True, "3.11", "git version test")), patch.object(setup, "port_status", return_value="free"), patch.object(host, "registered_value", return_value=None), patch.object(setup, "chrome_executable", return_value=None):
                root.after(1000, close_dialog)
                SetupWizard(root, self.root)
            self.assertFalse(setup.setup_reviewed(self.root))
        finally:
            root.destroy()
