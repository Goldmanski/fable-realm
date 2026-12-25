"""Classic setup window. Detection is read-only; each repair needs confirmation."""
import sqlite3
import subprocess
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from tools.eidos import storage_migration
from ..infrastructure import eidos_setup as setup
from . import eidos_chrome_host as host
from .eidos_desktop_server import PORT
from .eidos_classic_theme import (BACKGROUND, SPACE_2, SPACE_3, SPACE_4,
                                  configure_classic, apply_window_icon, brand_heading, place_owned_window,
                                  auto_scrollbar, fit_label_width)
from .eidos_text import tr


class SetupWizard:
    def __init__(self, parent, root, *, desktop=None):
        self.parent = parent
        self.root = root
        self.desktop = desktop
        self.start_after_selection = False
        self.window = tk.Toplevel(parent)
        self.window.withdraw()
        self.window.title(tr("EIDOS Setup"))
        self.window.geometry("760x625")
        self.window.minsize(720, 600)
        self.window.configure(background=BACKGROUND)
        configure_classic(self.window)
        apply_window_icon(self.window)
        self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)
        if parent.winfo_viewable():
            self.window.transient(parent)
        header = ttk.Frame(self.window, padding=(SPACE_4, SPACE_3))
        header.pack(fill="x")
        brand_heading(header, tr("EIDOS SETUP")).pack(side="left")
        ttk.Button(header, text=tr("Refresh checks"), command=self.refresh).pack(side="right")
        ttk.Separator(self.window).pack(fill="x")
        footer = ttk.Frame(self.window, padding=SPACE_4)
        footer.pack(side="bottom", fill="x")
        # Keep the automatic startup choice in the fixed footer, not in the
        # body where long diagnostics can push it outside the visible window.
        self.auto_start = tk.BooleanVar(master=self.window, value=setup.auto_start_enabled(self.root))
        self.auto_start_check = ttk.Checkbutton(footer,
            text=tr("Start local server automatically when opening a project"), variable=self.auto_start)
        self.auto_start_check.pack(anchor="w", pady=(0, SPACE_2))
        footer_actions = ttk.Frame(footer)
        footer_actions.pack(fill="x")
        ttk.Button(footer_actions, text=tr("Continue later"), command=self.window.destroy).pack(side="left")
        ttk.Button(footer_actions, text=tr("Create shortcut"), command=self.make_shortcut).pack(side="left", padx=SPACE_2)
        self.finish_button = ttk.Button(footer_actions, text=tr("Finish"), style="Primary.TButton", command=self.finish)
        self.finish_button.pack(side="right")
        ttk.Separator(self.window).pack(side="bottom", fill="x")
        # Keep the header and confirmation footer visible when diagnostics grow.
        viewport = ttk.Frame(self.window)
        viewport.pack(fill="both", expand=True)
        canvas = tk.Canvas(viewport, background=BACKGROUND, highlightthickness=0,
                           width=720, height=440, takefocus=True)
        canvas.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(viewport, orient="vertical", command=canvas.yview)
        auto_scrollbar(canvas, scroll)
        body = ttk.Frame(canvas, padding=(SPACE_4, SPACE_2))
        item = canvas.create_window(0, 0, window=body, anchor="nw", width=720)
        body.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(item, width=event.width))

        def scroll_body(event):
            if event.widget is canvas or str(event.widget).startswith(str(body) + "."):
                canvas.yview_scroll(-int(event.delta / 120), "units")
                return "break"
        self.window.bind("<MouseWheel>", scroll_body, add="+")
        canvas.bind("<Prior>", lambda event: canvas.yview_scroll(-1, "pages"))
        canvas.bind("<Next>", lambda event: canvas.yview_scroll(1, "pages"))
        self.environment = self.section(body, "Environment")
        self.storage = self.section(body, "Data storage", action=("Configure storage", self.configure_storage))
        server_action = "Start server" if self.desktop is not None else "Choose project and start server"
        self.server = self.section(body, "Local server", action=(server_action, self.start_server))
        self.chrome = self.section(body, "Chrome integration", action=("Configure Chrome", self.configure_chrome))
        chrome_tools = ttk.Frame(self.chrome[0].master)
        chrome_tools.pack(fill="x", pady=(SPACE_2, 0))
        from ..infrastructure.eidos_runtime import STANDALONE
        self.extension_folder = self.root / "eidos-chrome"
        if STANDALONE and (self.root / "install-manifest.txt").is_file() and (self.extension_folder / "manifest.json").is_file():
            ttk.Button(chrome_tools, text=tr("Open extension folder"), command=self.open_extension_folder).pack(side="left", padx=(0, SPACE_2))
        self.chrome_page_button = ttk.Button(chrome_tools, text=tr("Copy Chrome extensions address"), command=self.copy_chrome_extensions_address)
        self.chrome_page_button.pack(side="left", padx=(0, SPACE_2))
        self.notice = ttk.Label(body, text=tr("Registration does not verify a live browser connection. Open EIDOS in Chrome after starting the server."),
                                style="Muted.TLabel", wraplength=670)
        self.notice.pack(fill="x", pady=(SPACE_2, 0))
        fit_label_width(self.notice)
        self.refresh()
        self.window.update_idletasks()
        # Fit the natural content when possible; use the viewport on short displays.
        width = min(self.window.winfo_screenwidth() - 24, max(760, self.window.winfo_reqwidth()))
        limit = self.window.winfo_screenheight() - 90
        height = min(limit, max(625, header.winfo_reqheight() + footer.winfo_reqheight()
                                + body.winfo_reqheight() + 8))
        self.window.minsize(min(720, width), min(480, height))
        self.window.geometry(f"{width}x{height}")
        place_owned_window(self.window, parent, width, height)
        self.window.deiconify()
        self.window.wait_visibility()
        self.window.grab_set()
        self.window.wait_window()

    def section(self, parent, title, action=None):
        frame = ttk.Frame(parent, padding=SPACE_2)
        frame.pack(fill="x", pady=(0, SPACE_2))
        top = ttk.Frame(frame)
        top.pack(fill="x")
        ttk.Label(top, text=tr(title), style="Section.TLabel").pack(side="left")
        button = None
        if action:
            button = ttk.Button(top, text=tr(action[0]), command=action[1])
            button.pack(side="right")
        status = ttk.Label(frame, text="", wraplength=655, justify="left")
        status.pack(fill="x", anchor="w", pady=(4, 0))
        fit_label_width(status)
        ttk.Separator(parent).pack(fill="x", pady=(0, SPACE_2))
        return status, button

    def refresh(self):
        python_ok, python_version, git = setup.environment()
        self.environment[0].configure(text=tr("Python {version} · {state}\n{git}",
            version=python_version, state=tr("Ready" if python_ok else "Unsupported"),
            git=git or tr("Git not found. Install Git and restart EIDOS.")))
        state, detail = setup.storage_status()
        self.storage_state = state
        self.storage[0].configure(text=tr({"ready": "Independent storage: {path}",
            "legacy": "Legacy storage: {path}\nConfigure independent storage before continuing.",
            "blocked": "Storage needs attention: {path}"}[state], path=detail))
        self.storage[1].configure(state="normal" if state == "legacy" else "disabled")
        running = bool(self.desktop and self.desktop.server.running())
        port = setup.port_status(PORT, running_here=running)
        self.port_state = port
        self.ready = bool(python_ok and git and state == "ready")
        self.server[0].configure(text=tr({"here": "Server running in this window.",
            "free": ("Port 8765 is available. Start the server." if self.desktop is not None
                     else "Port 8765 is available. Choose a project before starting the server."),
            "occupied": "Port 8765 is occupied. Close the other EIDOS instance or check the process using the port.",
            "unavailable": "Port 8765 cannot be reserved. Check Windows permissions or another service."}[port]))
        self.server[1].configure(state="normal" if self.ready and port == "free" else "disabled")
        self.registered = None
        self.chrome_state = "unknown"
        self.identities = []
        self.managed_extension = None
        try:
            self.registered = host.registered_value()
            self.chrome_state, identity = setup.registration_status(host.manifest_path(self.root), self.registered)
            installed = setup.installed_extensions()
            self.identities = sorted(set(installed) | setup.configured_extensions() | ({identity} if identity else set()))
            self.preferred_identity = identity
            self.managed_extension = setup.managed_extension(self.root)
            chrome = setup.chrome_executable()
            detail = {"registered": "Native host registered for this installation.",
                "missing": "Native host is not registered.", "damaged": "Registration exists but its EIDOS manifest needs repair.",
                "other_eidos": "Another EIDOS installation is registered. Explicit switch is available.",
                "unknown": "An unrecognized registration exists. It will not be overwritten."}[self.chrome_state]
            versions = sorted({version for values in installed.values() for version in values})
            version_note = tr("Packaged extension versions found: {versions}.", versions=", ".join(versions)) if versions else ""
            report = (self.desktop.server.reported_chrome_version(identity)
                      if running and self.chrome_state == "registered" and identity else None)
            observed = tr("Running Chrome extension version not verified.")
            if report:
                observed = tr("Last Chrome report: {version} ({seconds} s ago).", version=report[0], seconds=report[1])
                if self.managed_extension and identity == self.managed_extension[0]:
                    observed += " " + tr("Versions match." if report[0] == self.managed_extension[1]
                                          else "Versions differ. Finish active tasks, then reload Chrome extension.")
            version_note = (version_note + "\n" if version_note else "") + observed
            if self.managed_extension:
                managed_id, version = self.managed_extension
                version_note = tr("Managed folder version: {version}. Expected ID: {identity}.", version=version, identity=managed_id) + "\n" + version_note
                if identity and identity != managed_id:
                    version_note += "\n" + tr("Registration uses a different extension ID.")
            self.chrome[0].configure(text=tr(detail) + "\n" + tr("{count} recognized extension ID(s).", count=len(self.identities))
                                     + " · " + tr("Chrome detected" if chrome else "Chrome executable not detected")
                                     + "\n" + version_note)
            self.chrome[1].configure(state="disabled" if self.chrome_state == "unknown" else "normal")
        except (OSError, ValueError) as error:
            self.chrome[0].configure(text=tr("Chrome diagnostic failed: {error}", error=error))
            self.chrome[1].configure(state="disabled")
        self.finish_button.configure(state="normal" if self.ready else "disabled")

    def configure_storage(self):
        if self.desktop is not None:
            messagebox.showinfo(tr("Data storage"), tr("Close EIDOS completely and run it with --wizard before opening a project."), parent=self.window)
            return
        try:
            source, target, files = setup.storage_plan()
            text = tr("Copy {count} files ({size} bytes) to {target}?\nOriginal files remain untouched. Close every other EIDOS window and CLI operation first.",
                      count=len(files), size=sum(size for size, _ in files.values()), target=target)
            if messagebox.askyesno(tr("Configure storage"), text, parent=self.window):
                storage_migration.migrate(source, target, files)
        except (OSError, ValueError, sqlite3.Error) as error:
            messagebox.showerror(tr("Data storage"), str(error), parent=self.window)
        self.refresh()

    def start_server(self):
        self.refresh()
        if not self.ready or self.port_state != "free":
            return
        if self.desktop is None:
            # One-shot request. The project chooser is still authoritative;
            # cancelling the chooser never starts a workspace-less server.
            self.finish(start_after_selection=True)
        elif not self.desktop.server.running():
            self.desktop.toggle_server()
            self.refresh()

    def copy_chrome_extensions_address(self):
        # Chrome may discard internal URLs supplied by external processes.
        address = "chrome://extensions/"
        try:
            self.window.clipboard_clear()
            self.window.clipboard_append(address)
            self.window.update_idletasks()
        except tk.TclError:
            messagebox.showinfo(tr("Configure Chrome"),
                tr("Could not copy the address. Enter chrome://extensions/ in the Chrome address bar."), parent=self.window)
            return
        messagebox.showinfo(tr("Configure Chrome"),
            tr("Address copied: chrome://extensions/. Switch to Chrome, press Ctrl+L, Ctrl+V, then Enter."), parent=self.window)

    def open_extension_folder(self):
        try:
            subprocess.Popen(["explorer.exe", str(self.extension_folder)])
        except OSError as error:
            messagebox.showerror(tr("Configure Chrome"), str(error), parent=self.window)

    def configure_chrome(self):
        # Refresh immediately before offering a repair. An unknown registration stays protected.
        self.refresh()
        if self.chrome_state == "unknown":
            return
        if self.chrome_state == "other_eidos" and self.port_state not in ("free", "here"):
            messagebox.showinfo(tr("Configure Chrome"), tr("Close the other local server before switching registration."), parent=self.window)
            return
        if self.managed_extension:
            identity, version = self.managed_extension
            prompt = tr("Use the managed EIDOS extension (version {version}) from {path}? Confirm it is loaded in Chrome, or choose Load unpacked first. Expected ID: {identity}. Existing browser data is not changed.", version=version, path=self.extension_folder, identity=identity)
            if not messagebox.askyesno(tr("Configure Chrome"), prompt, parent=self.window, default="no"):
                return
        elif self.preferred_identity:
            identity = self.preferred_identity
        elif len(self.identities) == 1:
            identity = self.identities[0]
        else:
            # Chrome's internal page must be opened from its address bar.
            if messagebox.askyesno(tr("Configure Chrome"),
                    tr("Copy the Chrome extensions address to find the EIDOS ID?"), parent=self.window):
                self.copy_chrome_extensions_address()
            if (self.extension_folder / "manifest.json").is_file():
                messagebox.showinfo(tr("Configure Chrome"),
                    tr("For a new extension, choose Load unpacked in chrome://extensions and select this folder: {path}. Keep your existing extension if already installed.", path=self.extension_folder), parent=self.window)
            identity = simpledialog.askstring(tr("Configure Chrome"),
                tr("Enter the EIDOS extension ID from chrome://extensions. Detected IDs: {ids}",
                   ids=", ".join(self.identities) or tr("none")), parent=self.window)
            if identity is None:
                return
            identity = identity.strip()
        switching = self.chrome_state == "other_eidos"
        prompt = tr("Switch Chrome from the other EIDOS installation to this one? The old files will remain.") if switching else tr("Register or repair the EIDOS native host for Chrome?")
        if not messagebox.askyesno(tr("Configure Chrome"), prompt, parent=self.window, default="no"):
            return
        try:
            host.register(self.root, identity, replace_registration=self.registered if switching else None)
        except (OSError, ValueError) as error:
            messagebox.showerror(tr("Configure Chrome"), str(error), parent=self.window)
        self.refresh()

    def make_shortcut(self):
        from .eidos_desktop import create_shortcut
        if not messagebox.askyesno(tr("Create shortcut"), tr("Create or repair the EIDOS desktop shortcut?"), parent=self.window):
            return
        try:
            create_shortcut(self.root)
        except (OSError, RuntimeError, subprocess.SubprocessError) as error:
            messagebox.showerror(tr("Create shortcut"), str(error), parent=self.window)
        else:
            messagebox.showinfo(tr("Create shortcut"), tr("Desktop shortcut is ready."), parent=self.window)

    def finish(self, *, start_after_selection=False):
        try:
            setup.record_review(self.root, auto_start=self.auto_start.get())
        except (OSError, ValueError) as error:
            messagebox.showerror(tr("EIDOS Setup"), str(error), parent=self.window)
            return
        self.start_after_selection = start_after_selection
        self.window.destroy()
