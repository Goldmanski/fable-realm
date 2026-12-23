"""Local Windows views of the EIDOS analytics, packages and update journal."""

from concurrent.futures import Future
from contextlib import redirect_stdout
from io import StringIO

from tools.eidos import portable
from tools.eidos.builder import decode_document
from tools.eidos.package import read_package_bytes
from datetime import date, timedelta
from threading import Thread
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from ..infrastructure import eidos_analytics_reader as analytics
from ..infrastructure import eidos_history_dashboard as historical
from ..infrastructure import eidos_model_advice as models
from ..infrastructure import eidos_reader as engine
from . import eidos_chrome_host as chrome_host
from .eidos_desktop_server import DesktopServer, PORT
from .eidos_workspace_context import WorkspaceContext
from .eidos_report_panels import ReportPanels
from .eidos_classic_theme import (
    BACKGROUND, PANEL, TEXT, MUTED, SIGNAL, HIGHLIGHT, EDGE, configure_classic,
    apply_window_icon, brand_heading, review_actions,
    SPACE_1, SPACE_2, SPACE_3, SPACE_4, SPACE_6, WIDE_BUTTON_MIN,
)


PERIODS = {"Today": 1, "3 days": 3, "7 days": 7, "30 days": 30, "Custom": None}



def date_range(period, start, end, today):
    days = PERIODS[period]
    if days is not None:
        return today - timedelta(days=days - 1), today
    first = date.fromisoformat(start)
    last = date.fromisoformat(end)
    if first > last or last == date.max:
        raise ValueError("Choose a valid date range.")
    return first, last


def number(value):
    return "N/A" if value is None else f"{value:,}"


def format_analytics(snapshot, *, include_codex=True):
    records = sum(row[1] for row in snapshot.records)
    selected = sum(row[2] for row in snapshot.records)
    samples = sum(row[1] for row in snapshot.tokens)
    measured = sum(row[2] for row in snapshot.tokens)
    coverage = [
        f"{records:,} workspace rows across all dates   |   {selected:,} in this period",
    ]
    if include_codex:
        coverage.append(f"Codex totals recorded for {measured:,} of {samples:,} samples.")
        coverage.append("Legacy Codex imports are matched by the native project name.")
    if snapshot.deliveries is not None:
        paired = sum(row[2] for row in snapshot.estimates or ())
        delivered = sum(row[2] for row in snapshot.deliveries)
        coverage.append(f"Token estimates available for {paired:,} of {delivered:,} deliveries.")
    coverage.extend(f"{label}  ·  {chosen:,} in period / {total:,} in workspace"
                    for label, total, chosen in snapshot.records)

    estimates = []
    for method, tokenizer, count, baseline, package in snapshot.estimates or ():
        saved = baseline - package
        reduction = f"{saved / baseline:.2%}" if baseline else "N/A"
        estimates.extend([
            f"{saved:,} estimated tokens saved ({reduction}) over {count:,} comparable deliveries.",
            f"{baseline:,} script tokens → {package:,} package tokens  ·  {method}  ·  {tokenizer}",
        ])

    codex = []
    for model, count, totals, tokens_in, cached, tokens_out, reasoning, total, gaps, resets, _ in snapshot.tokens:
        codex.append(
            f"{model or 'Unknown model'}  ·  Total {number(total)}  ·  Input {number(tokens_in)}  ·  Output {number(tokens_out)}"
            f"\n    Cached {number(cached)}  ·  Reasoning {number(reasoning)}  ·  "
            f"{totals:,}/{count:,} samples with total  ·  {gaps:,} gaps  ·  {resets:,} resets"
        )

    reported = ["Unavailable in this database schema."]
    if snapshot.reported is not None:
        count, totals, tokens_in, tokens_out, total = snapshot.reported
        reported = [
            f"{totals:,} of {count:,} invocations have a reported total.",
            f"Total {number(total)}  ·  Input {number(tokens_in)}  ·  Output {number(tokens_out)}",
        ]
    sections = [("Records and coverage", coverage)]
    if snapshot.providers is None:
        sections.append(("Browser activity", ["Unavailable in this database schema."]))
    else:
        for provider, data in snapshot.providers.items():
            events = data["events"]
            count, totals, tokens_in, tokens_out, total = data["reported"]
            lines = [
                f'{data["tasks"]:,} tasks with recorded events · {count:,} observed replies',
                "Models: " + (" · ".join(f"{model or 'Unknown'}: {amount:,}"
                                        for model, amount in data["models"]) or "No observed replies"),
                f'Additional contexts prepared: {events.get("supplement_prepared", 0):,}'
                f' · attached: {events.get("supplement_attached", 0):,}',
            ]
            for name in ("preview", "build"):
                lines.append(f'{name.title()}: {events.get(name + "_passed", 0):,} passed'
                             f' · {events.get(name + "_rejected", 0):,} rejected'
                             f' · {events.get(name + "_unavailable", 0):,} unavailable')
            lines.extend([
                f"Reported token totals: {totals:,}/{count:,} replies",
                f"Total {number(total)} · Input {number(tokens_in)} · Output {number(tokens_out)}",
            ])
            sections.append((provider, lines))
    sections.append(("Estimated delivery savings", estimates or ["No comparable token estimates for this period."]))
    if include_codex:
        sections.append(("Reported Codex usage by model", codex or ["No imported token samples for this period."]))
    else:
        sections.append(("Codex", ["Legacy Codex imports are not attributed to external workspaces."]))
    sections.append(("Reported EIDOS task usage", reported))
    return sections


