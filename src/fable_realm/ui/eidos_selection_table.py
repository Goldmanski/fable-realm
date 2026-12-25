"""Classic selection lists with stable keys and explicit user selection."""
from tkinter import ttk

from .eidos_classic_theme import auto_scrollbar
from .eidos_classic_theme import PANEL, TEXT, SIGNAL, EDGE


class SelectionTable(ttk.Frame):
    def __init__(self, parent, columns, on_select):
        super().__init__(parent)
        self._selected = ""
        self._keys = {}
        self._on_select = on_select
        style = ttk.Style(self)
        style.configure("Eidos.Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=TEXT, bordercolor=EDGE, rowheight=27)
        style.map("Eidos.Treeview", background=[("selected", "#305465")],
                  foreground=[("selected", SIGNAL)])
        style.configure("Eidos.Treeview.Heading", foreground=TEXT,
                        background="#202D3F", relief="raised")
        self.table = ttk.Treeview(self, columns=tuple(col[0] for col in columns),
                                  show="headings", selectmode="browse",
                                  height=4, style="Eidos.Treeview")
        for key, label, width, stretch in columns:
            self.table.heading(key, text=label)
            self.table.column(key, width=width, minwidth=width, stretch=stretch)
        vertical = ttk.Scrollbar(self, orient="vertical", command=self.table.yview)
        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.table.xview)
        self.table.pack(fill="both", expand=True)
        auto_scrollbar(self.table, vertical)
        auto_scrollbar(self.table, horizontal, side="bottom")
        self.table.bind("<<TreeviewSelect>>", self._selection_changed)

    def get(self):
        # Read the actual selection so a queued Tk event cannot leave a stale key.
        selection = self.table.selection()
        return self._keys.get(selection[0], "") if selection else ""

    def set(self, key):
        self._selected = key if key in self._keys.values() else ""
        for iid, value in self._keys.items():
            if value == self._selected:
                self.table.selection_set(iid)
                self.table.focus(iid)
                self.table.see(iid)
                return
        selected = self.table.selection()
        if selected:
            self.table.selection_remove(*selected)

    def replace(self, rows):
        selected = self.get()
        for iid in self.table.get_children():
            self.table.delete(iid)
        self._keys = {}
        for index, (key, values) in enumerate(rows):
            iid = str(index)
            self._keys[iid] = key
            self.table.insert("", "end", iid=iid, values=values)
        self.set(selected)

    def _selection_changed(self, _event=None):
        selected = self.get()
        if selected != self._selected:
            self._selected = selected
            self._on_select()
