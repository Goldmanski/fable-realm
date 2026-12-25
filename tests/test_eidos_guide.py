"""Offline guide coverage, search, read-only rendering and navigation."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
from tkinter import ttk
from unittest import TestCase
from unittest.mock import Mock, patch

from src.fable_realm.ui.eidos_guide_content import guide_topics, matching_topics
from src.fable_realm.ui.eidos_guide import GuideView
from src.fable_realm.ui.eidos_classic_theme import configure_classic


class GuideTest(TestCase):
    def test_all_topics_are_distinct_and_complete(self):
        topics = guide_topics()
        self.assertEqual(len(topics), 10)
        self.assertEqual(len({topic[0] for topic in topics}), len(topics))
        for key, title, screen, blocks in topics:
            self.assertTrue(title)
            self.assertIn(screen, {"context", "packages", "analytics", "history", "models", "settings"})
            self.assertTrue(blocks)
            self.assertTrue(all(tag in {"heading", "body", "code"} and text for tag, text in blocks))

    def test_search_is_case_insensitive_multiterm_and_handles_empty(self):
        topics = guide_topics()
        self.assertEqual(matching_topics(topics, "   "), list(topics))
        self.assertEqual([x[0] for x in matching_topics(topics, "TOKENIZER REFERENCE")], ["analytics"])
        self.assertEqual(matching_topics(topics, "zzzzzz-not-a-topic"), [])
        self.assertIn("trouble", [x[0] for x in matching_topics(topics, "PORT 8765")])

    def test_examples_are_read_only_delivery_illustrations(self):
        topic = next(x for x in guide_topics() if x[0] == "examples")
        content = " ".join(block[1] for block in topic[3])
        for fragment in ("NOT FOR INSTALLATION", "engine-update", "extension-update",
                         "example_source_preflight.py", "example_eidos_context.zip"):
            self.assertIn(fragment, content)

    def test_measurement_limitations_are_visible(self):
        topic = next(x for x in guide_topics() if x[0] == "analytics")
        text = " ".join(block[1] for block in topic[3])
        self.assertIn("40% delivery savings", text)
        self.assertIn("not your actual savings", text)
        self.assertIn("update formats only", text)
        self.assertIn("not zero", text)
        self.assertIn("not a failure", text)
        self.assertIn("do not sum them", text)

    def test_translation_is_applied_when_opening_guide(self):
        with patch("src.fable_realm.ui.eidos_guide_content.tr", side_effect=lambda text: "PL:" + text):
            topics = guide_topics()
        self.assertTrue(all(topic[1].startswith("PL:") for topic in topics))
        self.assertTrue(matching_topics(topics, "PL:Getting"))
        command = next(text for tag, text in next(x for x in topics if x[0] == "codex")[3] if tag == "code")
        self.assertTrue(command.startswith("python -m eidos_engine "))

    def test_guide_widget_search_select_and_related_screen(self):
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        try:
            root.withdraw()
            configure_classic(root)
            parent = ttk.Frame(root)
            parent.pack(fill="both", expand=True)
            navigate = Mock()
            guide = GuideView(parent, {
                "context": ("Context", "context-tab"),
                "analytics": ("Analytics", "analytics-tab"),
            }, navigate)
            self.assertEqual(guide.current[0], "start")
            self.assertEqual(str(guide.text.cget("state")), "disabled")
            guide.search.set("TOKENIZER REFERENCE")
            self.assertEqual(guide.current[0], "analytics")
            self.assertIn("40% delivery savings", guide.text.get("1.0", "end"))
            navigate.assert_not_called()
            guide.open_related()
            navigate.assert_called_once_with("analytics-tab")
            guide.search.set("zzzz-no-results")
            self.assertIsNone(guide.current)
            self.assertEqual(str(guide.related.cget("state")), "disabled")
            guide.open_related()
            self.assertEqual(navigate.call_count, 1)
            guide.search.set("")
            self.assertEqual(guide.current[0], "start")
            guide.listbox.selection_clear(0, "end")
            guide.listbox.selection_set(1)
            guide.on_select()
            self.assertEqual(guide.current[0], "context")
            guide.search.set("no results")
            guide.select_topic("examples")
            self.assertEqual(guide.current[0], "examples")
            self.assertEqual(str(guide.text.cget("state")), "disabled")
        finally:
            root.destroy()

    def test_desktop_examples_are_excluded_and_open_as_guide(self):
        from src.fable_realm.ui.eidos_desktop_window import DesktopWindow
        desktop = DesktopWindow.__new__(DesktopWindow)
        with TemporaryDirectory() as temp:
            desktop.root = Path(temp)
            example = desktop.root / "docs/eidos/examples/sample.eidos.json"
            example.parent.mkdir(parents=True)
            example.write_text("{}", encoding="utf-8")
            desktop.clear_review = Mock()
            desktop.guide = Mock()
            desktop.tabs = Mock()
            desktop.guide_tab = "guide"
            desktop.window = Mock()
            desktop.catalog = {}
            with patch("src.fable_realm.ui.eidos_desktop_window.filedialog.askopenfilename", return_value=str(example)):
                desktop.open_package()
            self.assertEqual(desktop.catalog, {})
            desktop.guide.select_topic.assert_called_once_with("examples")
            desktop.tabs.select.assert_called_once_with("guide")
            self.assertTrue(example.exists())
            desktop.busy = desktop.closing = False
            desktop.package = Mock()
            desktop.package.get.return_value = str(example)
            desktop.catalog[str(example)] = example
            desktop.package_view = Mock()
            desktop.preview()
            self.assertEqual(desktop.guide.select_topic.call_count, 2)

    def test_sidebar_destinations_fit_at_minimum_and_after_resize(self):
        from src.fable_realm.ui.eidos_desktop_window import DesktopWindow
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        try:
            root.withdraw()
            with TemporaryDirectory() as temp, patch.dict(os.environ, {"LOCALAPPDATA": str(Path(temp) / "local")}), patch.object(DesktopWindow, "refresh_analytics", return_value=None):
                desktop = DesktopWindow(root, Path(temp))
                root.deiconify()
                for size in ("910x560", "1100x740", "910x560"):
                    root.geometry(size)
                    desktop.tabs.select(desktop.guide_tab)
                    root.update()
                    for button, label in desktop.nav_buttons.values():
                        self.assertTrue(button.winfo_ismapped(), label)
                        self.assertGreaterEqual(button.winfo_height(), button.winfo_reqheight(), label)
                desktop.guide.open_related()
                root.update()
                self.assertEqual(desktop.tabs.select(), str(desktop.context_tab))
        finally:
            root.destroy()
