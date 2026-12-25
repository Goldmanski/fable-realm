"""Read-only, searchable Help & Guide inside the existing Classic workbench."""
import tkinter as tk
from tkinter import ttk

from .eidos_classic_theme import auto_scrollbar
from .eidos_classic_theme import BACKGROUND, FIELD, TEXT, MUTED, SIGNAL, HIGHLIGHT, EDGE, SPACE_2, SPACE_3
from .eidos_guide_content import guide_topics, matching_topics
from .eidos_text import tr


class GuideView:
    def __init__(self, parent, destinations, navigate):
        self.destinations = destinations
        self.navigate = navigate
        self.topics = guide_topics()
        self.matches = []
        self.current = None
        container = ttk.Frame(parent, padding=SPACE_3)
        container.pack(fill="both", expand=True)
        toolbar = ttk.Frame(container)
        toolbar.pack(fill="x", pady=(0, SPACE_2))
        ttk.Label(toolbar, text=tr("Search guide")).pack(side="left", padx=(0, SPACE_2))
        self.search = tk.StringVar(master=parent)
        self.entry = ttk.Entry(toolbar, textvariable=self.search)
        self.entry.pack(side="left", fill="x", expand=True)
        ttk.Button(toolbar, text=tr("Clear"), command=lambda: self.search.set("")).pack(side="right", padx=(SPACE_2, 0))

        body = ttk.Frame(container)
        body.pack(fill="both", expand=True)
        topics = ttk.Frame(body, padding=SPACE_2)
        topics.pack(side="left", fill="y", padx=(0, SPACE_2))
        self.listbox = tk.Listbox(topics, width=23, height=9, exportselection=False,
                                 font=("Segoe UI", 10), background=FIELD, foreground=TEXT,
                                 selectbackground="#305465", selectforeground=SIGNAL,
                                 relief="flat", borderwidth=0, highlightthickness=1,
                                 highlightbackground=EDGE, highlightcolor=SIGNAL)
        list_scroll = ttk.Scrollbar(topics, orient="vertical", command=self.listbox.yview)
        
        self.listbox.pack(side="left", fill="both", expand=True)
        auto_scrollbar(self.listbox, list_scroll)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        article = ttk.Frame(body, padding=SPACE_2)
        article.pack(side="left", fill="both", expand=True)
        footer = ttk.Frame(article)
        footer.pack(side="bottom", fill="x", pady=(SPACE_2, 0))
        self.related = ttk.Button(footer, text=tr("Open related screen"), command=self.open_related)
        self.related.pack(side="right")
        document = ttk.Frame(article)
        document.pack(fill="both", expand=True)
        self.text = tk.Text(document, wrap="word", borderwidth=0, relief="flat",
                            background=BACKGROUND, foreground=TEXT, font=("Segoe UI", 11),
                            selectbackground="#305465", selectforeground=TEXT,
                            padx=SPACE_3, pady=SPACE_2, highlightthickness=0, cursor="arrow",
                            width=1, height=1, undo=False)
        scroll = ttk.Scrollbar(document, orient="vertical", command=self.text.yview)
        
        self.text.pack(side="left", fill="both", expand=True)
        auto_scrollbar(self.text, scroll)
        self.text.tag_configure("title", foreground=SIGNAL, font=("Segoe UI", 17, "bold"), spacing3=12)
        self.text.tag_configure("heading", foreground=HIGHLIGHT, font=("Segoe UI", 11, "bold"), spacing1=5, spacing3=4)
        self.text.tag_configure("body", foreground=TEXT, spacing3=8)
        self.text.tag_configure("code", foreground=SIGNAL, background=FIELD, font=("Consolas", 10), spacing1=4, spacing3=10)
        self.search.trace_add("write", self.filter_topics)
        self.filter_topics()

    def filter_topics(self, *_):
        previous = self.current[0] if self.current else None
        self.matches = matching_topics(self.topics, self.search.get())
        self.listbox.delete(0, "end")
        for topic in self.matches:
            self.listbox.insert("end", topic[1])
        if not self.matches:
            self.render(None)
            return
        index = next((index for index, topic in enumerate(self.matches) if topic[0] == previous), 0)
        self.listbox.selection_set(index)
        self.listbox.activate(index)
        self.listbox.see(index)
        self.render(self.matches[index])

    def select_topic(self, key):
        self.search.set("")
        index = next(i for i, topic in enumerate(self.matches) if topic[0] == key)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(index)
        self.listbox.activate(index)
        self.listbox.see(index)
        self.render(self.matches[index])

    def on_select(self, _event=None):
        selection = self.listbox.curselection()
        if selection and selection[0] < len(self.matches):
            self.render(self.matches[selection[0]])

    def render(self, topic):
        self.current = topic
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        if topic is None:
            self.text.insert("end", tr("No matching topics"), "title")
            self.text.insert("end", "\n" + tr("Try a different search term or clear the search."), "body")
            self.related.configure(state="disabled", text=tr("Open related screen"))
        else:
            _, title, destination, blocks = topic
            self.text.insert("end", title + "\n", "title")
            for tag, text in blocks:
                self.text.insert("end", text + "\n", tag)
            if destination in self.destinations:
                self.related.configure(state="normal", text=tr("Open {screen}", screen=self.destinations[destination][0]))
            else:
                self.related.configure(state="disabled", text=tr("Open related screen"))
        self.text.configure(state="disabled")
        self.text.yview_moveto(0)

    def open_related(self):
        if self.current and self.current[2] in self.destinations:
            self.navigate(self.destinations[self.current[2]][1])
