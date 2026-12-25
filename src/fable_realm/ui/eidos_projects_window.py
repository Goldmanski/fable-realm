"""EIDOS Classic project selector. The launcher owns the active workspace."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from ..infrastructure.eidos_project_registry import ProjectRegistry
from .eidos_text import tr
from .eidos_classic_theme import auto_scrollbar, fit_label_width
from .eidos_classic_theme import (
    BACKGROUND, PANEL, TEXT, SIGNAL, EDGE, configure_classic,
    apply_window_icon, brand_heading, place_owned_window, SPACE_2, SPACE_3, SPACE_4, WIDE_BUTTON_MIN,
)


class ProjectsWindow:
    def __init__(self, parent, registry, initial_project=None):
        self.window = tk.Toplevel(parent)
        self.window.withdraw()
        self.window.title("EIDOS PROJECTS")
        self.window.geometry("860x480")
        self.window.minsize(630, 350)
        self.window.configure(background=BACKGROUND)
        style = configure_classic(self.window)
        apply_window_icon(self.window, projects=True)
        style.configure("Projects.Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=TEXT, bordercolor=EDGE, rowheight=32)
        style.map("Projects.Treeview", background=[("selected", "#305465")],
                  foreground=[("selected", SIGNAL)])
        style.configure("Projects.Treeview.Heading", foreground=TEXT,
                        background="#202D3F", relief="raised")
        self.registry = registry
        self.selected = None
        self.projects = []
        self.window.protocol("WM_DELETE_WINDOW", self.cancel)

        header = ttk.Frame(self.window, padding=(SPACE_4, SPACE_3))
        header.pack(fill="x")
        brand_heading(header, "EIDOS PROJECTS", projects=True).pack(side="left")
        ttk.Button(header, text=tr("Add project"), command=self.add).pack(side="right")
        ttk.Separator(self.window).pack(fill="x")

        footer = ttk.Frame(self.window, padding=(SPACE_4, SPACE_3))
        footer.pack(side="bottom", fill="x")
        ttk.Button(footer, text=tr("Cancel"), command=self.cancel, width=-WIDE_BUTTON_MIN).pack(side="right")
        self.open_button = ttk.Button(footer, text=tr("Open project"), style="Primary.TButton", width=-WIDE_BUTTON_MIN,
                                      state="disabled", command=self.open)
        self.open_button.pack(side="right", padx=(0, 8))
        self.remove_button = ttk.Button(footer, text=tr("Remove from list"), style="Danger.TButton", state="disabled", width=-WIDE_BUTTON_MIN,
                                        command=self.remove)
        self.remove_button.pack(side="left")
        ttk.Separator(self.window).pack(side="bottom", fill="x")

        body = ttk.Frame(self.window, padding=SPACE_4)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text=tr("Recent projects"), style="Page.TLabel").pack(anchor="w", pady=(0, 8))
        # Reserve the status line before the table consumes the available height.
        self.status = ttk.Label(body, text="", style="Muted.TLabel", wraplength=560)
        self.status.pack(side="bottom", fill="x", pady=(SPACE_2, 0))
        fit_label_width(self.status)
        container = ttk.Frame(body)
        container.pack(fill="both", expand=True)
        self.table = ttk.Treeview(container, columns=("project", "path"), show="headings",
                                  selectmode="browse", height=7, style="Projects.Treeview")
        self.table.heading("project", text=tr("Project"))
        self.table.heading("path", text=tr("Local Git repository"))
        self.table.column("project", width=170, minwidth=140, stretch=False)
        self.table.column("path", width=550, minwidth=260)
        vertical = ttk.Scrollbar(container, orient="vertical", command=self.table.yview)
        horizontal = ttk.Scrollbar(container, orient="horizontal", command=self.table.xview)
        self.table.pack(fill="both", expand=True)
        auto_scrollbar(self.table, vertical)
        auto_scrollbar(self.table, horizontal, side="bottom")
        self.table.bind("<<TreeviewSelect>>", self.selection_changed)
        self.table.bind("<Double-1>", self.open_row)
        self.table.bind("<Return>", self.open)
        try:
            if initial_project is not None:
                self.registry.seed(initial_project)
            self.refresh()
        except (ValueError, OSError, RuntimeError) as error:
            self.status.configure(text=str(error))
        if parent.winfo_viewable():
            self.window.transient(parent)
        place_owned_window(self.window, parent, 860, 480)
        self.window.deiconify()

    def refresh(self, selected=None):
        self.projects = self.registry.load()
        for row in self.table.get_children():
            self.table.delete(row)
        for index, project in enumerate(self.projects):
            self.table.insert("", "end", iid=str(index), values=(project.name, str(project)))
        if self.projects:
            index = self.projects.index(selected) if selected in self.projects else 0
            self.table.selection_set(str(index))
            self.table.focus(str(index))
            self.status.configure(text=tr("Double-click a project or select Open project."))
        else:
            self.status.configure(text=tr("Add a local Git repository to get started."))
        self.selection_changed()

    def selected_project(self):
        selection = self.table.selection()
        if selection:
            return self.projects[int(selection[0])]
        return None

    def selection_changed(self, _event=None):
        state = "normal" if self.selected_project() is not None else "disabled"
        self.open_button.configure(state=state)
        self.remove_button.configure(state=state)

    def add(self):
        path = filedialog.askdirectory(parent=self.window, title=tr("Select Git project root"),
                                       mustexist=True)
        if path:
            try:
                self.refresh(self.registry.add(Path(path)))
            except (ValueError, OSError, RuntimeError) as error:
                messagebox.showerror(tr("Add project"), str(error), parent=self.window)

    def open_row(self, event):
        row = self.table.identify_row(event.y)
        if row:
            self.table.selection_set(row)
            self.open()

    def open(self, _event=None):
        project = self.selected_project()
        if project is None:
            return
        try:
            self.selected = self.registry.open(project)
        except (ValueError, OSError, RuntimeError) as error:
            messagebox.showerror(tr("Open project"), str(error), parent=self.window)
            return
        self.window.destroy()

    def remove(self):
        project = self.selected_project()
        if project is None:
            return
        if not messagebox.askyesno(tr("Remove from list"),
                                   tr("Remove {project} from the project list?\nFiles on disk will be kept.", project=project.name),
                                   parent=self.window, default="no"):
            return
        try:
            self.registry.remove(project)
            self.refresh()
        except (ValueError, OSError, RuntimeError) as error:
            messagebox.showerror(tr("Remove project"), str(error), parent=self.window)

    def cancel(self):
        self.selected = None
        self.window.destroy()


def choose_project(parent, initial_project=None, registry=None):
    """Return a validated project root, or None when the chooser is cancelled."""
    if registry is None:
        registry = ProjectRegistry()
    chooser = ProjectsWindow(parent, registry, initial_project)
    chooser.window.grab_set()
    chooser.table.focus_set()
    parent.wait_window(chooser.window)
    return chooser.selected


if __name__ == "__main__":
    # Standalone selector preview. The engine is connected in the launcher step.
    root = tk.Tk()
    root.withdraw()
    try:
        selected = choose_project(root)
        if selected is not None:
            print(selected)
    finally:
        root.destroy()
