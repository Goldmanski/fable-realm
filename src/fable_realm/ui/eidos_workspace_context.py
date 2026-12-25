"""Context preparation embedded in the active EIDOS Engine workspace."""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from tools.eidos import portable
from tools.eidos.repository import portable_scope, qualify, inspect
from .eidos_text import tr
from .eidos_classic_theme import auto_scrollbar
from .eidos_classic_theme import (
    BACKGROUND, FIELD, TEXT, SIGNAL, EDGE, apply_window_icon, configure_window_motion, place_owned_window,
    SPACE_1, SPACE_2, SPACE_3, WIDE_BUTTON_MIN,
)


def source_size(root, paths):
    """Count eligible local source bytes without reading or exporting contents."""
    if not paths:
        return 0
    try:
        with portable_scope(root, paths):
            sizes = [inspect(qualify(root, path)) for path in paths]
        if any(info is None for info in sizes):
            return None
        return sum(info.st_size for info in sizes)
    except (ValueError, OSError):
        return None


class WorkspaceContext:
    def __init__(self, window, parent, root, invalidate):
        self.window = window
        self.root = root
        self.invalidate = invalidate
        self.paths = []
        self.snapshot = None
        self.export_provider = None
        self.provider = tk.StringVar(master=window, value="Claude")
        context = ttk.Frame(parent, padding=SPACE_3)
        context.pack(fill="both", expand=True, padx=SPACE_3, pady=SPACE_3)
        ttk.Label(context, text=str(root), style="Muted.TLabel",
                  wraplength=560).pack(anchor="w", pady=(0, 8))
        ttk.Label(context, text=tr("AI provider")).pack(anchor="w")
        ttk.Combobox(context, textvariable=self.provider, values=portable.PROVIDERS,
                     state="readonly").pack(fill="x", pady=(4, 12))
        ttk.Label(context, text=tr("Task"), style="Section.TLabel").pack(anchor="w")
        self.task = tk.Text(context, height=4, wrap="word", font=("Segoe UI", 10),
                            background=FIELD, foreground=TEXT, insertbackground=TEXT,
                            selectbackground="#305465", selectforeground=TEXT,
                            relief="sunken", borderwidth=2, padx=8, pady=6,
                            highlightthickness=1, highlightbackground=EDGE, highlightcolor=SIGNAL)
        self.task.pack(fill="x", pady=(4, 12))
        ttk.Label(context, text=tr("Source files"), style="Section.TLabel").pack(anchor="w")
        source_actions = ttk.Frame(context)
        source_actions.pack(fill="x", pady=SPACE_2)
        ttk.Button(source_actions, text=tr("Suggest files"), command=self.suggest, width=-WIDE_BUTTON_MIN).pack(side="left")
        ttk.Button(source_actions, text=tr("Select files"), command=self.select, width=-WIDE_BUTTON_MIN).pack(side="right")
        self.source_count = ttk.Label(context, text=tr("0 files selected"), style="Muted.TLabel")
        self.source_count.pack(anchor="w", pady=(0, 4))
        self.status = ttk.Label(context, text="", style="Muted.TLabel", wraplength=560)
        self.status.pack(side="bottom", fill="x", pady=(SPACE_2, 0))
        ttk.Button(context, text=tr("Export ZIP + copy prompt"), style="Primary.TButton",
                   command=self.export).pack(side="bottom", anchor="e", pady=(SPACE_3, 0))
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

        self.show(tr("Select source files, export the context, then paste the model draft in Packages."))

    def show(self, text):
        size = source_size(self.root, self.paths)
        size_label = tr("size unavailable") if size is None else f"{size:,} B"
        self.source_count.configure(text=tr("{count} files selected · {size} / 750,000 B",
                                            count=len(self.paths), size=size_label))
        self.source_list.delete(0, "end")
        for path in self.paths:
            self.source_list.insert("end", path)
        self.status.configure(text=text.split("\n", 1)[0] if text.startswith(tr("Selected sources")) else text)

    def error(self, error):
        messagebox.showerror(tr("EIDOS Context"), str(error), parent=self.window)

    def reset(self):
        self.snapshot = None
        self.export_provider = None
        self.invalidate()

    def select(self):
        if self.root is None:
            return
        files = filedialog.askopenfilenames(parent=self.window, initialdir=self.root, title=tr("Select source files"))
        if not files:
            return
        try:
            paths = [portable.portable_path(Path(path).relative_to(self.root).as_posix()) for path in files]
            if not 1 <= len(paths) <= 32:
                raise ValueError(tr("Select 1–32 files."))
        except (ValueError, OSError) as error:
            self.error(error)
            return
        self.reset()
        self.paths = paths
        self.show(tr("Selected sources (review before sharing):\n") + "\n".join(paths))

    def suggest(self):
        if self.root is None:
            self.error(tr("Choose a project first."))
            return
        from ..infrastructure.eidos_portable_context import propose
        try:
            rows = propose(self.root, self.task.get("1.0", "end").strip())
        except (ValueError, OSError, RuntimeError) as error:
            self.error(error)
            return
        if not rows:
            self.show(tr("No confident filename match. Name a source file in the task or select files manually."))
            return
        dialog = tk.Toplevel(self.window)
        dialog.withdraw()
        configure_window_motion(dialog)
        dialog.title(tr("Review proposed sources"))
        apply_window_icon(dialog)
        dialog.geometry("760x420")
        dialog.transient(self.window)
        dialog.configure(background=BACKGROUND)
        ttk.Label(dialog, text=tr("Select files to include. Nothing is sent until you export.")).pack(anchor="w", padx=12, pady=8)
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
                self.error(tr("Choose at least one source."))
                return
            self.reset()
            self.paths = paths
            self.show(tr("Selected sources (review before sharing):\n") + "\n".join(paths))
            dialog.destroy()

        bar = ttk.Frame(dialog, padding=12)
        bar.pack(fill="x")
        ttk.Button(bar, text=tr("Use selected files"), command=accept, style="Primary.TButton", width=-WIDE_BUTTON_MIN).pack(side="right")
        ttk.Button(bar, text=tr("Cancel"), command=dialog.destroy, width=-WIDE_BUTTON_MIN).pack(side="right", padx=(0, SPACE_2))
        place_owned_window(dialog, self.window, 760, 420)
        dialog.deiconify()
        dialog.grab_set()

    def export(self):
        if self.root is None or not self.paths:
            self.error(tr("Choose a project and source files."))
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
            self.export_provider = self.provider.get()
            self.show(f"ZIP saved ({len(archive):,} B): {destination}\nPrompt copied. Attach ZIP and paste prompt in {self.export_provider}. "
                      "Copy the JSON object without code fences, then open Packages and choose Paste JSON draft.")
        except (ValueError, OSError, RuntimeError) as error:
            self.error(error)

