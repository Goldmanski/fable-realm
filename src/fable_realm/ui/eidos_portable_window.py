"""Manual project workbench using trusted EIDOS code, not target project code."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from tools.eidos import portable
from ..infrastructure import eidos_reader as reader
from .eidos_classic_theme import auto_scrollbar
from .eidos_classic_theme import (
    BACKGROUND, PANEL, FIELD, TEXT, MUTED, SIGNAL, EDGE, configure_classic,
    apply_window_icon, configure_window_motion, place_owned_window, brand_heading, review_actions,
    SPACE_1, SPACE_2, SPACE_3, SPACE_6, WIDE_BUTTON_MIN,
)


class PortableWindow:
    def __init__(self, parent, *, fixed_project=None):
        self.fixed_project = portable.project_root(fixed_project) if fixed_project is not None else None
        self.window = tk.Toplevel(parent)
        self.window.withdraw()
        self.window.title("EIDOS · Projects")
        self.window.geometry("1100x740")
        self.window.minsize(940, 680)
        self.window.configure(background=BACKGROUND)
        configure_classic(self.window)
        apply_window_icon(self.window, projects=True)
        self.root = self.fixed_project
        self.snapshot = None
        self.raw = None
        self.rollback_review = None
        self.paths = []
        self.provider = tk.StringVar(master=self.window, value="Claude")
        self.folder = tk.StringVar(master=self.window,
                                   value=str(self.root) if self.root is not None else "No project selected")

        heading = ttk.Frame(self.window, padding=(SPACE_6, SPACE_3))
        heading.pack(fill="x")
        brand_heading(heading, "EIDOS PROJECTS", projects=True).pack(side="left")
        if self.fixed_project is None:
            ttk.Button(heading, text="Choose Git project", command=self.choose).pack(side="right")
        else:
            ttk.Label(heading, text="Active workspace", style="Muted.TLabel").pack(side="right")
        ttk.Separator(self.window).pack(fill="x")

        footer = ttk.Frame(self.window, padding=(SPACE_6, SPACE_3))
        footer.pack(side="bottom", fill="x")
        ttk.Label(footer, text="Local workspace  ·  Confirm before writing",
                  style="Muted.TLabel").pack(side="left")
        ttk.Label(footer, text="Send prompts manually in ChatGPT or Claude",
                  style="Muted.TLabel").pack(side="right")
        ttk.Separator(self.window).pack(side="bottom", fill="x")

        shell = ttk.Frame(self.window, padding=(12, 12))
        shell.pack(fill="both", expand=True)
        context = ttk.Frame(shell, padding=SPACE_3, width=360)
        context.pack(side="left", fill="y", padx=(0, 12))
        context.pack_propagate(False)

        ttk.Label(context, text="Context", style="Page.TLabel").pack(anchor="w", pady=(0, 12))
        ttk.Label(context, text="ACTIVE PROJECT", style="Section.TLabel").pack(anchor="w")
        ttk.Label(context, textvariable=self.folder, wraplength=310,
                  style="Muted.TLabel").pack(anchor="w", fill="x", pady=(4, 12))
        ttk.Label(context, text="AI provider").pack(anchor="w")
        ttk.Combobox(context, textvariable=self.provider, values=portable.PROVIDERS,
                     state="readonly").pack(fill="x", pady=(4, 12))
        ttk.Label(context, text="Task", style="Section.TLabel").pack(anchor="w")
        self.task = tk.Text(context, height=4, wrap="word", font=("Segoe UI", 10),
                            background=FIELD, foreground=TEXT, insertbackground=TEXT,
                            selectbackground="#305465", selectforeground=TEXT,
                            relief="sunken", borderwidth=2, padx=8, pady=6,
                            highlightthickness=1, highlightbackground=EDGE, highlightcolor=SIGNAL)
        self.task.pack(fill="x", pady=(4, 12))
        ttk.Label(context, text="Source files", style="Section.TLabel").pack(anchor="w")
        source_actions = ttk.Frame(context)
        source_actions.pack(fill="x", pady=SPACE_2)
        ttk.Button(source_actions, text="Suggest files", command=self.suggest, width=-WIDE_BUTTON_MIN).pack(side="left")
        ttk.Button(source_actions, text="Select files", command=self.select, width=-WIDE_BUTTON_MIN).pack(side="right")
        self.source_count = ttk.Label(context, text="0 files selected", style="Muted.TLabel")
        self.source_count.pack(anchor="w", pady=(0, 4))
        ttk.Button(context, text="Export ZIP + copy prompt", style="Primary.TButton",
                   command=self.export).pack(side="bottom", fill="x", pady=(10, 0))
        source_box = ttk.Frame(context)
        source_box.pack(fill="both", expand=True)
        self.source_list = tk.Listbox(source_box, height=3, exportselection=False,
                                      font=("Consolas", 9), background=FIELD, foreground=TEXT,
                                      selectbackground="#305465", selectforeground=TEXT,
                                      relief="sunken", borderwidth=2, highlightthickness=1,
                                      highlightbackground=EDGE, highlightcolor=SIGNAL)
        source_y = ttk.Scrollbar(source_box, orient="vertical", command=self.source_list.yview)
        source_x = ttk.Scrollbar(source_box, orient="horizontal", command=self.source_list.xview)
        self.source_list.pack(fill="both", expand=True)
        auto_scrollbar(self.source_list, source_y)
        auto_scrollbar(self.source_list, source_x, side="bottom")

        main = ttk.Frame(shell)
        main.pack(side="left", fill="both", expand=True)
        package = ttk.Frame(main, padding=SPACE_3)
        package.pack(fill="x", pady=(0, 10))
        ttk.Label(package, text="Package", style="Section.TLabel").pack(anchor="w")
        ttk.Label(package, text="Paste the model's JSON draft to validate and preview changes.",
                  style="Muted.TLabel", wraplength=440).pack(anchor="w", pady=(4, 8))
        package_actions = ttk.Frame(package)
        package_actions.pack(fill="x")
        self.paste_button = ttk.Button(package_actions, text="Paste JSON draft", command=self.paste,
                                       width=-WIDE_BUTTON_MIN)
        self.paste_button.pack(side="left")
        self.install_button = ttk.Button(package_actions, text="Install", command=self.install,
                                         width=-WIDE_BUTTON_MIN,
                                         state="disabled")
        self.install_button.pack(side="right")

        history = ttk.Frame(main, padding=SPACE_3)
        history.pack(fill="x", pady=(0, 10))
        ttk.Label(history, text="Update history", style="Section.TLabel").pack(anchor="w")
        self.runs = ttk.Combobox(history, state="readonly", width=16)
        self.runs.pack(fill="x", pady=(6, 8))
        self.runs.bind("<<ComboboxSelected>>", self.invalidate_rollback)
        history_actions = ttk.Frame(history)
        history_actions.pack(fill="x")
        ttk.Button(history_actions, text="Refresh history", command=self.history, width=-WIDE_BUTTON_MIN).pack(side="left")
        self.rollback_button = ttk.Button(history_actions, text="Roll back", command=self.rollback,
                                          width=-WIDE_BUTTON_MIN,
                                          state="disabled")
        self.rollback_button.pack(side="right")
        self.rollback_preview_button = ttk.Button(
            history_actions, text="Preview rollback", command=self.preview_rollback, width=-WIDE_BUTTON_MIN)
        self.rollback_preview_button.pack(side="right", padx=(0, SPACE_2))
        self.sync_review_actions()

        ttk.Label(main, text="Preview & results", style="Section.TLabel").pack(anchor="w", pady=(0, 5))
        report = ttk.Frame(main)
        report.pack(fill="both", expand=True)
        self.view = tk.Text(report, wrap="word", state="disabled", font=("Consolas", 10),
                            background=PANEL, foreground=TEXT, selectbackground="#305465",
                            selectforeground=TEXT, relief="sunken", borderwidth=2,
                            padx=12, pady=10, highlightthickness=1,
                            highlightbackground=EDGE, highlightcolor=SIGNAL)
        report_y = ttk.Scrollbar(report, orient="vertical", command=self.view.yview)
        self.view.pack(fill="both", expand=True)
        auto_scrollbar(self.view, report_y)
        self.show(("Select only sources needed for your task, then export. " if self.fixed_project is not None
                   else "Choose a local Git project, select only sources needed for your task, then export. ") +
                  "Attach the ZIP and copied prompt in ChatGPT or Claude. Paste the model's JSON draft here. "
                  "No AI requests are sent by EIDOS.")
        place_owned_window(self.window, parent, 1100, 740)
        self.window.deiconify()

    def show(self, text):
        self.source_count.configure(text=f"{len(self.paths)} files selected")
        self.source_list.delete(0, "end")
        for path in self.paths:
            self.source_list.insert("end", path)
        self.view.configure(state="normal")
        self.view.delete("1.0", "end")
        self.view.insert("1.0", text)
        self.view.configure(state="disabled")

    def error(self, error):
        messagebox.showerror("EIDOS Projects", str(error), parent=self.window)

    def sync_review_actions(self):
        review_actions(self.paste_button, self.install_button,
                       selected=self.snapshot is not None, reviewed=self.raw is not None)
        review_actions(self.rollback_preview_button, self.rollback_button,
                       selected=self.root is not None and bool(self.runs.get()),
                       reviewed=self.rollback_review is not None)

    def invalidate_rollback(self, _event=None):
        self.rollback_review = None
        self.sync_review_actions()

    def reset(self):
        self.snapshot = self.raw = None
        self.invalidate_rollback()

    def choose(self):
        if self.fixed_project is not None:
            return
        selected = filedialog.askdirectory(parent=self.window, title="Select Git project root")
        if not selected:
            return
        try:
            root = portable.project_root(selected)
        except (ValueError, OSError, RuntimeError) as error:
            self.error(error)
            return
        self.root = root
        self.folder.set(str(root))
        self.paths = []
        self.reset()
        self.runs.set("")
        self.runs.configure(values=())
        self.show("Project selected. Select source files or view its portable update history.")

    def select(self):
        if self.root is None:
            return
        files = filedialog.askopenfilenames(parent=self.window, initialdir=self.root, title="Select source files")
        if not files:
            return
        try:
            paths = [portable.portable_path(Path(path).relative_to(self.root).as_posix()) for path in files]
            if not 1 <= len(paths) <= 32:
                raise ValueError("Select 1–32 files.")
        except (ValueError, OSError) as error:
            self.error(error)
            return
        self.reset()
        self.paths = paths
        self.show("Selected sources (review before sharing):\n" + "\n".join(paths))

    def suggest(self):
        if self.root is None:
            self.error("Choose a project first.")
            return
        from ..infrastructure.eidos_portable_context import propose
        try:
            rows = propose(self.root, self.task.get("1.0", "end").strip())
        except (ValueError, OSError, RuntimeError) as error:
            self.error(error)
            return
        if not rows:
            self.show("No confident filename match. Name a source file in the task or select files manually.")
            return
        dialog = tk.Toplevel(self.window)
        dialog.withdraw()
        configure_window_motion(dialog)
        dialog.title("Review proposed sources")
        apply_window_icon(dialog, projects=True)
        dialog.geometry("760x420")
        dialog.transient(self.window)
        dialog.configure(background=BACKGROUND)
        ttk.Label(dialog, text="Select files to include. Nothing is sent until you export.").pack(anchor="w", padx=12, pady=8)
        frame = ttk.Frame(dialog, padding=12)
        frame.pack(fill="both", expand=True)
        choices = tk.Listbox(frame, selectmode="multiple", exportselection=False,
                             font=("Consolas", 10), background=FIELD, foreground=TEXT,
                             selectbackground="#305465", selectforeground=TEXT,
                             relief="sunken", borderwidth=2, highlightthickness=1,
                             highlightbackground=EDGE, highlightcolor=SIGNAL)
        vertical = ttk.Scrollbar(frame, orient="vertical", command=choices.yview)
        auto_scrollbar(choices, vertical)
        scrollbar = ttk.Scrollbar(frame, orient="horizontal", command=choices.xview)
        auto_scrollbar(choices, scrollbar, side="bottom")
        choices.pack(fill="both", expand=True)
        for row in rows:
            choices.insert("end", f'{row["path"]}  |  {row["size_bytes"]:,} B  |  {row["reason"]}')
        choices.selection_set(0, "end")

        def accept():
            paths = [rows[index]["path"] for index in choices.curselection()]
            if not paths:
                self.error("Choose at least one source.")
                return
            self.reset()
            self.paths = paths
            self.show("Selected sources (review before sharing):\n" + "\n".join(paths))
            dialog.destroy()

        bar = ttk.Frame(dialog, padding=12)
        bar.pack(fill="x")
        ttk.Button(bar, text="Use selected files", command=accept, style="Primary.TButton").pack(side="right")
        ttk.Button(bar, text="Cancel", command=dialog.destroy).pack(side="right", padx=8)
        place_owned_window(dialog, self.window, 760, 420)
        dialog.deiconify()
        dialog.grab_set()

    def export(self):
        if self.root is None or not self.paths:
            self.error("Choose a project and source files.")
            return
        self.reset()
        try:
            instructions = portable.prompt(self.provider.get(), self.task.get("1.0", "end").strip())
            archive, snapshot = portable.prepare(self.root, self.paths)
            destination = filedialog.asksaveasfilename(parent=self.window, defaultextension=".zip",
                                                     initialfile="eidos-context.zip", filetypes=[("ZIP", "*.zip")])
            if not destination:
                return
            with open(destination, "xb") as stream:
                stream.write(archive)
            self.window.clipboard_clear()
            self.window.clipboard_append(instructions)
            self.snapshot = snapshot
            self.sync_review_actions()
            self.export_provider = self.provider.get()
            self.show(f"ZIP saved: {destination}\nPrompt copied. Attach ZIP and paste prompt in {self.export_provider}. "
                      "Copy the returned JSON object (without code fences), then choose Paste JSON draft.")
        except (ValueError, OSError, RuntimeError) as error:
            self.error(error)

    def paste(self):
        if self.snapshot is None:
            self.error("Export the context first.")
            return
        self.raw = None
        self.sync_review_actions()
        try:
            draft = self.window.clipboard_get().encode("utf-8")
            if draft.startswith(b"```"):
                raise ValueError("Copy the JSON object without code fences.")
            raw = portable.build(self.root, self.export_provider, draft, self.snapshot)
            status, rows = portable.review(self.root, raw)
            status, lines = reader.preview_lines(status, rows)
            self.show(status + "\n" + "\n".join(lines))
            if status == "READY":
                self.raw = raw
                self.sync_review_actions()
        except (ValueError, OSError, RuntimeError, tk.TclError) as error:
            self.error(error)

    def install(self):
        if self.raw is None:
            return
        raw = self.raw
        self.raw = None
        self.sync_review_actions()
        if not messagebox.askyesno("Install", f"Install reviewed changes in:\n{self.root}?", parent=self.window, default="no"):
            return
        output = StringIO()
        try:
            with redirect_stdout(output):
                code = portable.install(self.root, raw)
            self.show(f"Result code: {code}\n" + output.getvalue())
        except (ValueError, OSError, RuntimeError) as error:
            self.error(error)

    def history(self):
        if self.root is None:
            return
        self.reset()
        try:
            entries, _ = reader.execution_history(self.root, reader.local_storage(self.root))
            self.runs.configure(values=[row["Run ID"] for row in entries if row["Kind"] == "apply"])
            self.runs.set("")
            self.sync_review_actions()
            self.show("\n".join(f'{row["Run ID"]} · {row["State"]} · {row["Update"]}' for row in entries)
                      or "No history for this project.")
        except reader.READ_ERRORS as error:
            self.error(error)

    def preview_rollback(self):
        self.invalidate_rollback()
        if self.root is None or not self.runs.get():
            return
        try:
            rows, _, signature = portable.rollback_preview(self.root, self.runs.get())
            status, lines = reader.preview_lines("READY", rows)
            self.show(status + "\n" + "\n".join(lines))
            if status == "READY":
                self.rollback_review = (self.runs.get(), signature)
                self.sync_review_actions()
        except reader.READ_ERRORS as error:
            self.error(error)

    def rollback(self):
        if not self.rollback_review:
            return
        run_id, signature = self.rollback_review
        self.invalidate_rollback()
        if not messagebox.askyesno("Roll back", f"Restore reviewed files in:\n{self.root}?", parent=self.window, default="no"):
            return
        output = StringIO()
        try:
            with redirect_stdout(output):
                code = portable.rollback(self.root, run_id, signature)
            self.show(f"Result code: {code}\n" + output.getvalue())
        except reader.READ_ERRORS as error:
            self.error(error)
