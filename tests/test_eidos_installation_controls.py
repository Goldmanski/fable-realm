from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch
from tempfile import TemporaryDirectory
import os
import tkinter as tk

from src.fable_realm.ui import eidos_desktop as launcher
from src.fable_realm.ui import eidos_desktop_window as desktop
from src.fable_realm.ui import eidos_setup_wizard as wizard
from src.fable_realm.ui.eidos_text import set_language


class InstallationControlsTest(TestCase):
    def tearDown(self):
        set_language("en")

    def test_uninstall_requires_managed_launcher_and_confirmation(self):
        app = desktop.DesktopWindow.__new__(desktop.DesktopWindow)
        app.busy = app.closing = app.uninstall_requested = False
        app.close = Mock()
        app.window = Mock()
        app.host_root = Path("isolated-installation")
        with patch.object(launcher,"can_request_uninstall",return_value=False), patch.object(desktop.messagebox,"askyesno") as ask:
            app.request_uninstall()
            ask.assert_not_called()
        with patch.object(launcher,"can_request_uninstall",return_value=True), patch.object(desktop.messagebox,"askyesno",return_value=False):
            app.request_uninstall()
            self.assertFalse(app.uninstall_requested)
            app.close.assert_not_called()
        with patch.object(launcher,"can_request_uninstall",return_value=True), patch.object(desktop.messagebox,"askyesno",return_value=True):
            app.busy=True
            app.request_uninstall()
            app.close.assert_not_called()
            app.busy=False
            app.request_uninstall()
            self.assertTrue(app.uninstall_requested)
            app.close.assert_called_once()

    def test_uninstall_blocked_while_pending_and_recovery_cancel_is_read_only(self):
        app = desktop.DesktopWindow.__new__(desktop.DesktopWindow)
        app.busy = app.closing = app.uninstall_requested = False
        app.close = Mock()
        app.window = Mock()
        app.host_root = Path("isolated-installation")
        app.dev_access = Mock()
        app.sync_inbox_access = Mock()
        with patch.object(launcher,"can_request_uninstall",return_value=True), patch.object(desktop.product_update,"pending_product_present",return_value=True), patch.object(desktop.messagebox,"askyesno") as ask, patch.object(desktop.messagebox,"showerror"):
            app.request_uninstall()
            ask.assert_not_called()
            app.close.assert_not_called()
        preview={"state":"Pending ticket without a product copy.","paths":["pending-product.ticket"],"signature":"signature"}
        with patch.object(desktop.product_update,"recovery_review",return_value=preview), patch.object(desktop.product_update,"quarantine_pending_product") as move, patch.object(desktop.messagebox,"askyesno",return_value=False):
            app.recover_product()
            move.assert_not_called()

    def test_one_shot_start_preserves_auto_start_preference(self):
        instance=wizard.SetupWizard.__new__(wizard.SetupWizard)
        instance.desktop=None
        instance.root=Path("example")
        instance.refresh=Mock()
        instance.port_state="free"
        instance.ready=True
        instance.auto_start=Mock()
        instance.auto_start.get.return_value=False
        instance.window=Mock()
        instance.start_after_selection=False
        with patch.object(wizard.setup,"record_review") as record:
            instance.start_server()
            record.assert_called_once_with(instance.root,auto_start=False)
        self.assertTrue(instance.start_after_selection)
        instance.window.destroy.assert_called_once()

    def test_busy_port_and_failed_review_do_not_start(self):
        instance=wizard.SetupWizard.__new__(wizard.SetupWizard)
        instance.desktop=None
        instance.root=Path("example")
        instance.refresh=Mock()
        instance.ready=True
        instance.port_state="occupied"
        instance.auto_start=Mock()
        instance.auto_start.get.return_value=True
        instance.window=Mock()
        instance.start_after_selection=False
        with patch.object(wizard.setup,"record_review") as record:
            instance.start_server()
            record.assert_not_called()
        instance.port_state="free"
        with patch.object(wizard.setup,"record_review",side_effect=ValueError("test")), patch.object(wizard.messagebox,"showerror") as error:
            instance.start_server()
            error.assert_called_once()
        self.assertFalse(instance.start_after_selection)
        instance.window.destroy.assert_not_called()

    def test_project_cancel_starts_nothing_and_chosen_project_starts_once(self):
        with TemporaryDirectory() as temp:
            path=Path(temp)
            fake_window=Mock()
            fake_window.after.side_effect=lambda delay,fn:fn()
            fake_app=Mock()
            fake_app.closing=False
            fake_app.uninstall_requested=False
            fake_app.next_project=None
            fake_app.server.running.return_value=False
            for selection in (None,path/"project"):
                fake_app.reset_mock()
                fake_window.reset_mock()
                with patch.object(desktop.tk,"Tk",return_value=fake_window), patch.object(desktop,"load_language"), patch.object(desktop,"legacy_project",return_value=False), patch.object(desktop,"DesktopWindow",return_value=fake_app) as create, patch("src.fable_realm.ui.eidos_projects_window.choose_project",return_value=selection), patch.object(wizard,"SetupWizard",return_value=Mock(start_after_selection=True)), patch.object(wizard.setup,"auto_start_enabled",return_value=False):
                    desktop.show_window(path,standalone=True,force_setup=True)
                if selection is None:
                    create.assert_not_called()
                    fake_app.toggle_server.assert_not_called()
                else:
                    create.assert_called_once()
                    fake_app.toggle_server.assert_called_once()

    def test_startup_chooser_receives_saved_placement_before_root_is_mapped(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            window=Mock()
            state={"version":1,"x":1000,"y":80,"width":1100,"height":740,"server_running":False}
            def selection(parent, **kwargs):
                self.assertEqual(parent._eidos_startup_placement,state)
                parent.withdraw.assert_called_once()
                parent.deiconify.assert_not_called()
                return None
            with patch.object(desktop.tk,"Tk",return_value=window), patch.object(desktop,"load_language"), patch.object(desktop,"load_main_window_state",return_value=state), patch("src.fable_realm.ui.eidos_projects_window.choose_project",side_effect=selection) as choose, patch.object(wizard.setup,"setup_reviewed",return_value=True):
                desktop.show_window(root,standalone=True)
                choose.assert_called_once()

    def test_resume_reopens_valid_project_and_restarts_running_server(self):
        with TemporaryDirectory() as temp:
            root=Path(temp); selected=root/'project'
            window=Mock(); window.after.side_effect=lambda delay,fn:fn()
            view=Mock(next_project=None,uninstall_requested=False,product_update_requested=False,closing=False)
            view.server.running.return_value=False
            state={'version':1,'x':100,'y':100,'width':1100,'height':740,'server_running':True}
            with patch.object(desktop.tk,'Tk',return_value=window), patch.object(desktop,'load_language'), patch.object(desktop,'legacy_project',return_value=False), patch.object(desktop,'DesktopWindow',return_value=view) as create, patch.object(desktop,'load_main_window_state',return_value=state), patch.object(desktop,'restore_main_window_state') as restore, patch.object(desktop,'resume_project',return_value=selected), patch('src.fable_realm.ui.eidos_projects_window.choose_project') as choose, patch.object(wizard.setup,'setup_reviewed',return_value=True), patch.object(wizard.setup,'auto_start_enabled',return_value=False):
                desktop.show_window(root,standalone=True,resume=True)
                choose.assert_not_called()
                create.assert_called_once_with(window,selected,host_root=root.resolve(),native_workspace=False)
                restore.assert_called_once_with(window,state)
                view.toggle_server.assert_called_once()
                window.mainloop.assert_called_once()

    def test_resume_project_rejects_missing_or_invalid_registry_entry(self):
        from src.fable_realm.infrastructure.eidos_project_registry import ProjectRegistry
        with patch.object(ProjectRegistry,'load',return_value=[Path('missing')]), patch.object(ProjectRegistry,'open',side_effect=ValueError('not a project')):
            self.assertIsNone(desktop.resume_project())

    def test_uninstall_handoff_is_returned_after_app_exit(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            window=Mock()
            view=Mock(next_project=None,uninstall_requested=True)
            with patch.object(desktop.tk,"Tk",return_value=window), patch.object(desktop,"load_language"), patch.object(desktop,"legacy_project",return_value=False), patch.object(desktop,"DesktopWindow",return_value=view), patch("src.fable_realm.ui.eidos_projects_window.choose_project",return_value=root), patch.object(wizard.setup,"setup_reviewed",return_value=True), patch.object(wizard.setup,"auto_start_enabled",return_value=False):
                self.assertEqual(desktop.show_window(root,standalone=True),launcher.UNINSTALL_EXIT)
                window.mainloop.assert_called_once()

    def test_polish_wizard_checkbox_visible_and_one_shot_button_enabled(self):
        root=tk.Tk()
        try:
            root.withdraw()
            set_language("pl")
            with TemporaryDirectory() as temp:
                path=Path(temp)
                (path/"install-manifest.txt").write_text("test")
                (path/"eidos-chrome").mkdir()
                (path/"eidos-chrome"/"manifest.json").write_text("{}")
                instance=wizard.SetupWizard.__new__(wizard.SetupWizard)
                result=[]
                def check():
                    try:
                        instance.window.attributes("-alpha",0.0)
                        instance.window.geometry("720x600")
                        instance.window.update_idletasks()
                        check=instance.auto_start_check
                        self.assertTrue(check.winfo_ismapped())
                        self.assertGreaterEqual(check.winfo_height(),check.winfo_reqheight())
                        self.assertEqual(str(instance.server[1].cget("state")),"normal")
                        self.assertTrue(instance.notice.winfo_ismapped())
                        self.assertGreaterEqual(instance.notice.winfo_height(),instance.notice.winfo_reqheight())
                        self.assertFalse(instance.auto_start.get())
                        instance.server[1].invoke()
                        result.append(True)
                    except BaseException as error:
                        result.append(error)
                        instance.window.destroy()
                with patch.dict(os.environ,{"LOCALAPPDATA":str(path/"local")}), patch("src.fable_realm.infrastructure.eidos_runtime.STANDALONE",True), patch.object(wizard.setup,"environment",return_value=(True,"3.11.16","git version test")), patch.object(wizard.setup,"storage_status",return_value=("ready",str(path/"independent-data"))), patch.object(wizard.setup,"port_status",return_value="free"), patch.object(wizard.host,"registered_value",return_value=None), patch.object(wizard.setup,"installed_extensions",return_value={}), patch.object(wizard.setup,"configured_extensions",return_value={"a"*32}), patch.object(wizard.setup,"chrome_executable",return_value=Path("chrome.exe")), patch.object(wizard.setup,"record_review") as record:
                    root.after(100,check)
                    instance.__init__(root,path)
                    record.assert_called_once_with(path,auto_start=False)
                self.assertEqual(result,[True])
                self.assertTrue(instance.start_after_selection)
        finally:
            root.destroy()

    def test_managed_uninstall_button_fits_minimum_workbench(self):
        root=tk.Tk()
        try:
            root.attributes("-alpha",0.0)
            set_language("pl")
            with TemporaryDirectory() as temp, patch.dict(os.environ,{"LOCALAPPDATA":str(Path(temp)/"local")}), patch.object(desktop.DesktopWindow,"refresh_analytics",return_value=None), patch.object(launcher,"can_request_uninstall",return_value=True):
                app=desktop.DesktopWindow(root,Path(temp))
                app.tabs.select(app.settings_tab)
                def walk(widget):
                    for child in widget.winfo_children():
                        yield child
                        yield from walk(child)
                button=next(child for child in walk(app.settings_tab)
                    if child.winfo_class()=="TButton" and child.cget("text")=="Odinstaluj EIDOS")
                for size in ("1100x740","910x560"):
                    root.geometry(size)
                    root.update()
                    self.assertTrue(button.winfo_ismapped())
                    self.assertGreaterEqual(button.winfo_height(),button.winfo_reqheight())
                    self.assertGreaterEqual(button.winfo_width(),button.winfo_reqwidth())
        finally:
            root.destroy()
