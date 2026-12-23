"""Shared EIDOS Classic styles for native Tk windows."""

from pathlib import Path
import tkinter as tk
from tkinter import ttk

BACKGROUND = "#111823"
SIDEBAR = "#131A25"
PANEL = "#192535"
FIELD = "#0F1723"
TEXT = "#E8F0F6"
MUTED = "#B0BFD1"
SIGNAL = "#78E0CE"
HIGHLIGHT = "#EFC287"
EDGE = "#8495A8"
SHADOW = "#080E17"
SPACE_1 = 4
SPACE_2 = 8
SPACE_3 = 12
SPACE_4 = 16
SPACE_6 = 24
BUTTON_MIN = 12
WIDE_BUTTON_MIN = 16
BUTTON_MIN_PX = 110
BUTTON_HEIGHT = 36
NAV_HEIGHT = 40
BRANDING_DIR = Path(__file__).resolve().parents[3] / "eidos-branding"


def window_icon_path(projects=False):
    return BRANDING_DIR / ("eidos-projects.ico" if projects else "eidos-engine.ico")


def apply_window_icon(window, *, projects=False):
    """Use the host application's branding, independent of the selected project."""
    icon = window_icon_path(projects)
    if icon.is_file():
        try:
            if isinstance(window, tk.Tk):
                window.iconbitmap(default=str(icon))
            window.iconbitmap(str(icon))
        except tk.TclError:
            pass


def brand_heading(parent, title, *, projects=False):
    """Keep the original title if the optional branding asset is unavailable."""
    label = ttk.Label(parent, text="\u25c6  " + title, style="Title.TLabel")
    mark = BRANDING_DIR / ("eidos-projects-mark.png" if projects else "eidos-engine-mark.png")
    if mark.is_file():
        try:
            image = tk.PhotoImage(master=parent, file=str(mark))
            label.configure(image=image, text="  " + title, compound="left")
            label.image = image
        except tk.TclError:
            pass
    return label


def review_actions(preview, commit, *, selected, reviewed):
    """Style the next available action without changing validation rules."""
    preview.configure(
        state="normal" if selected else "disabled",
        style="Primary.TButton" if selected and not reviewed else "TButton",
    )
    commit.configure(
        state="normal" if reviewed else "disabled",
        style="Primary.TButton" if reviewed else "TButton",
    )


def mark_keyboard_button(root, button=None):
    """Only an explicitly keyboard-focused button gets the accent border."""
    previous = root._eidos_keyboard_button
    if previous is not None and previous is not button:
        try:
            previous.state(["!alternate"])
        except tk.TclError:
            pass
    root._eidos_keyboard_button = None
    if isinstance(button, ttk.Button):
        try:
            button.state(["alternate"])
            root._eidos_keyboard_button = button
        except tk.TclError:
            pass


def mouse_button_focus(event, root):
    root._eidos_keyboard_navigation = False
    mark_keyboard_button(root)


def keyboard_button_focus(event, root):
    root._eidos_keyboard_navigation = True
    try:
        mark_keyboard_button(root, root.focus_get())
    except (tk.TclError, KeyError):
        mark_keyboard_button(root)


def button_focus_in(event, root):
    if root._eidos_keyboard_navigation:
        mark_keyboard_button(root, event.widget)


def button_focus_out(event, root):
    if root._eidos_keyboard_button is event.widget:
        mark_keyboard_button(root)


def configure_button_focus(window):
    # Keep the native focus and activation logic intact. Only the optional
    # keyboard accent changes; the dotted focus element is not in the layout.
    root = window._root()
    if getattr(root, "_eidos_button_focus_ready", False):
        return
    root._eidos_button_focus_ready = True
    root._eidos_keyboard_navigation = False
    root._eidos_keyboard_button = None
    for sequence in ("<ButtonPress-1>", "<ButtonRelease-1>"):
        root.bind_class("TButton", sequence, lambda event: mouse_button_focus(event, root), add="+")
    root.bind_all("<ButtonPress-1>", lambda event: mouse_button_focus(event, root), add="+")
    for sequence in ("<KeyPress>", "<Key-space>", "<Key-Return>"):
        root.bind_class("TButton", sequence, lambda event: keyboard_button_focus(event, root), add="+")
    for sequence in ("<KeyPress>", "<<NextWindow>>", "<<PrevWindow>>"):
        root.bind_all(sequence, lambda event: keyboard_button_focus(event, root), add="+")
    root.bind_class("TButton", "<FocusIn>", lambda event: button_focus_in(event, root), add="+")
    root.bind_class("TButton", "<FocusOut>", lambda event: button_focus_out(event, root), add="+")


