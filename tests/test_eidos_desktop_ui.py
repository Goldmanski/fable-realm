"""Regression checks for desktop selection and context sizing."""
from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
from tkinter import ttk
import sys
import unittest
from unittest.mock import Mock, patch

from src.fable_realm.ui.eidos_selection_table import SelectionTable
from src.fable_realm.ui.eidos_workspace_context import source_size
from src.fable_realm.ui.eidos_desktop_window import DesktopWindow, enable_opaque_window_buffer
from src.fable_realm.ui.eidos_classic_theme import (configure_classic, configure_window_motion,
    MoveCadence, WindowPosition, SWP_NOSIZE, SWP_NOMOVE, install_move_limiter,
    drag_interval, monitor_refresh_hz, clamp_window_position, place_owned_window, native_window_rectangle,
    save_main_window_state, load_main_window_state, restore_main_window_state)


class DesktopUiTest(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "win32", "Windows native window surface")
    def test_main_window_buffer_is_fully_opaque_and_survives_restore(self):
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.GetParent.argtypes = [wintypes.HWND]
        user32.GetParent.restype = wintypes.HWND
        user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.GetWindowLongW.restype = ctypes.c_long
        user32.GetLayeredWindowAttributes.argtypes = [wintypes.HWND, ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(wintypes.DWORD)]
        user32.GetLayeredWindowAttributes.restype = wintypes.BOOL
        root = tk.Tk()
        try:
            root.withdraw()
            root.geometry("300x200+20000+20000")
            enable_opaque_window_buffer(root)
            for _ in range(2):
                root.deiconify()
                root.update()
                handle = user32.GetParent(root.winfo_id())
                self.assertTrue(user32.GetWindowLongW(handle, -20) & 0x80000)
                alpha, flags = ctypes.c_ubyte(), wintypes.DWORD()
                self.assertTrue(user32.GetLayeredWindowAttributes(handle, None,
                    ctypes.byref(alpha), ctypes.byref(flags)))
                self.assertEqual(alpha.value, 255)
                self.assertTrue(flags.value & 2)
                self.assertEqual(root.attributes("-alpha"), 1.0)
                root.withdraw()
        finally:
            root.destroy()

    def test_steady_dev_poll_does_not_reconfigure_widgets_but_expiry_is_applied(self):
        app = DesktopWindow.__new__(DesktopWindow)
        app.dev_access = Mock()
        app.dev_access.active.return_value = True
        app.dev_button = Mock()
        app.nav_icons = {"Lock DEV": "open-icon", "Unlock DEV": "closed-icon"}
        app.dev_button.cget.side_effect = lambda option: "Lock DEV" if option == "text" else ("open-icon",)
        app.dev_options = Mock()
        app.dev_options.winfo_manager.return_value = "pack"
        app.dev_menu = Mock()
        app.dev_menu.entrycget.return_value = "disabled"
        app.product_recovery_button = Mock()
        app.product_recovery_button.winfo_manager.return_value = ""
        app.inbox_dev_active = True
        app.host_root = Path("isolated-installation")
        app.busy = app.closing = False
        app.reviewed = ("product_apply", "path", None, 1)
        app.clear_review = Mock()
        app.window = Mock()
        app.tabs = Mock()
        app.package_tab = "packages"
        app.tabs.select.return_value = "packages"
        app.refresh_packages = Mock()
        with patch("src.fable_realm.ui.eidos_desktop_window.tr", side_effect=lambda text: text), patch("src.fable_realm.ui.eidos_desktop_window.product_update.pending_product_present", return_value=False) as pending:
            app.refresh_dev_access()
            app.dev_access.active.assert_called_once()
            app.dev_button.configure.assert_not_called()
            app.dev_options.pack.assert_not_called()
            app.dev_menu.entryconfigure.assert_not_called()
            app.product_recovery_button.pack.assert_not_called()
            app.clear_review.assert_not_called()
            app.refresh_packages.assert_not_called()
            app.window.after.assert_called_once_with(1000, app.refresh_dev_access)
            pending.return_value = True
            app.refresh_dev_access()
            app.product_recovery_button.pack.assert_called_once()
            app.dev_menu.entryconfigure.assert_called_once_with(0, state="normal")
            app.dev_menu.entrycget.return_value = "normal"
            app.product_recovery_button.winfo_manager.return_value = "pack"
            app.dev_access.active.return_value = False
            app.refresh_dev_access()
            app.dev_button.configure.assert_called_once_with(text="Unlock DEV", image="closed-icon")
            app.dev_options.pack_forget.assert_called_once()
            app.product_recovery_button.pack_forget.assert_called_once()
            app.clear_review.assert_called_once()
            app.refresh_packages.assert_called_once()

    def test_layout_and_conditional_scrollbars(self):
        import os
        from src.fable_realm.ui.eidos_text import language, set_language
        previous = language()
        try:
            with TemporaryDirectory() as temp, patch.dict(os.environ, {"LOCALAPPDATA": str(Path(temp) / "local")}):
                for code in ("en", "pl"):
                    set_language(code)
                    root = tk.Tk()
                    try:
                        root.withdraw()
                        with patch.object(DesktopWindow, "refresh_analytics", return_value=None):
                            desktop = DesktopWindow(root, Path(temp))
                            root.deiconify()
                            for size in ("910x560", "1100x740"):
                                root.geometry(size)
                                for tab in (desktop.package_tab, desktop.history_tab, desktop.context_tab,
                                            desktop.model_tab, desktop.settings_tab, desktop.guide_tab, desktop.analytics_tab):
                                    desktop.tabs.select(tab)
                                    root.update()
                                    for key, (button, label) in desktop.nav_buttons.items():
                                        self.assertTrue(button.winfo_ismapped(), label)
                                        self.assertGreaterEqual(button.winfo_height(), button.winfo_reqheight(), label)
                                        expected = "Icon.NavSelected.TButton" if key == str(tab) else "Icon.Nav.TButton"
                                        self.assertEqual(str(button.cget("style")), expected)
                                        self.assertTrue(button.cget("image"))
                                    self.assertTrue(desktop.server_status.winfo_ismapped())
                                    self.assertTrue(desktop.chrome_status.winfo_ismapped())
                                    self.assertNotIn("(0)", str(desktop.nav_buttons[str(desktop.package_tab)][0].cget("text")))
                                    if tab == desktop.package_tab:
                                        self.assertTrue(desktop.preview_button.winfo_ismapped())
                                        self.assertTrue(desktop.apply_button.winfo_ismapped())
                                        desktop.populate_folder_menu()
                    finally:
                        root.destroy()
            root = tk.Tk()
            try:
                configure_classic(root)
                table = SelectionTable(root, [("file", "File", 120, True)], lambda: None)
                table.pack(fill="both", expand=True)
                root.update()
                bars = [w for w in table.winfo_children() if w.winfo_class() == "TScrollbar"]
                self.assertFalse(any(w.winfo_manager() for w in bars))
                table.replace((str(i), (str(i),)) for i in range(40))
                root.update()
                self.assertTrue(any(w.winfo_manager() for w in bars))
                table.replace([])
                root.update()
                self.assertFalse(any(w.winfo_manager() for w in bars))
            finally:
                root.destroy()
        finally:
            set_language(previous)

    def test_dark_dropdown_states_and_project_status(self):
        from src.fable_realm.ui.eidos_classic_theme import FIELD, TEXT
        from src.fable_realm.ui.eidos_projects_window import ProjectsWindow

        root = tk.Tk()
        try:
            root.withdraw()
            style = configure_classic(root)
            for name in ("TMenubutton", "TCombobox"):
                for states in (("active",), ("pressed",), ("readonly", "active")):
                    self.assertIn(style.lookup(name, "background", states),
                                  ("#2B4053", "#12232E"))
                    self.assertEqual(style.lookup(name, "foreground", states), TEXT)
                self.assertEqual(style.lookup(name, "background", ("disabled", "active")), "#1A2331")
            self.assertEqual(style.lookup("TCombobox", "fieldbackground", ("readonly", "active")), FIELD)
            registry = Mock()
            registry.load.return_value = []
            projects = ProjectsWindow(root, registry)
            projects.window.geometry("630x350")
            projects.status.configure(text="Long diagnostic text " * 12)
            projects.window.update()
            self.assertTrue(projects.status.winfo_ismapped())
            self.assertGreaterEqual(projects.status.winfo_height(), projects.status.winfo_reqheight())
        finally:
            root.destroy()

    def test_small_setup_viewport_keeps_confirmation_visible(self):
        from src.fable_realm.ui.eidos_setup_wizard import SetupWizard
        from src.fable_realm.infrastructure import eidos_setup as setup

        root = tk.Tk()
        root.withdraw()
        results = []
        def long_diagnostics(wizard):
            wizard.environment[0].configure(text="Long diagnostic text " * 120)
            wizard.notice.configure(text="Final notice")
        def inspect_dialog():
            dialog = next(w for w in root.winfo_children() if isinstance(w, tk.Toplevel))
            try:
                dialog.geometry("720x480")
                dialog.update_idletasks()
                def descendants(widget):
                    for child in widget.winfo_children():
                        yield child
                        yield from descendants(child)
                widgets = list(descendants(dialog))
                canvas = next(w for w in widgets if isinstance(w, tk.Canvas))
                finish = next(w for w in widgets if w.winfo_class() == "TButton"
                              and str(w.cget("style")) == "Primary.TButton")
                results.append((canvas.yview()[1] < 1.0, finish.winfo_ismapped(),
                                finish.winfo_height() >= finish.winfo_reqheight()))
                canvas.yview_moveto(1)
                results.append(canvas.yview()[1] == 1.0)
            finally:
                dialog.destroy()
        try:
            with TemporaryDirectory() as temp, patch.object(setup, "auto_start_enabled", return_value=False), patch.object(SetupWizard, "refresh", long_diagnostics):
                root.after(100, inspect_dialog)
                SetupWizard(root, Path(temp))
            self.assertEqual(results, [(True, True, True), True])
        finally:
            root.destroy()

    def test_scaled_dev_navigation_can_scroll_to_every_work_tab(self):
        import os
        from src.fable_realm.ui.eidos_text import language, set_language

        previous = language()
        try:
            with TemporaryDirectory() as temp, patch.dict(os.environ, {"LOCALAPPDATA": str(Path(temp) / "local")}):
                for code in ("en", "pl"):
                    set_language(code)
                    for scale in (4 / 3, 5 / 3, 2.0):
                        root = tk.Tk()
                        original_scale = float(root.tk.call("tk", "scaling"))
                        try:
                            root.withdraw()
                            root.tk.call("tk", "scaling", scale)
                            with patch("src.fable_realm.ui.eidos_desktop_window.developer_build", return_value=True), patch.object(DesktopWindow, "refresh_analytics", return_value=None), patch.object(DesktopWindow, "refresh_dev_access"):
                                desktop = DesktopWindow(root, Path(temp))
                                root.deiconify()
                                for geometry in ("910x560", "1100x740"):
                                    root.geometry(geometry)
                                    root.update()
                                    self.assertTrue(desktop.dev_button.winfo_ismapped())
                                    self.assertGreaterEqual(desktop.dev_button.winfo_height(), desktop.dev_button.winfo_reqheight())
                                    self.assertEqual(str(ttk.Style(root).lookup("Nav.TButton", "anchor")), "center")
                                    style = ttk.Style(root)
                                    for name in ("Icon.Nav.TButton", "Icon.NavSelected.TButton"):
                                        self.assertEqual(str(style.lookup(name, "anchor")), "w")
                                    self.assertEqual(str(style.lookup("NavSelected.TButton", "anchor")), "center")
                                    for icon in desktop.nav_icons.values():
                                        self.assertGreaterEqual(icon.height(), 20)
                                        self.assertTrue(icon.transparency_get(icon.width() - 1, 0))
                                    viewport = desktop.nav_viewport
                                    work_buttons = [button for button, _ in desktop.nav_buttons.values()] + [desktop.dev_button]
                                    self.assertEqual(len({(b.winfo_width(), b.winfo_height()) for b in work_buttons}), 1)
                                    self.assertEqual(len({b.winfo_rootx() for b in work_buttons}), 1)
                                    self.assertEqual(len({str(b.cget("image")) for b in work_buttons}), len(work_buttons))
                                    for button in work_buttons:
                                        button.focus_force()
                                        root.update()
                                        self.assertGreaterEqual(button.winfo_height(), button.winfo_reqheight())
                                        self.assertGreaterEqual(button.winfo_width(), button.winfo_reqwidth())
                                        top = button.winfo_rooty() - viewport.winfo_rooty()
                                        self.assertGreaterEqual(top, -2)
                                        self.assertLessEqual(top + button.winfo_height(), viewport.winfo_height() + 2)
                        finally:
                            root.tk.call("tk", "scaling", original_scale)
                            root.destroy()
        finally:
            set_language(previous)

    def test_model_advice_starts_at_top_and_translates_dynamic_policy(self):
        from src.fable_realm.ui.eidos_report_panels import ReportPanels
        from src.fable_realm.ui.eidos_text import language, set_language, tr
        from src.fable_realm.infrastructure import eidos_model_advice as models
        previous = language()
        root = tk.Tk()
        try:
            set_language("pl")
            root.geometry("620x300")
            configure_classic(root)
            panel = ReportPanels(root)
            panel.pack(fill="both", expand=True)
            scope = models.SCOPES[0]
            panel.model_advice("test", models.recommend(scope, {}), models.report(scope, {}, 4, True), {}, 4, True)
            root.update()
            self.assertEqual(panel.canvas.yview()[0], 0)
            texts = [panel.canvas.itemcget(i, "text") for i in panel.canvas.find_all() if panel.canvas.type(i) == "text"]
            self.assertIn(tr("Suggested model"), texts)
            self.assertTrue(any("Wykluczone zadania" in t and "4" in t for t in texts))
            self.assertTrue(any("Reguła historyczna" in t and str(models.MIN_BUILD_TASKS) in t for t in texts))
            root.geometry("590x300")
            root.update()
            self.assertEqual(panel.canvas.yview()[0], 0)
            panel.canvas.yview_moveto(1)
            panel.model_advice("test", models.recommend(scope, {}), models.report(scope, {}, 4, True), {}, 4, True)
            root.update()
            self.assertEqual(panel.canvas.yview()[0], 0)
        finally:
            set_language(previous)
            root.destroy()

    def test_original_sidebar_pixel_maps(self):
        from src.fable_realm.ui.eidos_desktop_window import NAV_PIXELS, ICON_PALETTE
        self.assertEqual(len(set(NAV_PIXELS.values())), 9)
        for name, rows in NAV_PIXELS.items():
            self.assertEqual(len(rows), 20, name)
            self.assertTrue(all(len(row) == 20 for row in rows), name)
            self.assertFalse(set("".join(rows)) - set(ICON_PALETTE) - {"."}, name)

    def test_footer_keeps_all_status_labels_visible_at_high_dpi(self):
        import os
        from src.fable_realm.ui.eidos_text import language, set_language, tr

        previous = language()
        try:
            with TemporaryDirectory() as temp, patch.dict(os.environ, {"LOCALAPPDATA": str(Path(temp) / "local")}):
                for code in ("en", "pl"):
                    set_language(code)
                    for dev in (True, False):
                        root = tk.Tk()
                        original_scale = float(root.tk.call("tk", "scaling"))
                        try:
                            root.withdraw()
                            root.tk.call("tk", "scaling", 2.0)
                            with patch("src.fable_realm.ui.eidos_desktop_window.developer_build", return_value=dev), patch.object(DesktopWindow, "refresh_analytics"), patch.object(DesktopWindow, "refresh_dev_access"):
                                desktop = DesktopWindow(root, Path(temp))
                                desktop.server_status.configure(text=tr("Stopping server..."))
                                desktop.chrome_status.configure(text=tr("Chrome: awaiting report"))
                                root.deiconify()
                                for geometry in ("910x560", "1100x740", "1600x900", "910x560"):
                                    root.geometry(geometry)
                                    root.update()
                                    for group in desktop.server_status.master.master.winfo_children():
                                        for label in group.winfo_children():
                                            if label.winfo_class() == "TLabel":
                                                self.assertTrue(label.winfo_ismapped())
                                                self.assertGreaterEqual(label.winfo_width(), label.winfo_reqwidth())
                        finally:
                            root.tk.call("tk", "scaling", original_scale)
                            root.destroy()
        finally:
            set_language(previous)

    def test_chrome_status_reports_observation_not_live_connection(self):
        app = DesktopWindow.__new__(DesktopWindow)
        app.chrome_status = Mock()
        app.chrome_status.cget.return_value = ""
        app.server = Mock()
        app.chrome_identity = "a" * 32
        app.chrome_registration = "registered"
        with patch("src.fable_realm.ui.eidos_desktop_window.tr", side_effect=lambda text: text):
            app.server.reported_chrome_version.return_value = None
            app.update_chrome_status()
            app.chrome_status.configure.assert_any_call(text="Chrome: awaiting report")
            app.server.reported_chrome_version.return_value = ("0.2.36", 12)
            app.update_chrome_status()
            app.chrome_status.configure.assert_any_call(text="Chrome: report received")
            app.chrome_registration = "missing"
            app.update_chrome_status()
            app.chrome_status.configure.assert_any_call(text="Chrome: not paired")

    def test_analytics_toolbar_initializes_with_hidden_scrollbar(self):
        from datetime import date
        from src.fable_realm.ui.eidos_report_panels import ReportPanels
        root = tk.Tk()
        try:
            root.withdraw()
            configure_classic(root)
            panels = ReportPanels(root)
            panels.pack(fill="both", expand=True)
            self.assertFalse(panels._scroll.winfo_manager())
            panels.analytics(None, "demo", date.today(), date.today(), include_codex=True)
            root.update_idletasks()
            self.assertEqual(len(panels._views), 4)
            self.assertTrue(panels._views["Overview"].winfo_manager())
        finally:
            root.destroy()

    def test_drag_interval_tracks_refresh_with_safe_fallback_and_cap(self):
        for refresh, expected in ((24,24),(30,30),(50,50),(59,59),(60,60),
                                  (75,75),(90,90),(120,120),(144,120),(240,120),
                                  (0,60),(1,60),(-1,60),(None,60)):
            self.assertAlmostEqual(drag_interval(refresh), 1/expected)

    def test_adaptive_cadence_keeps_120_hz_and_60_hz_behavior(self):
        for refresh, should_skip in ((60,True),(120,False)):
            limit=MoveCadence()
            limit.interval=drag_interval(refresh)
            limit.enter((10,20,1100,740))
            pos=WindowPosition(x=11,y=21,flags=SWP_NOSIZE)
            limit.moving=True
            self.assertFalse(limit.propose(pos,1.0,True))
            limit.moving=True
            self.assertEqual(limit.propose(pos,1.010,True),should_skip)

    def test_drag_coalesces_intermediate_positions_and_keeps_latest(self):
        limit = MoveCadence()
        limit.enter((10, 20, 1100, 740))
        pos = WindowPosition(x=11, y=21, flags=SWP_NOSIZE)
        limit.moving = True
        self.assertFalse(limit.propose(pos, 1.0, True))
        limit.last_rect = (11, 21, 1100, 740)
        for n in range(1, 11):
            limit.moving = True
            pos.x, pos.y = 11+n, 21+n
            self.assertTrue(limit.propose(pos, 1.0+n/1000, True))
        self.assertEqual(limit.finish(limit.last_rect), (21, 31))
        self.assertIsNone(limit.finish((21, 31, 1100, 740)))

    def test_drag_keyboard_resize_snap_cancel_and_release(self):
        limit = MoveCadence()
        base = (10, 20, 1100, 740)
        pos = WindowPosition(x=100, y=200, flags=SWP_NOSIZE)
        def pending():
            limit.enter(base)
            limit.moving = True
            self.assertFalse(limit.propose(pos, 1.0, True))
            limit.moving = True
            self.assertTrue(limit.propose(pos, 1.001, True))
        pending()
        limit.moving = True
        self.assertFalse(limit.propose(pos, 1.002, False))
        self.assertIsNone(limit.finish(base))
        pending()
        # A non-moving native placement supersedes a queued drag (snap/escape).
        self.assertFalse(limit.propose(pos, 1.002, True))
        self.assertIsNone(limit.finish(base))
        pending()
        limit.moving = True
        resized = WindowPosition(x=0,y=0,cx=1200,cy=800,flags=0)
        self.assertFalse(limit.propose(resized, 1.002, True))
        self.assertIsNone(limit.finish((0,0,1200,800)))
        pending()
        self.assertIsNone(limit.finish(base, cancelled=True))
        pending()
        self.assertIsNone(limit.finish((50,50,1100,740)))
        pending()
        limit.cancel()
        self.assertIsNone(limit.finish(base))

    @unittest.skipUnless(sys.platform == "win32", "Windows native move loop")
    def test_limiter_installs_and_survives_hide_restore(self):
        root = tk.Tk()
        try:
            root.withdraw()
            root.geometry("300x200+20000+20000")
            root.deiconify()
            root.update_idletasks()
            install_move_limiter(root)
            limiter = root._eidos_move_limiter
            self.assertTrue(limiter.hwnd)
            self.assertIsInstance(monitor_refresh_hz(limiter.hwnd), int)
            self.assertGreaterEqual(drag_interval(monitor_refresh_hz(limiter.hwnd)), 1/120)
            root.withdraw()
            root.deiconify()
            root.update()
            self.assertEqual(limiter.hwnd, limiter.user.GetParent(root.winfo_id()))
            self.assertIsNone(limiter.cadence.start)
        finally:
            root.destroy()

    @unittest.skipUnless(sys.platform == "win32", "Windows per-window mapping")
    def test_classic_windows_and_source_dialogs_share_limiter(self):
        root=tk.Tk()
        try:
            root.withdraw()
            root.geometry("300x200+20000+20000")
            classic=tk.Toplevel(root)
            classic.withdraw()
            classic.geometry("300x200+20000+20000")
            dialog=tk.Toplevel(root)
            dialog.withdraw()
            dialog.geometry("300x200+20000+20000")
            configure_classic(root)
            configure_classic(classic)
            configure_window_motion(dialog)
            for window in (root,classic,dialog):
                window.deiconify()
                window.update()
                self.assertTrue(window._eidos_move_limiter.hwnd)
                original=window._eidos_move_limiter
                configure_window_motion(window)
                window.withdraw()
                window.deiconify()
                window.update()
                self.assertIs(window._eidos_move_limiter, original)
            self.assertEqual(len({w._eidos_move_limiter.hwnd for w in (root,classic,dialog)}),3)
        finally:
            root.destroy()

    def test_owner_placement_and_removed_monitor_clamp(self):
        parent=Mock(winfo_viewable=Mock(return_value=True),winfo_rootx=Mock(return_value=1300),
                    winfo_rooty=Mock(return_value=100),winfo_width=Mock(return_value=1100),winfo_height=Mock(return_value=740))
        child=Mock()
        with patch("src.fable_realm.ui.eidos_classic_theme.monitor_work_area",return_value=(0,0,2560,1040)):
            place_owned_window(child,parent,760,420)
            child.geometry.assert_called_once_with("760x420+1470+260")
        parent.winfo_viewable.return_value=False
        child.reset_mock()
        place_owned_window(child,parent,760,420)
        child.geometry.assert_not_called()
        parent._eidos_startup_placement = {"x":1300,"y":100,"width":1100,"height":740}
        with patch("src.fable_realm.ui.eidos_classic_theme.monitor_work_area",return_value=(0,0,2560,1040)):
            place_owned_window(child,parent,760,420)
        child.geometry.assert_called_once_with("760x420+1470+260")
        parent.winfo_viewable.return_value=True
        child.reset_mock()
        # A stale Tk origin must not override the actual native parent rectangle.
        with patch("src.fable_realm.ui.eidos_classic_theme.native_window_rectangle",return_value=(1550,200,1116,780)), patch("src.fable_realm.ui.eidos_classic_theme.monitor_work_area",return_value=(0,0,2800,1400)):
            place_owned_window(child,parent,760,420)
        child.geometry.assert_called_once_with("760x420+1720+360")
        self.assertEqual(clamp_window_position(-2000,-500,760,420,(-1920,0,0,1040)),(-1920,0))
        self.assertEqual(clamp_window_position(5000,3000,760,420,(0,0,1920,1040)),(1144,580))

    @unittest.skipUnless(sys.platform == "win32", "Windows native placement")
    def test_native_child_placement_follows_move_and_hidden_startup_owner(self):
        root=tk.Tk()
        try:
            root.withdraw()
            root.attributes("-alpha",0)
            root.geometry("400x300+20+40")
            root.deiconify()
            root.update()
            root.geometry("400x300+500+120")
            root.update()
            parent_rect=native_window_rectangle(root)
            self.assertIsNotNone(parent_rect)
            child=tk.Toplevel(root)
            child.withdraw()
            child.attributes("-alpha",0)
            place_owned_window(child,root,200,120)
            child.deiconify()
            child.update()
            actual=native_window_rectangle(child)
            self.assertGreater(actual[0],parent_rect[0])
            self.assertGreater(actual[1],parent_rect[1])
            child.destroy()
            root.withdraw()
            root._eidos_startup_placement={"x":500,"y":120,"width":400,"height":300}
            child=tk.Toplevel(root)
            child.withdraw()
            child.attributes("-alpha",0)
            place_owned_window(child,root,200,120)
            child.deiconify()
            child.update()
            self.assertEqual(native_window_rectangle(child)[:2],actual[:2])
            child.destroy()
        finally:
            root.destroy()

    @unittest.skipUnless(sys.platform == "win32", "Windows native placement")
    def test_project_selector_uses_actual_owner_and_saved_startup_position(self):
        from src.fable_realm.ui.eidos_projects_window import ProjectsWindow
        root=tk.Tk()
        try:
            root.withdraw()
            root.attributes("-alpha",0)
            root.geometry("1000x600+500+100")
            root.deiconify()
            root.update()
            parent_rect=native_window_rectangle(root)
            self.assertIsNotNone(parent_rect)
            original=tk.Toplevel
            def invisible(owner):
                window=original(owner)
                window.withdraw()
                window.attributes("-alpha",0)
                return window
            registry=Mock()
            registry.load.return_value=[]
            with patch("src.fable_realm.ui.eidos_projects_window.tk.Toplevel",side_effect=invisible):
                chooser=ProjectsWindow(root,registry)
                root.update()
                actual=native_window_rectangle(chooser.window)
                self.assertGreaterEqual(actual[0],parent_rect[0])
                self.assertEqual(str(chooser.window.transient()),str(root))
                chooser.window.destroy()
                root.withdraw()
                root._eidos_startup_placement={"x":500,"y":100,"width":1000,"height":600}
                chooser=ProjectsWindow(root,registry)
                chooser.window.update()
                self.assertEqual(native_window_rectangle(chooser.window)[:2],actual[:2])
                chooser.window.destroy()
        finally:
            root.destroy()

    def test_main_window_state_roundtrip_and_invalid_data(self):
        with TemporaryDirectory() as d:
            path=Path(d)/"state.json"
            self.assertIsNone(load_main_window_state(path))
            win=Mock(state=Mock(return_value="normal"),winfo_x=Mock(return_value=1200),winfo_y=Mock(return_value=60),winfo_width=Mock(return_value=1100),winfo_height=Mock(return_value=740))
            save_main_window_state(win,True,path)
            state=load_main_window_state(path)
            self.assertEqual((state['x'],state['y'],state['server_running']),(1200,60,True))
            with patch("src.fable_realm.ui.eidos_classic_theme.monitor_work_area",return_value=(0,0,1920,1040)):
                restore_main_window_state(win,state)
                win.geometry.assert_called_once_with("1100x740+804+60")
            win.state.return_value="zoomed"
            save_main_window_state(win,False,path)
            self.assertFalse(load_main_window_state(path)['server_running'])
            path.write_text('{"version":1}',encoding='utf8')
            self.assertIsNone(load_main_window_state(path))

    def test_git_inventory_does_not_open_console(self):
        import subprocess
        from tools.eidos.project_index import git_output
        with patch('tools.eidos.project_index.subprocess.run',return_value=Mock(returncode=0,stderr=b'',stdout=b'hello')) as run:
            self.assertEqual(git_output(Path('project'),'ls-files'),b'hello')
            self.assertEqual(run.call_args.kwargs['creationflags'],getattr(subprocess,'CREATE_NO_WINDOW',0))

    def test_source_sizes_and_missing_file(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            (root / "hello.py").write_bytes(b"hello")
            self.assertEqual(source_size(root, ["hello.py"]), 5)
            self.assertEqual(source_size(root, []), 0)
            self.assertIsNone(source_size(root, ["missing.py"]))
            self.assertIsNone(source_size(root, ["../hello.py"]))

    def test_selection_replacement_and_duplicate_labels(self):
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        try:
            root.withdraw()
            configure_classic(root)
            changed = Mock()
            table = SelectionTable(root, (("name", "Name", 100, True),), changed)
            table.replace([("a", ("same",)), ("b", ("same",))])
            table.set("b")
            root.update()
            self.assertEqual(table.get(), "b")
            changed.assert_not_called()
            table.replace([("b", ("same",)), ("a", ("same",))])
            root.update()
            self.assertEqual(table.get(), "b")
            changed.assert_not_called()
            table.table.selection_set("1")
            root.update()
            self.assertEqual(table.get(), "a")
            changed.assert_called_once()
            table.replace([("b", ("same",))])
            root.update()
            self.assertEqual(table.get(), "")
            self.assertEqual(changed.call_count, 1)
        finally:
            root.destroy()

    def test_stale_review_cannot_confirm_another_package_or_run(self):
        desktop = DesktopWindow.__new__(DesktopWindow)
        desktop.busy = False
        desktop.closing = False
        desktop.native_workspace = True
        desktop.root = Path("workspace")
        desktop.clear_review = Mock()
        desktop.package = Mock()
        desktop.package.get.return_value = "b"
        desktop.catalog = {"b": Path("b.eidos.json")}
        desktop.run = Mock()
        desktop.run.get.return_value = "b"
        desktop.runs = {"b": {"Run ID": "second"}}
        with patch("src.fable_realm.ui.eidos_desktop_window.messagebox.askyesno") as confirm:
            desktop.reviewed = ("apply", "a.eidos.json", "signature", 1)
            desktop.confirm_change("apply")
            desktop.reviewed = ("rollback", "first", "signature", 1)
            desktop.confirm_change("rollback")
            confirm.assert_not_called()
            self.assertEqual(desktop.clear_review.call_count, 2)


if __name__ == "__main__":
    unittest.main()