def write_report(view, sections):
    view.configure(state="normal")
    view.delete("1.0", "end")
    for title, lines in sections:
        if title:
            view.insert("end", title + "\n", "heading")
        for line in lines:
            view.insert("end", line + "\n")
        view.insert("end", "\n")
    view.configure(state="disabled")
    view.yview_moveto(0)


def run_change(root, action, target, signature, result):
    command = [sys.executable, "-B", "-X", "utf8", "-m",
               "src.fable_realm.infrastructure.eidos_desktop_actions", action, target, signature]
    try:
        job = subprocess.run(command, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
                             creationflags=subprocess.CREATE_NO_WINDOW)
        result.set_result((job.returncode, job.stdout))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        result.set_result((1, str(error)))


def run_portable_change(root, kind, target, signature, raw, result):
    output = StringIO()
    try:
        with redirect_stdout(output):
            if kind == "portable_apply":
                code = portable.install(root, raw)
            else:
                code = portable.rollback(root, target, signature)
        result.set_result((code, output.getvalue()))
    except (ValueError, OSError, RuntimeError) as error:
        result.set_result((1, str(error)))


class DesktopWindow:
    def __init__(self, window, root, *, host_root=None):
        self.window = window
        self.root = root
        self.host_root = root if host_root is None else host_root
        self.native_workspace = self.root == self.host_root
        self.next_project = None
        self.portable_raw = None
        self.catalog = {}
        self.runs = {}
        self.storage = None
        self.server = DesktopServer(self.root, host_root=self.host_root)
        self.busy = False
        self.reviewed = None
        self.tray = None
        self.closing = False
        window.protocol('WM_DELETE_WINDOW', self.close)
        window.title("EIDOS ENGINE")
        window.geometry("1100x740")
        window.minsize(910, 560)
        window.configure(background=BACKGROUND)
        configure_classic(window)
        apply_window_icon(window)

        heading = ttk.Frame(window, padding=(SPACE_6, SPACE_3))
        heading.pack(fill="x")
        brand_heading(heading, "EIDOS ENGINE").pack(side="left")
        ttk.Button(heading, text="Hide to tray", command=self.hide_to_tray).pack(side="right")
        server_text = "Server stopped"
        self.server_status = ttk.Label(heading, text=server_text, style="Muted.TLabel")
        self.server_status.pack(side="right", padx=(0, SPACE_3))
        slogan = ttk.Label(
            heading, text="Reduce consumption. Control changes. Understand your code.",
            style="Muted.TLabel", anchor="w", justify="left",
        )
        slogan.pack(side="left", fill="x", expand=True, padx=SPACE_4)
        # Only reflow the text when its available width changes.
        def fit_slogan(event):
            width = max(1, event.width - 4)
            if slogan.cget("wraplength") != width:
                slogan.configure(wraplength=width)

        slogan.bind("<Configure>", fit_slogan)
        ttk.Separator(window).pack(fill="x")

        footer = ttk.Frame(window, padding=(SPACE_6, SPACE_1))
        footer.pack(side="bottom", fill="x")
        ttk.Label(footer, text="Local workspace  ·  Confirm before writing",
                  style="Muted.TLabel").pack(side="left")
        ttk.Label(footer, text=f"Engine {engine.ENGINE_VERSION}",
                  style="Muted.TLabel").pack(side="right")
        ttk.Separator(window).pack(side="bottom", fill="x")

        shell = ttk.Frame(window)
        shell.pack(expand=True, fill="both")
        sidebar = ttk.Frame(shell, style="Side.TFrame", padding=(SPACE_3, SPACE_3))
        sidebar.pack(side="left", fill="y")
        workspace = ttk.Frame(sidebar, style="Side.TFrame", padding=(8, 8), relief="sunken")
        workspace.pack(fill="x", pady=(0, 16))
        ttk.Label(workspace, text="WORKSPACE", style="SideMuted.TLabel").pack(anchor="w")
        ttk.Label(workspace, text=root.name, style="Side.TLabel").pack(anchor="w")
        ttk.Label(workspace, text="Local repository", style="SideMuted.TLabel").pack(anchor="w")
        ttk.Button(workspace, text="Switch project", command=self.switch_project).pack(fill="x", pady=(8, 0))
        ttk.Separator(shell, orient="vertical").pack(side="left", fill="y")

        main = ttk.Frame(shell, padding=SPACE_3)
        main.pack(side="left", expand=True, fill="both")
        self.page_title = ttk.Label(main, text="Analytics", style="Page.TLabel")
        self.page_title.pack(anchor="w", padx=SPACE_1, pady=(0, SPACE_1))
        self.tabs = ttk.Notebook(main, style="Classic.TNotebook")
        self.tabs.pack(expand=True, fill="both")
        self.analytics_tab, filters, self.analytics_view = self.add_tab("Analytics", panels=True)
        self.context_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.context_tab, text="Context")
        self.context = WorkspaceContext(window, self.context_tab, self.root, self.clear_review)
        self.package_tab, packages, self.package_view = self.add_tab("Packages")
        self.history_tab, history, self.history_view = self.add_tab("Update history")
        self.model_tab, model_controls, self.model_view = self.add_tab("Model advice", panels=True)
        self.settings_tab = ttk.Frame(self.tabs, padding=SPACE_3)
        self.tabs.add(self.settings_tab, text="Settings")
        self.nav_buttons = {}
        for label, tab in (("Analytics", self.analytics_tab), ("Context", self.context_tab),
                           ("Packages", self.package_tab),
                           ("Update history", self.history_tab), ("Model advice", self.model_tab)):
            self.add_navigation(sidebar, label, tab)
        ttk.Separator(sidebar).pack(fill="x", pady=12)
        self.add_navigation(sidebar, "Settings", self.settings_tab)

        service = ttk.Frame(self.settings_tab, padding=12, relief="sunken")
        service.pack(fill="x")
        ttk.Label(service, text="Local server", style="Section.TLabel").pack(anchor="w")
        ttk.Label(service, text=f"127.0.0.1:{PORT}", style="Muted.TLabel").pack(anchor="w", pady=SPACE_1)
        self.server_button = ttk.Button(service, text="Start server", command=self.toggle_server,
                                        width=-WIDE_BUTTON_MIN)
        self.server_button.pack(anchor="w", pady=4)
        ttk.Separator(service).pack(fill="x", pady=12)
        ttk.Label(service, text="Chrome connection", style="Section.TLabel").pack(anchor="w")
        chrome_state = "normal"
        ttk.Button(service, text="Pair Chrome", command=self.pair_chrome,
                   state=chrome_state, width=-WIDE_BUTTON_MIN).pack(anchor="w", pady=SPACE_2)
        ttk.Button(service, text="Unpair Chrome", command=self.unpair_chrome,
                   state=chrome_state, width=-WIDE_BUTTON_MIN).pack(anchor="w")
        self.model_scope = tk.StringVar(value=models.SCOPES[0])
        scope = ttk.Combobox(model_controls, state="readonly", values=models.SCOPES,
                             textvariable=self.model_scope, width=34)
        scope.pack(side="left", padx=(0, 8))
        scope.bind("<<ComboboxSelected>>", self.refresh_model_advice)
        ttk.Button(model_controls, text="Refresh", command=self.refresh_model_advice).pack(side="right")

        today = date.today()
        self.period = tk.StringVar(value="7 days")
        self.first = tk.StringVar(value=(today - timedelta(days=6)).isoformat())
        self.last = tk.StringVar(value=today.isoformat())
        period = ttk.Combobox(filters, state="readonly", values=tuple(PERIODS), textvariable=self.period, width=11)
        period.pack(side="left")
        period.bind("<<ComboboxSelected>>", self.period_changed)
        ttk.Button(filters, text="Refresh", command=self.refresh_analytics).pack(side="right")
        self.custom = ttk.Frame(self.analytics_tab, padding=(SPACE_3, 0, SPACE_3, SPACE_2))
        for label, value in (("From", self.first), ("Through", self.last)):
            ttk.Label(self.custom, text=label).pack(side="left", padx=(0, 6))
            entry = ttk.Entry(self.custom, textvariable=value, width=12)
            entry.pack(side="left", padx=(0, 10))
            entry.bind("<Return>", self.refresh_analytics)
        ttk.Label(self.custom, text="YYYY-MM-DD", style="Muted.TLabel").pack(side="left")
        self.filters = filters

        ttk.Button(packages, text="Open file…", command=self.open_package).pack(side="left", padx=(0, 8))
        self.package = ttk.Combobox(packages, state="readonly", width=12)
        self.package.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.package.bind("<<ComboboxSelected>>", self.check_package)
        ttk.Button(packages, text="Refresh", command=self.refresh_packages).pack(side="right")

        draft_controls = ttk.Frame(self.package_tab, padding=(SPACE_3, 0, SPACE_3, SPACE_2))
        draft_controls.pack(after=packages, fill="x")
        ttk.Button(draft_controls, text="Paste JSON draft", command=self.paste_draft).pack(side="left")
        ttk.Label(draft_controls, text="Uses the context exported in this workspace.",
                  style="Muted.TLabel").pack(side="left", padx=8)
        for tag, color in (("plus", SIGNAL), ("minus", "#FFA7A7"), ("range", HIGHLIGHT)):
            self.package_view.tag_configure(tag, foreground=color, font=("Consolas", 10))

        self.apply_button = ttk.Button(packages, text="Install", state="disabled",
                                       command=lambda: self.confirm_change("apply"))
        self.apply_button.pack(side="right", padx=(0, SPACE_2))
        self.preview_button = ttk.Button(packages, text="Preview", command=self.preview, state="disabled")
        self.preview_button.pack(side="right", padx=(0, 8))
        ttk.Button(history, text="Refresh", command=self.refresh_history,
                   width=-WIDE_BUTTON_MIN).pack(side="right")
        self.rollback_button = ttk.Button(history, text="Roll back", state="disabled", width=-WIDE_BUTTON_MIN,
                                          command=lambda: self.confirm_change("rollback"))
        self.rollback_button.pack(side="right", padx=(0, SPACE_2))
        self.rollback_preview_button = ttk.Button(
            history, text="Preview rollback", command=lambda: self.preview("rollback"),
            width=-WIDE_BUTTON_MIN, state="disabled")
        self.rollback_preview_button.pack(side="right", padx=(0, SPACE_2))
        self.portable_preview_button = None
        if self.native_workspace:
            self.portable_preview_button = ttk.Button(
                history, text="Preview portable", command=lambda: self.preview("portable_rollback"),
                width=-WIDE_BUTTON_MIN, state="disabled")
            self.portable_preview_button.pack(side="right", padx=(0, SPACE_2))
        for tag, color in (("plus", SIGNAL), ("minus", "#FFA7A7"), ("range", HIGHLIGHT)):
            self.history_view.tag_configure(tag, foreground=color, font=("Consolas", 10))
        self.run = ttk.Combobox(history, state="readonly", width=6)
        self.run.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.run.bind("<<ComboboxSelected>>", self.show_run)
        self.loaders = {
            str(self.analytics_tab): self.refresh_analytics,
            str(self.package_tab): self.refresh_packages,
            str(self.history_tab): self.refresh_history,
            str(self.model_tab): self.refresh_model_advice,
        }
        self.tabs.bind("<<NotebookTabChanged>>", self.tab_changed)
        self.tab_changed(None)

    def add_navigation(self, sidebar, label, tab):
        button = ttk.Button(sidebar, text=label, style="Nav.TButton",
                            command=lambda: self.tabs.select(tab))
        button.pack(fill="x", pady=(0, SPACE_2))
        self.nav_buttons[str(tab)] = (button, label)

    def paste_draft(self):
        if self.busy or self.closing:
            return
        self.clear_review()
        if self.context.snapshot is None:
            write_report(self.package_view, [("Export context first",
                         ["Open Context, choose source files and export the ZIP."])])
            return
        try:
            draft = self.window.clipboard_get().encode("utf-8")
            if draft.startswith(b"```"):
                raise ValueError("Copy the JSON object without code fences.")
            raw = portable.build(self.root, self.context.export_provider, draft, self.context.snapshot)
            status, rows = portable.review(self.root, raw)
            status, lines = engine.preview_lines(status, rows)
        except (ValueError, OSError, RuntimeError, tk.TclError) as error:
            write_report(self.package_view, [("Draft rejected", [str(error)])])
            return
        self.package.set("")
        self.write_preview(self.package_view, f"DRAFT · {status}", str(self.root), lines)
        if status == "READY":
            self.portable_raw = raw
            self.reviewed = ("portable_apply", str(self.root), None, len(rows))
        self.sync_review_actions()

    def write_preview(self, view, title, target, lines):
        write_report(view, [(title, [target])])
        view.configure(state="normal")
        for line in lines:
            tag = {"+": "plus", "-": "minus", "@": "range"}.get(line[:1], "")
            view.insert("end", line + "\n", tag)
        view.configure(state="disabled")
        view.yview_moveto(0)

    def switch_project(self):
        if self.busy or self.closing:
            return
        from .eidos_projects_window import choose_project

        selected = choose_project(self.window)
        if selected is None or selected == self.root:
            return
        self.clear_review()
        self.next_project = selected
        self.window.attributes("-disabled", True)
        self.close()

    def toggle_server(self):
        if self.server is None:
            return
        if self.server.running():
            self.server.stop()
            self.server_button.configure(state="disabled")
            self.server_status.configure(text="Stopping server...")
            return
        try:
            self.server.start()
        except (OSError, ValueError, RuntimeError) as error:
            messagebox.showerror("EIDOS server", str(error), parent=self.window)
            return
        self.server_status.configure(text=f"Server ready · 127.0.0.1:{PORT}")
        self.server_button.configure(text="Stop server")
        self.window.after(200, self.check_server)

    def check_server(self):
        if self.server is None:
            return
        if self.server.running():
            self.window.after(200, self.check_server)
        elif self.closing:
            self.window.destroy()
        else:
            self.server_button.configure(text="Start server", state="normal")
            self.server_status.configure(text="Server stopped")

    def hide_to_tray(self):
        if self.closing:
            return
        try:
            from .eidos_tray import TrayIcon
            if self.tray is None:
                self.tray = TrayIcon(self.window, self.restore_window)
            if self.tray.show():
                self.window.withdraw()
                return
        except (ImportError, OSError, AttributeError, tk.TclError):
            pass
        messagebox.showerror("EIDOS ENGINE", "Windows notification area unavailable.", parent=self.window)

    def restore_window(self):
        if self.tray:
            self.tray.remove()
        if not self.closing:
            self.window.deiconify()
            self.window.lift()
            self.window.focus_set()

    def close(self):
        if self.busy:
            return
        if self.tray:
            self.tray.remove()
        if self.server is not None and self.server.running():
            self.closing = True
            self.server.stop()
            self.server_button.configure(state="disabled")
            self.server_status.configure(text="Stopping server...")
        else:
            self.window.destroy()

    def pair_chrome(self):
        identity = simpledialog.askstring("Pair Chrome", "EIDOS extension ID from chrome://extensions",
                                          parent=self.window)
        if identity is None:
            return
        try:
            chrome_host.register(self.host_root, identity.strip())
        except (OSError, ValueError) as error:
            messagebox.showerror("Pair Chrome", str(error), parent=self.window)
            return
        messagebox.showinfo("Pair Chrome", "Open EIDOS in Chrome while the server is running.", parent=self.window)

    def unpair_chrome(self):
        try:
            chrome_host.unregister(self.host_root)
        except (OSError, ValueError) as error:
            messagebox.showerror("Unpair Chrome", str(error), parent=self.window)
            return
        messagebox.showinfo("Unpair Chrome", "The local Chrome registration was removed.", parent=self.window)

    def add_tab(self, label, *, panels=False):
        tab = ttk.Frame(self.tabs)
        self.tabs.add(tab, text=label)
        controls = ttk.Frame(tab, padding=(SPACE_3, SPACE_3))
        controls.pack(fill="x")
        body = ttk.Frame(tab, padding=(SPACE_3, 0, SPACE_3, SPACE_3))
        body.pack(expand=True, fill="both")
        if panels:
            view = ReportPanels(body)
            view.pack(expand=True, fill="both")
            return tab, controls, view
        view = tk.Text(body, wrap="word", state="disabled", width=50, height=14,
                       padx=16, pady=14, font=("Segoe UI", 11),
                       background=PANEL, foreground=TEXT, spacing3=4, relief="sunken", borderwidth=2,
                       highlightthickness=1, highlightbackground=EDGE, highlightcolor=SIGNAL,
                       selectbackground="#305465", selectforeground=TEXT)
        view.tag_configure("heading", foreground=HIGHLIGHT, font=("Segoe UI", 13, "bold"))
        scroll = ttk.Scrollbar(body, orient="vertical", command=view.yview)
        scroll.pack(side="right", fill="y")
        view.configure(yscrollcommand=scroll.set)
        view.pack(side="left", expand=True, fill="both")
        return tab, controls, view

    def tab_changed(self, _event):
        self.clear_review()
        selected = self.tabs.select()
        for key, (button, label) in self.nav_buttons.items():
            button.configure(style="NavSelected.TButton" if key == selected else "Nav.TButton")
            if key == selected:
                self.page_title.configure(text=label)
        loader = self.loaders.get(selected)
        if loader is not None:
            loader()

    def period_changed(self, _event):
        if self.period.get() == "Custom":
            self.custom.pack(after=self.filters, fill="x")
        else:
            self.custom.pack_forget()
        self.refresh_analytics()

    def refresh_analytics(self, _event=None):
        try:
            first, last = date_range(self.period.get(), self.first.get(), self.last.get(), date.today())
        except ValueError:
            self.analytics_view.message("Choose a valid date range", ["Use YYYY-MM-DD. Both dates are included."])
            return
        try:
            snapshot = historical.read_dashboard(self.root, first, last, include_codex=self.native_workspace)
        except analytics.READ_ERRORS:
            self.analytics_view.message("Analytics unavailable", ["Check the local SQLite database."])
            return
        self.analytics_view.analytics(snapshot, self.root.name, first, last,
                                      include_codex=self.native_workspace)

    def refresh_model_advice(self, _event=None):
        try:
            results, excluded, available = models.read_history(self.root)
        except analytics.READ_ERRORS:
            results, excluded, available = {}, 0, False
        scope = self.model_scope.get()
        self.model_view.model_advice(self.root.name, models.recommend(scope, results),
                                     models.report(scope, results, excluded, available),
                                     results, excluded, available)

    def open_package(self):
        from pathlib import Path

        filename = filedialog.askopenfilename(parent=self.window, title="Open EIDOS package",
                                               filetypes=[("EIDOS", "*.eidos.json")])
        if filename:
            self.catalog[filename] = Path(filename)
            self.package.configure(values=tuple(self.catalog))
            self.package.set(filename)
            self.check_package()

    def preview(self, action="apply"):
        if self.busy or self.closing:
            return
        self.clear_review()
        if action == "apply":
            target = self.catalog.get(self.package.get())
            view = self.package_view
        else:
            target = self.runs.get(self.run.get(), {}).get("Run ID")
            view = self.history_view
        if not target:
            write_report(view, [("Choose an item first", [])])
            return
        if action == "apply":
            try:
                raw, _ = read_package_bytes(target)
                doc = decode_document(raw)
                if isinstance(doc, dict) and doc.get("kind") == portable.ENVELOPE:
                    status, rows = portable.review(self.root, raw)
                    status, lines = engine.preview_lines(status, rows)
                    self.write_preview(view, f"APPLY · {status}", str(target), lines)
                    if status == "READY":
                        self.portable_raw = raw
                        self.reviewed = ("portable_apply", str(target), None, len(rows))
                        self.sync_review_actions()
                    return
                if not self.native_workspace:
                    raise ValueError("This project requires a workspace-bound package.")
            except (ValueError, OSError, RuntimeError) as error:
                write_report(view, [("Preview blocked", [str(error)])])
                return
        if action == "portable_rollback" or (action == "rollback" and not self.native_workspace):
            try:
                rows, _, signature = portable.rollback_preview(self.root, target)
                status, lines = engine.preview_lines("READY", rows)
            except (ValueError, OSError, RuntimeError) as error:
                write_report(view, [("Portable rollback blocked", [str(error)])])
                return
            else:
                self.write_preview(view, f"ROLLBACK · {status}", str(target), lines)
                if status == "READY" and not self.busy:
                    self.reviewed = ("portable_rollback", str(target), signature, len(rows))
                    self.sync_review_actions()
                return

        from ..infrastructure.eidos_desktop_actions import review
        from ..infrastructure.eidos_quality import quality_report
        try:
            status, rows, signature, _ = review(self.root, action, str(target))
            status, lines = engine.preview_lines(status, rows)
            if action == "apply" and status == "READY":
                errors, quality = quality_report(self.root, rows)
                lines = quality + ["", "Changes:"] + list(lines)
                if errors:
                    status = "QUALITY FAIL"
        except engine.READ_ERRORS as error:
            write_report(view, [("Preview blocked", [str(error)])])
            return
        self.write_preview(view, f"{action.upper()} · {status}", str(target), lines)
        if status == "READY" and not self.busy:
            self.reviewed = (action, str(target), signature, len(rows))
            self.sync_review_actions()

    def sync_review_actions(self):
        kind = self.reviewed[0] if self.reviewed else None
        package_selected = self.package.get() in self.catalog
        run_selected = self.run.get() in self.runs
        review_actions(self.preview_button, self.apply_button,
                       selected=package_selected, reviewed=kind in ("apply", "portable_apply"))
        review_actions(self.rollback_preview_button, self.rollback_button,
                       selected=run_selected, reviewed=kind in ("rollback", "portable_rollback"))
        if self.portable_preview_button is not None:
            self.portable_preview_button.configure(state="normal" if run_selected else "disabled")

    def clear_review(self):
        self.reviewed = None
        self.portable_raw = None
        self.sync_review_actions()

    def confirm_change(self, action):
        if self.busy or self.closing or not self.reviewed:
            return
        kind, target, signature, count = self.reviewed
        if kind not in (action, "portable_" + action):
            return
        if not self.native_workspace and not kind.startswith("portable_"):
            return
        raw = self.portable_raw
        if kind == "portable_apply" and raw is None:
            self.clear_review()
            return
        self.clear_review()
        label = "Install update" if action == "apply" else "Roll back update"
        detail = ("EIDOS will back up files and archive the package." if action == "apply"
                  else "This restores previous versions and removes files created by the update.")
        if not messagebox.askyesno(label, f"{label} in {self.root}?\n\n{target}\nFiles: {count}\n\n{detail}",
                                   parent=self.window, default="no", icon="warning"):
            return
        self.busy = True
        self.window.configure(cursor="watch")
        self.window.attributes("-disabled", True)
        result = Future()
        if kind.startswith("portable_"):
            Thread(target=run_portable_change,
                   args=(self.root, kind, target, signature, raw, result)).start()
        else:
            Thread(target=run_change, args=(self.root, action, target, signature, result)).start()
        self.window.after(100, self.finish_change, result, action)

    def finish_change(self, result, action):
        if not result.done():
            self.window.after(100, self.finish_change, result, action)
            return
        self.busy = False
        self.window.attributes("-disabled", False)
        self.window.configure(cursor="")
        code, output = result.result()
        self.refresh_packages()
        self.refresh_history()
        view = self.package_view if action == "apply" else self.history_view
        title = "Operation complete" if code == 0 else "Check the result in Update history"
        if code == 5:
            title = "Files applied · Check package archive"
        write_report(view, [(title, output.splitlines() or ["No report. Check Update history."])])

    def refresh_packages(self):
        self.clear_review()
        if not self.native_workspace:
            self.package.configure(values=tuple(self.catalog))
            if self.package.get() in self.catalog:
                self.check_package()
            else:
                write_report(self.package_view, [("Workspace-bound packages",
                             ["Open a downloaded browser package or paste a draft from Context.",
                              str(self.root)])])
            return
        selected = self.package.get()
        external = self.catalog.get(selected)
        self.catalog, unavailable, total = engine.package_catalog(self.root)
        if selected and selected not in self.catalog and external is not None and external.is_absolute() and selected == str(external):
            self.catalog[selected] = external
        self.package.configure(values=tuple(self.catalog))
        if selected in self.catalog:
            self.check_package()
            return
        self.package.set("")
        self.sync_review_actions()
        notes = [f"{len(self.catalog):,} of {total:,} packages available to check."]
        if unavailable:
            notes.append(f"{unavailable} package folders could not be read.")
        write_report(self.package_view, [("Select a package", notes)])

    def check_package(self, _event=None):
        self.clear_review()
        path = self.catalog.get(self.package.get())
        if path is None:
            return
        try:
            raw, _ = read_package_bytes(path)
            doc = decode_document(raw)
            if isinstance(doc, dict) and doc.get("kind") == portable.ENVELOPE:
                status, rows = portable.review(self.root, raw)
                write_report(self.package_view, [(f"Workspace package · {status}",
                             [f"Provider: {doc['provider']}", "Preview before installing."])]
                             + [(row.path, [row.details]) for row in rows])
                return
            if not self.native_workspace:
                raise ValueError("This project requires a workspace-bound package.")
            summary, rows = engine.package_check(self.root, path)
        except engine.READ_ERRORS as error:
            write_report(self.package_view, [("Package unavailable", [str(error)])])
            return
        header = f"{summary['Update']}  ·  {summary['Status']}"
        sections = [(header, ["Preview changes before installing.", f"Format {summary['Format']}  ·  Minimum engine {summary['Minimum engine']}"])]
        for row in rows:
            sections.append((row["File"], [f"{row['Status']}  ·  {row['Validation']}"]))
        write_report(self.package_view, sections)

    def refresh_history(self):
        self.clear_review()
        selected = self.run.get()
        try:
            self.storage = engine.local_storage(self.root)
            records, skipped = engine.execution_history(self.root, self.storage)
        except engine.READ_ERRORS:
            self.runs.clear()
            self.run.configure(values=())
            self.run.set("")
            self.sync_review_actions()
            write_report(self.history_view, [("Update history unavailable", ["Check the local EIDOS journal."])])
            return
        self.runs = {
            f"{row['Started UTC']}  ·  {row['State']}  ·  {row['Update']}  ·  {row['Run ID']}": row
            for row in records[:engine.HISTORY_LIMIT]
        }
        self.run.configure(values=tuple(self.runs))
        if selected in self.runs:
            self.show_run()
            return
        self.run.set("")
        self.sync_review_actions()
        notes = [f"{len(self.runs):,} of {len(records):,} runs available."]
        if skipped:
            notes.append(f"{skipped} journals were unreadable or invalid.")
        write_report(self.history_view, [("Select an update run", notes)])

    def show_run(self, _event=None):
        self.clear_review()
        run = self.runs.get(self.run.get())
        if run is None:
            return
        if not self.native_workspace:
            write_report(self.history_view, [(run["Update"], [run["State"], run["Run ID"],
                         "Select Preview rollback to inspect the proposed restoration."])])
            return
        try:
            rows, archive = engine.execution_details(self.root, self.storage, run["Run ID"])
        except engine.READ_ERRORS:
            write_report(self.history_view, [(run["Update"], [run["State"], run["Run ID"],
                         "Details unavailable. Preview rollback to inspect eligible changes."])])
            return
        sections = [(run["Update"], ["Preview rollback before restoring files.", f"{run['State']}  ·  {run['Kind']}  ·  Archive {archive}", run["Run ID"]])]
        for row in rows:
            sections.append((row["File"], [f"{row['Operation']}  ·  {row['Publication']}  ·  "
                                           f"Current {row['Current']}  ·  Backup {row['Backup']}"]))
        write_report(self.history_view, sections)


def show_window(root):
    from .eidos_projects_window import choose_project

    host_root = root.resolve()
    selected = None
    while True:
        window = tk.Tk()
        window.withdraw()
        try:
            if selected is None:
                selected = choose_project(window, initial_project=host_root)
            if selected is None:
                return
            desktop = DesktopWindow(window, selected, host_root=host_root)
            window.deiconify()
            window.mainloop()
            selected = desktop.next_project
            if selected is None:
                return
        finally:
            try:
                window.destroy()
            except tk.TclError:
                pass