def configure_classic(window):
    """Use square, raised controls and consistently readable dark fields."""
    style = ttk.Style(window)
    style.theme_use("clam")
    configure_button_focus(window)
    style.configure(".", font=("Segoe UI", 10), background=BACKGROUND,
                    foreground=TEXT, fieldbackground=FIELD,
                    selectbackground="#305465", selectforeground=TEXT,
                    bordercolor=EDGE, lightcolor=EDGE, darkcolor=SHADOW)
    style.configure("Title.TLabel", foreground=SIGNAL, font=("Segoe UI", 23, "bold"))
    style.configure("Page.TLabel", font=("Segoe UI", 17, "bold"))
    style.configure("Section.TLabel", foreground=HIGHLIGHT, font=("Segoe UI", 11, "bold"))
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("Side.TFrame", background=SIDEBAR)
    style.configure("Side.TLabel", background=SIDEBAR, foreground=TEXT)
    style.configure("SideMuted.TLabel", background=SIDEBAR, foreground=MUTED)
    # The clam theme draws a dotted rectangle in Button.focus independently
    # of the native widget's selection. Remove the drawing element entirely.
    style.layout("TButton", [
        ("Button.border", {"sticky": "nswe", "border": 1, "children": [
            ("Button.padding", {"sticky": "nswe", "children": [
                ("Button.label", {"sticky": "nswe"}),
            ]}),
        ]}),
    ])
    style.configure("TButton", background="#202D3F", foreground=TEXT,
                    padding=(10, 7), width=-BUTTON_MIN, anchor="center", relief="raised", borderwidth=2,
                    bordercolor=SHADOW, lightcolor=EDGE, darkcolor=SHADOW)
    style.map("TButton",
              background=[("disabled", "#1A2331"), ("pressed", "#12232E"),
                          ("active", "#2B4053")],
              foreground=[("disabled", "#8290A2"), ("pressed", SIGNAL)],
              bordercolor=[("alternate focus !disabled", SIGNAL)],
              lightcolor=[("alternate focus !disabled", SIGNAL)],
              darkcolor=[("alternate focus !disabled", SIGNAL)],
              padding=[("!disabled", (11, 8)), ("disabled", (11, 8))],
              relief=[("pressed", "sunken"), ("!pressed", "raised")])
    style.configure("Primary.TButton", background="#69D7C2", foreground="#0C2025",
                    lightcolor="#C5FFF4", darkcolor="#28665E")
    style.map("Primary.TButton",
              background=[("disabled", "#1A2331"), ("pressed", "#50B9A7"),
                          ("active", "#91E8D6")],
              foreground=[("disabled", "#8290A2"), ("!disabled", "#0C2025")],
              bordercolor=[("alternate focus !disabled", "#0C2025")],
              lightcolor=[("alternate focus !disabled", "#0C2025")],
              darkcolor=[("alternate focus !disabled", "#0C2025")])
    style.configure("Nav.TButton", anchor="center", padding=(12, 9), background=SIDEBAR)
    # Keep original sizes after removing the 1 px focus element.
    style.map("Nav.TButton", padding=[("!disabled", (13, 10)), ("disabled", (13, 10))])
    style.configure("NavSelected.TButton", anchor="center", padding=(12, 9),
                    background="#1B333C", foreground=SIGNAL,
                    relief="sunken", lightcolor="#536579")
    style.map("NavSelected.TButton", relief=[("!disabled", "sunken")],
              padding=[("!disabled", (13, 10)), ("disabled", (13, 10))],
              foreground=[("!disabled", SIGNAL)],
              background=[("!disabled", "#1B333C")])
    style.configure("TCombobox", arrowcolor=SIGNAL, fieldbackground=FIELD,
                    foreground=TEXT, background="#202D3F", padding=(4, 9),
                    arrowsize=14, bordercolor=EDGE, lightcolor=EDGE, darkcolor=SHADOW)
    style.map("TCombobox", fieldbackground=[("readonly", FIELD)],
              foreground=[("readonly", TEXT)], selectbackground=[("readonly", FIELD)],
              selectforeground=[("readonly", TEXT)])
    style.configure("TEntry", padding=(4, 9), fieldbackground=FIELD)
    style.configure("TScrollbar", background="#34475C", troughcolor=FIELD,
                    arrowcolor=TEXT, bordercolor=SHADOW,
                    lightcolor=EDGE, darkcolor=SHADOW, arrowsize=14, gripcount=4)
    style.map("TScrollbar", background=[("pressed", "#12232E"), ("active", "#2B4053")])
    style.configure("Classic.TNotebook", background=BACKGROUND, borderwidth=0,
                    tabmargins=0)
    # The sidebar provides the keyboard-accessible navigation buttons.
    style.layout("Classic.TNotebook.Tab", [])
    window.option_add("*TCombobox*Listbox.background", FIELD)
    window.option_add("*TCombobox*Listbox.foreground", TEXT)
    window.option_add("*TCombobox*Listbox.selectBackground", "#305465")
    window.option_add("*TCombobox*Listbox.selectForeground", TEXT)
    return style
