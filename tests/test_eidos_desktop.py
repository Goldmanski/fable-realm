from datetime import date
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from src.fable_realm.infrastructure.eidos_history_dashboard import Dashboard
from src.fable_realm.ui import eidos_desktop as desktop
from src.fable_realm.ui.eidos_desktop_window import date_range, format_analytics


class EidosDesktopTest(TestCase):
    def test_cancel_consumes_preview_without_starting_worker(self):
        from unittest.mock import Mock
        from src.fable_realm.ui import eidos_desktop_window as ui

        app = ui.DesktopWindow.__new__(ui.DesktopWindow)
        app.window = app.apply_button = app.rollback_button = Mock()
        app.busy = app.closing = False
        app.root = Path.cwd()
        app.native_workspace = True
        app.portable_raw = None
        app.package = Mock()
        app.package.get.return_value = "example"
        app.catalog = {"example": Path("example.eidos.json")}
        app.run = Mock()
        app.runs = {}
        app.preview_button = app.rollback_preview_button = Mock()
        app.portable_preview_button = None
        app.reviewed = ("apply", "example.eidos.json", "signature", 1)
        with patch.object(ui.messagebox, "askyesno", return_value=False), patch.object(ui, "Thread") as thread:
            app.confirm_change("apply")
            self.assertIsNone(app.reviewed)
            thread.assert_not_called()

    def test_replaced_package_cannot_use_preview(self):
        import json
        from src.fable_realm.infrastructure import eidos_desktop_actions as actions

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "example.eidos.json"
            package = dict(format=1, min_engine="1.0.0", id="test", name="Test", description="test",
                           category="testing", files=[dict(path="main.py", create="x = 1")])
            path.write_text(json.dumps(package), encoding="utf-8")
            status, _, signature, _ = actions.review(root, "apply", str(path))
            self.assertEqual(status, "READY")
            package["files"][0]["create"] = "x = 2"
            path.write_text(json.dumps(package), encoding="utf-8")
            with self.assertRaises(ValueError):
                actions.execute(root, "apply", str(path), signature)
            self.assertFalse((root / "main.py").exists())

    def test_tray_keeps_server_running_and_restores_window(self):
        from unittest.mock import Mock
        from src.fable_realm.ui.eidos_desktop_window import DesktopWindow

        app = Mock(closing=False)
        app.tray.show.return_value = True
        DesktopWindow.hide_to_tray(app)
        app.window.withdraw.assert_called_once()
        app.server.stop.assert_not_called()
        DesktopWindow.restore_window(app)
        app.tray.remove.assert_called_once()
        app.window.deiconify.assert_called_once()

    def test_preview_reads_again_and_rejects_conflict(self):
        import json
        from src.fable_realm.infrastructure import eidos_reader as reader

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "example.eidos.json"
            target = root / "main.py"
            target.write_bytes(b"x = 1")
            path.write_text(json.dumps({
                "format": 1, "min_engine": "1.0.0", "name": "Test", "id": "test",
                "description": "Test", "category": "testing",
                "files": [{"path": "main.py", "before": reader.digest(b"x = 1"),
                           "after": reader.digest(b"x = 2"), "replace": [{"old": "1", "new": "2"}]}],
            }), encoding="utf-8")
            status, lines = reader.desktop_preview(root, path)
            self.assertEqual(status, "READY")
            self.assertIn("+x = 2", lines)
            self.assertEqual(target.read_bytes(), b"x = 1")
            target.write_bytes(b"x = 3")
            status, lines = reader.desktop_preview(root, path)
            self.assertEqual(status, "CONFLICT")
            self.assertNotIn("+x = 2", lines)

    def test_selects_windows_gui_interpreter_and_project_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            python = root / "Python with spaces" / "python.exe"
            python.parent.mkdir()
            python.with_name("pythonw.exe").touch()
            with patch.object(desktop.sys, "executable", str(python)), patch.object(desktop.subprocess, "Popen") as process:
                desktop.open_desktop(root)
            args, kwargs = process.call_args
            self.assertEqual(args[0], [str(python.with_name("pythonw.exe")), "-E", "-s", "-B", "-m", desktop.MODULE])
            self.assertEqual(kwargs["cwd"], root)

    def test_periods_and_invalid_custom_dates(self):
        today = date(2026, 12, 22)
        for period, day in (("Today", 22), ("3 days", 20), ("7 days", 16)):
            self.assertEqual(date_range(period, "", "", today), (date(2026, 12, day), today))
        self.assertEqual(date_range("30 days", "", "", today), (date(2026, 11, 23), today))
        self.assertEqual(date_range("Custom", "2026-12-22", "2026-12-22", today), (today, today))
        with self.assertRaises(ValueError):
            date_range("Custom", "2026-12-22", "2026-12-21", today)

    def test_report_labels_estimates_and_reported_counters_separately(self):
        snapshot = Dashboard(
            4, [("Delivery measurements", 8, 2)], [("test", "legacy", 2, 0, 0, 0, 0)], True,
            [("legacy", "test-tokenizer", 1, 200, 125)],
            [("sample-model", 2, 1, 5000, None, 1000, None, 6000, 1, 0, None)],
            (3, 0, None, None, None), [],
        )
        sections = dict(format_analytics(snapshot))
        self.assertIn("8 workspace rows across all dates   |   2 in this period",
                      sections["Records and coverage"][0])
        self.assertTrue(any("1 of 2 deliveries" in line for line in sections["Records and coverage"]))
        self.assertIn("75 estimated tokens saved (37.50%)", sections["Estimated delivery savings"][0])
        self.assertIn("Total 6,000", sections["Reported Codex usage by model"][0])
        self.assertIn("Total N/A", sections["Reported EIDOS task usage"][1])
