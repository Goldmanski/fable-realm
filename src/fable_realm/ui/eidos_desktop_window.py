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
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from ..infrastructure import eidos_analytics_reader as analytics
from ..infrastructure import eidos_history_dashboard as historical
from ..infrastructure import eidos_model_advice as models
from ..infrastructure import eidos_reader as engine
from ..infrastructure.eidos_runtime import installation_root, legacy_project
from ..infrastructure.eidos_developer_access import DeveloperAccess, developer_build
from ..infrastructure import eidos_product_update as product_update
from . import eidos_chrome_host as chrome_host
from .eidos_desktop_server import DesktopServer, PORT
from .eidos_workspace_context import WorkspaceContext
from .eidos_report_panels import ReportPanels
from .eidos_selection_table import SelectionTable
from .eidos_text import tr, LANGUAGES, language, load_language, save_language
from .eidos_classic_theme import (
    BACKGROUND, PANEL, TEXT, MUTED, SIGNAL, HIGHLIGHT, EDGE, configure_classic,
    apply_window_icon, brand_heading, review_actions, install_move_limiter,
    load_main_window_state, save_main_window_state, restore_main_window_state,
    SPACE_1, SPACE_2, SPACE_3, SPACE_4, SPACE_6, WIDE_BUTTON_MIN, auto_scrollbar,
)


PERIODS = {"Today": 1, "3 days": 3, "7 days": 7, "30 days": 30, "Custom": None}
# One character per pixel. Dots leave the native button surface visible.
ICON_PALETTE = {
    "k": "#080918", "d": "#454363", "s": "#85879C", "l": "#C9CFDA", "w": "#FFFFFF",
    "c": "#5BFFFF", "b": "#166DF0", "u": "#18238B", "g": "#39E26B", "v": "#087344",
    "y": "#FFED54", "o": "#F8A22C", "n": "#985021", "r": "#ED3938",
    "p": "#4E1680", "M": "#A034BA", "m": "#EC90FF",
}
NAV_PIXELS = {
    "Context": (
        "....kkkkkkkkkkk.....",
        "....kwwwwwwwwksk....",
        "....kwwwwwwwwkwwk...",
        "....kwwwwwwwwkkkkk..",
        "....kwwwwwwwwwwwsk..",
        "....kwwddddddddwsk..",
        "....kwwwwwwwwwwwsk..",
        "....kwwddddddddwsk..",
        "...kkkkkwwwwwwwwsk..",
        "..kwcccbkddddddwsk..",
        ".kwcwcccbkwwwwwwsk..",
        ".kwcccccbkdddddwsk..",
        ".kccccbbbkwwwwwwsk..",
        "..kbbbbkkkdddddwsk..",
        "...kkkkkswkwwwwwsk..",
        "....kwwwkswkwwwwsk..",
        "....kwwwwksbkwwwsk..",
        "....ksssssksbksssk..",
        "....kkkkkkkkkkkkkk..",
        "....................",
    ),
    "Packages": (
        "........kkk.........",
        "......kkwwykk.......",
        "....kkwwyyyookk.....",
        "..kkwwyrryyooookk...",
        ".kwwyrryyooorrryykk.",
        ".kwyyyooyyrrryyookk.",
        ".koyyyoorryyyooookk.",
        ".kyooyyyyyyoooorrkk.",
        ".kyyyooyyoooorrrnkk.",
        ".kyyyyykkrrrrrnnnkk.",
        ".kyyrrykkrrnnnonnkk.",
        ".kyrrrykkronnoonnkk.",
        ".kyyrrykkonnooonnkk.",
        ".kyyyyykkonnonnnnkk.",
        "..koyyykkonnnnnnkk..",
        "...kkoykkonnnnkk....",
        ".....kkokonnkk......",
        ".......kknkk........",
        ".........kk.........",
        "....................",
    ),
    "Update history": (
        "........kkkkkk......",
        "......kkwllllskk....",
        ".....kwlkkkkkkssk...",
        "....kwlkwbwwwwkssk..",
        "...kwlkwrwwwwwbkssk.",
        "...klkwwwrwwwwwwksk.",
        "..kwkwwwwrwwwwwwksk.",
        "..klkbwwwrwwwwbwksk.",
        "..klkwwwwrkdddwwksk.",
        "..klkkwwwwwwwwwwksk.",
        "...kgkwwwwwwwwwksk..",
        "..kggkkkkkkwwbkskk..",
        ".kgggggggggkkkskk...",
        "kwgggggggggggkkk....",
        ".kggggkkkkkkggk.....",
        "..kggk......kgk.....",
        "...kgk......kgk.....",
        "....kk.....kgk......",
        "..........kkk.......",
        "....................",
    ),
    "Analytics": (
        "....................",
        "....................",
        "kkkkkkkkkkkkkkkkkkkk",
        "kwwwwwwwwwwwwkkkkwdk",
        "kwwwwwwwwwwwwkbukldk",
        "kwwwwwwwwwwwwkbukldk",
        "kwssssssssssskbukldk",
        "kwwwwwwwkkkkwkbukldk",
        "kwwwwwwwkgvkwkbukldk",
        "kwsssssskgvkskbukldk",
        "kwwkkkkwkgvkwkbukldk",
        "kwwkrokwkgvkwkbukldk",
        "kwskrokskgvkskbukldk",
        "kwwkrokwkgvkwkbukldk",
        "kwwkrokwkgvkwkbukldk",
        "kwwknnkwkvvkwkuukldk",
        "kwlkkkklkkkklkkkkldk",
        "kddddddddddddddddddk",
        "kkkkkkkkkkkkkkkkkkkk",
        "....................",
    ),
    "Model advice": (
        "....l..l..l..l......",
        "....ly.ly.ly.ly.....",
        "..kkkkkkkkkkkkkkkk..",
        "..kwwwwwwwwwwwwwvk..",
        "wwkwkkkkkkkkkkkkvkww",
        ".okwklllllllllkkvko.",
        "..kwklcccccccckkvk..",
        "wwkwklcbbbbbbckkvkww",
        ".okwklcbwccbbckkvko.",
        "..kwklcbcccbuckkvk..",
        "wwkwklcbccbbuckkvkww",
        ".okwklcbbbbuuckkvko.",
        "..kwklcbuuuuuckkvk..",
        "wwkwklcccccccckkvkww",
        ".okwkkkkkkkkkkkkvko.",
        "..kwkkkkkkkkkkkkvk..",
        "..kvvvvvvvvvvvvvvk..",
        "..kkkkkkkkkkkkkkkk..",
        "....ly.ly.ly.ly.....",
        "....l..l..l..l......",
    ),
    "Settings": (
        ".......kkkkk........",
        ".......kwwsk........",
        "...kk..kwlsk..kk....",
        "..kwskklwlsskkwsk...",
        ".kwllsllllllwlsssk..",
        "..klllwkkkkklsssk...",
        "...klwkk...kklsk....",
        ".kkkwlk.....kllkkk..",
        "kwwwlk.......kkyksk.",
        "kwlllk.......kyoksk.",
        "klsslk......kyokssk.",
        ".kkkllk....kyokkkk..",
        "...kllkk..kyoksk....",
        "..kwllsskkyokslsk...",
        ".kwllssskrrksllssk..",
        "..klskkkrrrkkkssk...",
        "...kk..krrkk..kk....",
        ".......kkksk........",
        ".......kkkkk........",
        "....................",
    ),
    "Help & Guide": (
        "....kkkkkkkkkkk.....",
        "...kwllllllllllk....",
        "..kwkkkkkkkkkkkkk...",
        ".kwkppppppppppppk...",
        ".kpkpmMMMMMMMMMpk...",
        ".kpkpMMMMwwwMMMpk...",
        ".kpkpMMMwpppwMMpk...",
        ".kpkpMMMMMMMwMMpk...",
        ".kpkpMMMMMMwMMMpk...",
        ".kpkpMMMMMwMMMMpk...",
        ".kpkpMMMMMwMMMMpk...",
        ".kpkpMMMMMMMMMMpk...",
        ".kpkpMMMMMwMMMMpk...",
        ".kpkpMMMMMMMMMMpk...",
        ".kpkppppppppppppk...",
        ".kkkkkkkkkkkkkkkk...",
        ".kwllllllllllllsk...",
        ".kwwwwwwwwwwwwwsk...",
        "..kkkkkkkkkkkkkkk...",
        "....................",
    ),
    "Unlock DEV": (
        ".......kkkkk........",
        "......kwllssk.......",
        ".....kwlkkksdk......",
        ".....kwk...ksk......",
        ".....kwk...ksk......",
        ".....kwk...ksk......",
        ".....kwk...ksk......",
        ".....kwk...ksk......",
        "..kkkkkkkkkkkkkkkk..",
        "..kwwwwwwwwwwwwwnk..",
        "..kwyyyyyyyyyyyynk..",
        "..kwyyyyykkyyyyonk..",
        "..kwyyyykddkyyyonk..",
        "..kwyyyyykkyyyyonk..",
        "..kwyyyyykkyyyyonk..",
        "..kwyyyyykkyyyyonk..",
        "..kwoooooooooooonk..",
        "..kwyyyyyyyyyyyynk..",
        "..knnnnnnnnnnnnnnk..",
        "..kkkkkkkkkkkkkkkk..",
    ),
    "Lock DEV": (
        "...........kkkkk....",
        "..........kwllssk...",
        ".........kwlkkksdk..",
        ".........kwk...ksk..",
        ".........kwk...ksk..",
        ".........kwk...ksk..",
        "...............ksk..",
        "...............ksk..",
        "..kkkkkkkkkkkkkkkk..",
        "..kwwwwwwwwwwwwwnk..",
        "..kwyyyyyyyyyyyynk..",
        "..kwyyyyykkyyyyonk..",
        "..kwyyyykddkyyyonk..",
        "..kwyyyyykkyyyyonk..",
        "..kwyyyyykkyyyyonk..",
        "..kwyyyyykkyyyyonk..",
        "..kwoooooooooooonk..",
        "..kwyyyyyyyyyyyynk..",
        "..knnnnnnnnnnnnnnk..",
        "..kkkkkkkkkkkkkkkk..",
    ),
}


def navigation_icon(master, name, size):
    # Nearest-neighbour scaling keeps the edges crisp. The transparent
    # right margin separates the icon from the caption in compound mode.
    rows = NAV_PIXELS[name]
    image = tk.PhotoImage(master=master, width=size + round(size / 4), height=size)
    for y, row in enumerate(rows):
        for x, pixel in enumerate(row):
            if pixel != ".":
                image.put(ICON_PALETTE[pixel], to=(x * size // 20, y * size // 20,
                                                   (x + 1) * size // 20, (y + 1) * size // 20))
    return image


def navigation_text(label, count=None):
    caption = tr(label)
    if count:
        caption += f" ({count})"
    return caption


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
        coverage.append(f"{snapshot.unverified_codex:,} same-name legacy Codex sessions excluded.")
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
    module = __package__.rsplit(".", 1)[0] + ".infrastructure.eidos_desktop_actions"
    command = [sys.executable, "-E", "-s", "-B", "-X", "utf8", "-m",
               module, "--workspace", str(root), action, target, signature]
    try:
        # Never import the selected repository's Python as the update runner.
        job = subprocess.run(command, cwd=installation_root(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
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


def enable_opaque_window_buffer(window):
    """Use Tk's Windows layered backing surface at full opacity.

    Call while the main window is withdrawn, before the first deiconify.
    Tk retains the layered window style when opacity returns to 1.0.
    Windows can then move the composed surface instead of repainting children.
    Do not change global Windows settings or the other EIDOS windows.
    """
    if sys.platform == "win32":
        window.attributes("-alpha", 0.99)
        window.attributes("-alpha", 1.0)


def configure_if_changed(widget, option, value):
    # Reconfiguring an unchanged ttk option still schedules geometry/redraw work.
    if str(widget.cget(option)) != str(value):
        widget.configure(**{option: value})


class DesktopWindow:
    def __init__(self, window, root, *, host_root=None, native_workspace=None):
        self.window = window
        self.root = root
        self.host_root = root if host_root is None else host_root
        self.native_workspace = (self.root == self.host_root if native_workspace is None
                                 else native_workspace)
        self.next_project = None
        self.uninstall_requested = False
        self.product_update_requested = False
        self.dev_access = DeveloperAccess()
        self.portable_raw = None
        self.catalog = {}
        self.inbox_dev_active = False
        self.runs = {}
        self.storage = None
        self.server = DesktopServer(self.root, host_root=self.host_root, native_workspace=self.native_workspace)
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
        ttk.Button(heading, text=tr("Hide to tray"), command=self.hide_to_tray).pack(side="right")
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

        footer = ttk.Frame(window, padding=(SPACE_6, SPACE_3))
        footer.pack(side="bottom", fill="x")
        status_group = ttk.Frame(footer)
        info_group = ttk.Frame(footer)
        status_group.pack(side="left")
        info_group.pack(side="right")
        self.server_status = ttk.Label(status_group, text=tr("Server stopped"), style="Muted.TLabel")
        self.server_status.pack(side="left")
        ttk.Separator(status_group, orient="vertical").pack(side="left", fill="y", padx=SPACE_3)
        self.chrome_status = ttk.Label(status_group, text=tr("Chrome: check settings"), style="Muted.TLabel")
        self.chrome_status.pack(side="left")
        self.chrome_identity = None
        self.chrome_registration = "unknown"
        ttk.Label(info_group, text=tr("Engine {version}", version=engine.ENGINE_VERSION),
                  style="Muted.TLabel").pack(side="right")
        if not developer_build():
            ttk.Label(info_group, text=tr("User edition"), style="Muted.TLabel").pack(side="right", padx=SPACE_2)
        ttk.Label(info_group, text=tr("Confirm before writing"),
                  style="Muted.TLabel").pack(side="right", padx=SPACE_3)

        footer_mode = None

        def fit_footer(_event=None):
            nonlocal footer_mode
            available = footer.winfo_width() - 2 * SPACE_6
            required = status_group.winfo_reqwidth() + info_group.winfo_reqwidth()
            stacked = available < required
            if stacked == footer_mode:
                return
            footer_mode = stacked
            status_group.pack_forget()
            info_group.pack_forget()
            if stacked:
                status_group.pack(side="top", anchor="w")
                info_group.pack(side="top", anchor="e", pady=(SPACE_2, 0))
            else:
                status_group.pack(side="left")
                info_group.pack(side="right")

        for widget in (footer, status_group, info_group, self.server_status, self.chrome_status):
            widget.bind("<Configure>", fit_footer, add="+")
        ttk.Separator(window).pack(side="bottom", fill="x")

        shell = ttk.Frame(window)
        shell.pack(expand=True, fill="both")
        sidebar = ttk.Frame(shell, style="Side.TFrame", padding=(SPACE_3, SPACE_3))
        sidebar.pack(side="left", fill="y")
        ttk.Separator(shell, orient="vertical").pack(side="left", fill="y")

        main = ttk.Frame(shell, padding=SPACE_3)
        main.pack(side="left", expand=True, fill="both")
        self.page_title = ttk.Label(main, text=tr("Analytics"), style="Page.TLabel")
        self.page_title.pack(anchor="w", padx=SPACE_1, pady=(0, SPACE_1))
        self.tabs = ttk.Notebook(main, style="Classic.TNotebook")
        self.tabs.pack(expand=True, fill="both")
        self.analytics_tab, filters, self.analytics_view = self.add_tab("Analytics", panels=True)
        self.context_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.context_tab, text=tr("Context"))
        self.context = WorkspaceContext(window, self.context_tab, self.root, self.clear_review)
        self.package_tab, packages, self.package_view = self.add_tab("Packages")
        self.history_tab, history, self.history_view = self.add_tab("Update history")
        self.model_tab, model_controls, self.model_view = self.add_tab("Model advice", panels=True)
        self.settings_tab = ttk.Frame(self.tabs, padding=SPACE_3)
        self.tabs.add(self.settings_tab, text=tr("Settings"))
        self.guide_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.guide_tab, text=tr("Help & Guide"))
        self.nav_buttons = {}
        # One column keeps project, Work, Analysis and System on the same axis.
        # The complete column scrolls on short/high-DPI windows.
        scale = float(window.tk.call("tk", "scaling")) / (4 / 3)
        icon_size = max(20, round(20 * scale))
        self.nav_icons = {name: navigation_icon(window, name, icon_size) for name in NAV_PIXELS}
        nav_canvas = tk.Canvas(sidebar, background=BACKGROUND, highlightthickness=0,
                               width=round(180 * scale), height=1, takefocus=False)
        nav_canvas.pack(side="left", fill="both", expand=True)
        nav_scroll = ttk.Scrollbar(sidebar, orient="vertical", command=nav_canvas.yview)
        auto_scrollbar(nav_canvas, nav_scroll)
        nav_body = ttk.Frame(nav_canvas, style="Side.TFrame")
        nav_item = nav_canvas.create_window(0, 0, window=nav_body, anchor="nw")
        self.nav_viewport = nav_canvas

        def nav_wheel(event):
            nav_canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")
            return "break"

        def reveal_nav_button(event):
            top = event.widget.winfo_rooty() - nav_body.winfo_rooty()
            bottom = top + event.widget.winfo_height()
            visible_top = nav_canvas.canvasy(0)
            height = nav_canvas.winfo_height()
            if top < visible_top or bottom > visible_top + height:
                target = top - SPACE_2 if top < visible_top else bottom - height + SPACE_2
                nav_canvas.yview_moveto(max(0, target) / max(1, nav_body.winfo_height()))

        def fit_nav_body(_event=None):
            nav_canvas.configure(scrollregion=nav_canvas.bbox("all"))
            width = max(round(180 * scale), nav_body.winfo_reqwidth())
            if int(nav_canvas.cget("width")) != width:
                nav_canvas.configure(width=width)

        nav_body.bind("<Configure>", fit_nav_body)
        nav_canvas.bind("<Configure>", lambda event: nav_canvas.itemconfigure(nav_item, width=event.width))
        nav_canvas.bind("<MouseWheel>", nav_wheel)
        nav_body.bind("<MouseWheel>", nav_wheel)
        workspace = ttk.Frame(nav_body, style="Side.TFrame", padding=(10, 8), relief="sunken")
        workspace.pack(fill="x", pady=(0, 16))
        ttk.Label(workspace, text=tr("WORKSPACE"), style="SideSection.TLabel").pack(anchor="w")
        ttk.Label(workspace, text=root.name, style="Side.TLabel", wraplength=round(154 * scale),
                  font=("Segoe UI", 11, "bold")).pack(anchor="w")
        workspace_mode = tr("Legacy package mode") if self.native_workspace else tr("Workspace package mode")
        ttk.Label(workspace, text=workspace_mode, style="SideMuted.TLabel", wraplength=round(154 * scale)).pack(anchor="w")
        switch = ttk.Button(workspace, text=tr("Switch project"), command=self.switch_project)
        switch.pack(fill="x", pady=(8, 0))
        for widget in (workspace, *workspace.winfo_children()):
            widget.bind("<MouseWheel>", nav_wheel)
        switch.bind("<FocusIn>", reveal_nav_button, add="+")

        # Reserve the same left-aligned icon column for every sidebar action.
        for title, entries in (
            ("WORK", (("Context", self.context_tab), ("Packages", self.package_tab),
                      ("Update history", self.history_tab))),
            ("ANALYSIS", (("Analytics", self.analytics_tab), ("Model advice", self.model_tab))),
            ("SYSTEM", (("Settings", self.settings_tab), ("Help & Guide", self.guide_tab))),
        ):
            label = ttk.Label(nav_body, text=tr(title), style="SideSection.TLabel")
            label.pack(fill="x", pady=(0 if title == "WORK" else 10, 6))
            label.bind("<MouseWheel>", nav_wheel)
            for name, tab in entries:
                self.add_navigation(nav_body, name, tab)
                button = self.nav_buttons[str(tab)][0]
                button.bind("<MouseWheel>", nav_wheel)
                button.bind("<FocusIn>", reveal_nav_button, add="+")
        if developer_build():
            self.dev_button = ttk.Button(nav_body, text=tr("Unlock DEV"), image=self.nav_icons["Unlock DEV"],
                                         compound="left", style="Icon.Nav.TButton", command=self.toggle_dev,
                                         width=-WIDE_BUTTON_MIN)
            self.dev_button.pack(fill="x")
            self.dev_button.bind("<MouseWheel>", nav_wheel)
            self.dev_button.bind("<FocusIn>", reveal_nav_button, add="+")

        from .eidos_guide import GuideView
        self.guide = GuideView(self.guide_tab, {
            "context": (tr("Context"), self.context_tab),
            "packages": (tr("Packages"), self.package_tab),
            "history": (tr("Update history"), self.history_tab),
            "analytics": (tr("Analytics"), self.analytics_tab),
            "models": (tr("Model advice"), self.model_tab),
            "settings": (tr("Settings"), self.settings_tab),
        }, self.tabs.select)

        settings_canvas = tk.Canvas(self.settings_tab, background=BACKGROUND, highlightthickness=0)
        settings_canvas.pack(side="left", fill="both", expand=True)
        settings_scroll = ttk.Scrollbar(self.settings_tab, orient="vertical", command=settings_canvas.yview)
        auto_scrollbar(settings_canvas, settings_scroll)
        service = ttk.Frame(settings_canvas, padding=SPACE_2)
        service_item = settings_canvas.create_window(0, 0, window=service, anchor="nw")
        service.bind("<Configure>", lambda _: settings_canvas.configure(scrollregion=settings_canvas.bbox("all")))
        settings_canvas.bind("<Configure>", lambda event: settings_canvas.itemconfigure(service_item, width=event.width))
        settings_canvas.bind("<MouseWheel>", lambda event: settings_canvas.yview_scroll(-int(event.delta / 120), "units"))
        service_header = ttk.Frame(service)
        service_header.pack(fill="x")
        ttk.Label(service_header, text=tr("Local server"), style="Section.TLabel").pack(side="left")
        ttk.Button(service_header, text=tr("Setup Wizard"), command=self.open_setup).pack(side="right")
        from .eidos_desktop import can_request_uninstall
        if can_request_uninstall():
            ttk.Button(service_header, text=tr("Uninstall EIDOS"), style="Danger.TButton", command=self.request_uninstall).pack(side="right", padx=(0, SPACE_2))
        ttk.Label(service, text=f"127.0.0.1:{PORT}", style="Muted.TLabel").pack(anchor="w", pady=SPACE_1)
        self.server_button = ttk.Button(service, text=tr("Start server"), command=self.toggle_server,
                                        width=-WIDE_BUTTON_MIN)
        self.server_button.pack(anchor="w", pady=4)
        ttk.Separator(service).pack(fill="x", pady=12)
        ttk.Label(service, text=tr("Chrome connection"), style="Section.TLabel").pack(anchor="w")
        chrome_state = "normal"
        chrome_actions = ttk.Frame(service)
        chrome_actions.pack(fill="x", pady=SPACE_2)
        ttk.Button(chrome_actions, text=tr("Pair Chrome"), command=self.pair_chrome,
                   state=chrome_state, width=-WIDE_BUTTON_MIN).pack(side="left", padx=(0, SPACE_2))
        ttk.Button(chrome_actions, text=tr("Unpair Chrome"), command=self.unpair_chrome,
                   state=chrome_state, width=-WIDE_BUTTON_MIN).pack(side="left")
        ttk.Label(service, text=tr("Pairing registers a local host; it does not confirm an active browser connection."),
                  style="Muted.TLabel", wraplength=480).pack(anchor="w", pady=SPACE_2)
        ttk.Separator(service).pack(fill="x", pady=SPACE_3)
        ttk.Label(service, text=tr("Workspace and storage"), style="Section.TLabel").pack(anchor="w")
        try:
            storage_path = str(engine.local_storage(self.root))
        except engine.READ_ERRORS:
            storage_path = tr("Unavailable")
        for label, value in ((tr("Active repository"), str(self.root)),
                             (tr("Local EIDOS data"), storage_path)):
            ttk.Label(service, text=label).pack(anchor="w", pady=(SPACE_2, 0))
            ttk.Label(service, text=value, style="Muted.TLabel", wraplength=480).pack(anchor="w")
        language_row = ttk.Frame(service)
        language_row.pack(fill="x", pady=SPACE_2)
        ttk.Label(language_row, text=tr("Interface language")).pack(side="left")
        selected_language = tk.StringVar(value=LANGUAGES[language()])
        ttk.Combobox(language_row, state="readonly", values=tuple(LANGUAGES.values()),
                     textvariable=selected_language, width=12).pack(side="left", padx=SPACE_2)
        def save_choice():
            try:
                save_language(next(code for code, label in LANGUAGES.items() if label == selected_language.get()))
            except (OSError, ValueError) as error:
                messagebox.showerror(tr("Interface language"), str(error), parent=self.window)
                return
            messagebox.showinfo(tr("Interface language"), tr("Restart EIDOS to apply the selected language."),
                                parent=self.window)
        ttk.Button(language_row, text=tr("Save language"), command=save_choice).pack(side="left")
        self.scope_keys = {tr(key): key for key in models.SCOPES}
        self.model_scope = tk.StringVar(value=tr(models.SCOPES[0]))
        scope = ttk.Combobox(model_controls, state="readonly", values=tuple(self.scope_keys),
                             textvariable=self.model_scope, width=34)
        scope.pack(side="left", padx=(0, 8))
        scope.bind("<<ComboboxSelected>>", self.refresh_model_advice)
        ttk.Button(model_controls, text=tr("Refresh"), command=self.refresh_model_advice).pack(side="right")

        today = date.today()
        self.period_keys = {tr(key): key for key in PERIODS}
        self.period = tk.StringVar(value=tr("7 days"))
        self.first = tk.StringVar(value=(today - timedelta(days=6)).isoformat())
        self.last = tk.StringVar(value=today.isoformat())
        period = ttk.Combobox(filters, state="readonly", values=tuple(self.period_keys), textvariable=self.period, width=11)
        period.pack(side="left")
        period.bind("<<ComboboxSelected>>", self.period_changed)
        ttk.Button(filters, text=tr("Refresh"), command=self.refresh_analytics).pack(side="right")
        self.custom = ttk.Frame(self.analytics_tab, padding=(SPACE_3, 0, SPACE_3, SPACE_2))
        for label, value in (("From", self.first), ("Through", self.last)):
            ttk.Label(self.custom, text=tr(label)).pack(side="left", padx=(0, 6))
            entry = ttk.Entry(self.custom, textvariable=value, width=12)
            entry.pack(side="left", padx=(0, 10))
            entry.bind("<Return>", self.refresh_analytics)
        ttk.Label(self.custom, text="YYYY-MM-DD", style="Muted.TLabel").pack(side="left")
        self.filters = filters

        ttk.Button(packages, text=tr("Open file…"), command=self.open_package).pack(side="left", padx=(0, SPACE_2))
        ttk.Button(packages, text=tr("Paste JSON draft"), command=self.paste_draft).pack(side="left")
        ttk.Button(packages, text=tr("Refresh"), style="Utility.TButton", command=self.refresh_packages).pack(side="right")
        self.folder_menu = tk.Menu(packages, tearoff=False)
        folders = ttk.Menubutton(packages, text=tr("Folders"), menu=self.folder_menu)
        folders.pack(side="right", padx=SPACE_2)
        self.folder_menu.configure(postcommand=self.populate_folder_menu)
        ttk.Button(packages, text=tr("Examples"), style="Utility.TButton", command=self.open_examples).pack(side="right")
        self.package_footer = ttk.Frame(self.package_tab, padding=(SPACE_3, SPACE_2))
        self.package_footer.pack(side="bottom", fill="x", before=self.package_view.master)
        self.product_recovery_button = None
        self.dev_options = None
        if developer_build():
            self.dev_options = ttk.Menubutton(self.package_footer, text=tr("DEV options"))
            self.dev_menu = tk.Menu(self.dev_options, tearoff=False)
            self.dev_options.configure(menu=self.dev_menu)
            self.dev_menu.add_command(label=tr("Recover product update"), command=self.recover_product)
            self.dev_options.pack(side="left")
            self.product_recovery_button = ttk.Button(self.package_footer, text=tr("Recovery required"),
                                                       style="Danger.TButton", command=self.recover_product)
        self.package = SelectionTable(self.package_tab, (
            ("name", tr("Package"), 220, True),
            ("type", tr("Type"), 115, False),
            ("location", tr("Location"), 125, True),
        ), self.check_package)
        self.package.pack(after=packages, fill="x", padx=SPACE_3, pady=(0, SPACE_2))
        details = ttk.Label(self.package_tab, text=tr("Package details"), style="Section.TLabel")
        details.pack(after=self.package, anchor="w", padx=SPACE_3, pady=(SPACE_1, SPACE_2))
        for tag, color in (("plus", SIGNAL), ("minus", "#FFA7A7"), ("range", HIGHLIGHT)):
            self.package_view.tag_configure(tag, foreground=color, font=("Consolas", 10))

        self.apply_button = ttk.Button(self.package_footer, text=tr("Install"), state="disabled",
                                       command=lambda: self.confirm_change("apply"))
        self.apply_button.pack(side="right", padx=(0, SPACE_2))
        self.preview_button = ttk.Button(self.package_footer, text=tr("Preview"), command=self.preview, state="disabled")
        self.preview_button.pack(side="right", padx=(0, 8))
        ttk.Button(history, text=tr("Refresh"), command=self.refresh_history,
                   width=-WIDE_BUTTON_MIN).pack(side="right")
        history_footer = ttk.Frame(self.history_tab, padding=(SPACE_3, SPACE_2))
        history_footer.pack(side="bottom", fill="x", before=self.history_view.master)
        self.rollback_button = ttk.Button(history_footer, text=tr("Roll back"), state="disabled", width=-WIDE_BUTTON_MIN,
                                          command=lambda: self.confirm_change("rollback"))
        self.rollback_button.pack(side="right", padx=(0, SPACE_2))
        self.rollback_preview_button = ttk.Button(
            history_footer, text=tr("Preview rollback"), command=lambda: self.preview("rollback"),
            width=-WIDE_BUTTON_MIN, state="disabled")
        self.rollback_preview_button.pack(side="right", padx=(0, SPACE_2))
        self.portable_preview_button = None
        if self.native_workspace:
            self.portable_preview_button = ttk.Button(
                history_footer, text=tr("Preview portable"), command=lambda: self.preview("portable_rollback"),
                width=-WIDE_BUTTON_MIN, state="disabled")
            self.portable_preview_button.pack(side="right", padx=(0, SPACE_2))
        for tag, color in (("plus", SIGNAL), ("minus", "#FFA7A7"), ("range", HIGHLIGHT)):
            self.history_view.tag_configure(tag, foreground=color, font=("Consolas", 10))
        self.run = SelectionTable(self.history_tab, (
            ("date", tr("Started (UTC)"), 155, False),
            ("update", tr("Update"), 145, True),
            ("state", tr("State"), 105, False),
            ("files", tr("Files"), 55, False),
        ), self.show_run)
        self.run.pack(after=history, fill="x", padx=SPACE_3, pady=(0, SPACE_2))
        self.loaders = {
            str(self.analytics_tab): self.refresh_analytics,
            str(self.package_tab): self.refresh_packages,
            str(self.history_tab): self.refresh_history,
            str(self.model_tab): self.refresh_model_advice,
        }
        self.tabs.bind("<<NotebookTabChanged>>", self.tab_changed)
        self.tab_changed(None)
        self.refresh_chrome_registration()
        if developer_build():
            self.refresh_dev_access()
        else:
            self.sync_inbox_access()
        # Populate the badge once at startup, even when Analytics opens first.
        if self.tabs.select() != str(self.package_tab):
            self.refresh_packages()

    def add_navigation(self, sidebar, label, tab):
        button = ttk.Button(sidebar, text=navigation_text(label), image=self.nav_icons[label], compound="left",
                            style="Icon.Nav.TButton", width=-WIDE_BUTTON_MIN, command=lambda: self.tabs.select(tab))
        button.pack(fill="x", pady=(0, 6))
        self.nav_buttons[str(tab)] = (button, label)

    def paste_draft(self):
        if self.busy or self.closing:
            return
        self.clear_review()
        if self.context.snapshot is None:
            write_report(self.package_view, [(tr('Export context first'),
                         [tr('Open Context, choose source files and export the ZIP.')])])
            return
        try:
            draft = self.window.clipboard_get().encode("utf-8")
            if draft.startswith(b"```"):
                raise ValueError(tr('Copy the JSON object without code fences.'))
            raw = portable.build(self.root, self.context.export_provider, draft, self.context.snapshot)
            status, rows = portable.review(self.root, raw)
            status, lines = engine.preview_lines(status, rows)
        except (ValueError, OSError, RuntimeError, tk.TclError) as error:
            write_report(self.package_view, [(tr('Draft rejected'), [str(error)])])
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

    def refresh_dev_access(self):
        self.sync_dev_controls()
        self.window.after(1000, self.refresh_dev_access)

    def sync_dev_controls(self):
        active = self.dev_access.active()
        name = "Lock DEV" if active else "Unlock DEV"
        if (str(self.dev_button.cget("text")) != tr(name) or
                str(self.dev_button.cget("image")[0]) != str(self.nav_icons[name])):
            self.dev_button.configure(text=tr(name), image=self.nav_icons[name])
        if self.reviewed and self.reviewed[0] == "product_apply" and not active:
            self.clear_review()
        self.sync_inbox_access(active)

    def toggle_dev(self):
        if self.busy or self.closing:
            return
        if self.dev_access.active():
            try:
                self.dev_access.lock()
            except (OSError, ValueError):
                messagebox.showerror(tr("Developer access"),
                    tr("DEV locked in this window, but the saved session could not be revoked."), parent=self.window)
            self.clear_review()
        else:
            try:
                if not self.dev_access.configured():
                    if not messagebox.askyesno(tr("Developer access"), tr("Create a local DEV passphrase? This is separate from your Windows and THE AION accounts."), parent=self.window):
                        return
                    password = simpledialog.askstring(tr("Developer access"), tr("Create DEV passphrase (12-256 characters)"), show="*", parent=self.window)
                    if password is None:
                        return
                    confirm = simpledialog.askstring(tr("Developer access"), tr("Repeat DEV passphrase"), show="*", parent=self.window)
                    if confirm is None:
                        return
                    self.dev_access.enroll(password, confirm)
                else:
                    password = simpledialog.askstring(tr("Developer access"), tr("Enter DEV passphrase"), show="*", parent=self.window)
                    if password is None:
                        return
                self.dev_access.unlock(password)
                if messagebox.askyesno(tr("Developer access"),
                        tr("Remember this DEV session after restart for the remaining 30 minutes?"),
                        default="no", parent=self.window):
                    try:
                        self.dev_access.remember()
                    except (OSError, ValueError, TypeError):
                        messagebox.showwarning(tr("Developer access"),
                            tr("Could not save DEV session. Access remains active in this window only."), parent=self.window)
            except (OSError, ValueError, TypeError) as error:
                messagebox.showerror(tr("Developer access"), tr(str(error)), parent=self.window)
        self.sync_dev_controls()

    def sync_inbox_access(self, active=None):
        if active is None:
            active = self.dev_access.active()
        options = getattr(self, "dev_options", None)
        if options is None:
            return
        ready = active and not self.busy and not self.closing and product_update.pending_product_present(self.host_root)
        if active and not options.winfo_manager():
            options.pack(side="left")
        elif not active and options.winfo_manager():
            options.pack_forget()
        state = "normal" if ready else "disabled"
        if self.dev_menu.entrycget(0, "state") != state:
            self.dev_menu.entryconfigure(0, state=state)
        recovery = self.product_recovery_button
        if ready and not recovery.winfo_manager():
            recovery.pack(side="left", padx=SPACE_2)
        elif not ready and recovery.winfo_manager():
            recovery.pack_forget()
        if active != self.inbox_dev_active and not self.busy and not self.closing:
            self.inbox_dev_active = active
            # Refresh visible counts and remove DEV entries immediately on lock.
            self.refresh_packages()

    def refresh_chrome_registration(self):
        from ..infrastructure.eidos_setup import registration_status
        try:
            self.chrome_registration, self.chrome_identity = registration_status(
                chrome_host.manifest_path(self.host_root), chrome_host.registered_value())
        except (OSError, ValueError):
            self.chrome_registration, self.chrome_identity = "unknown", None
        self.update_chrome_status()

    def update_chrome_status(self):
        # Registration is not a live connection. A report is an observation only.
        state = self.chrome_registration
        observed = state == "registered" and self.chrome_identity and self.server is not None and (
            self.server.reported_chrome_version(self.chrome_identity))
        text = ("Chrome: report received" if observed else
                "Chrome: awaiting report" if state == "registered" else
                "Chrome: not paired" if state == "missing" else "Chrome: check settings")
        configure_if_changed(self.chrome_status, "text", tr(text))
        configure_if_changed(self.chrome_status, "style", "StatusReady.TLabel" if observed else "Muted.TLabel")

    def toggle_server(self):
        if self.server is None:
            return
        if self.server.running():
            self.server.stop()
            self.server_button.configure(state="disabled")
            self.server_status.configure(text=tr("Stopping server..."), style="Muted.TLabel")
            self.update_chrome_status()
            return
        try:
            self.server.start()
        except (OSError, ValueError, RuntimeError) as error:
            messagebox.showerror(tr("EIDOS server"), str(error), parent=self.window)
            return
        self.server_status.configure(text=tr("Server ready"), style="StatusReady.TLabel")
        self.refresh_chrome_registration()
        self.server_button.configure(text=tr("Stop server"))
        self.window.after(200, self.check_server)

    def check_server(self):
        if self.server is None:
            return
        if self.server.running():
            self.update_chrome_status()
            self.window.after(200, self.check_server)
        elif self.closing:
            self.window.destroy()
        else:
            self.server_button.configure(text=tr("Start server"), state="normal")
            self.server_status.configure(text=tr("Server stopped"), style="Muted.TLabel")
            self.update_chrome_status()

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
        messagebox.showerror("EIDOS ENGINE", tr("Windows notification area unavailable."), parent=self.window)

    def restore_window(self):
        if self.tray:
            self.tray.remove()
        if not self.closing:
            self.window.deiconify()
            self.window.lift()
            self.window.focus_set()

    def close(self):
        if self.busy or self.closing:
            return
        save_main_window_state(self.window, self.server is not None and self.server.running())
        if self.tray:
            self.tray.remove()
        if self.server is not None and self.server.running():
            self.closing = True
            self.server.stop()
            self.server_button.configure(state="disabled")
            self.server_status.configure(text=tr("Stopping server..."), style="Muted.TLabel")
        else:
            self.window.destroy()

    def request_uninstall(self):
        from .eidos_desktop import can_request_uninstall
        if self.busy or self.closing or not can_request_uninstall():
            return
        if product_update.pending_product_present(self.host_root):
            messagebox.showerror(tr("Uninstall EIDOS"), tr("Recover the unfinished product update before uninstalling EIDOS."), parent=self.window)
            return
        if not messagebox.askyesno(tr("Uninstall EIDOS"),
                tr("Close EIDOS and open the Windows uninstall confirmation? Projects, local data and browser settings will remain untouched."),
                default="no", parent=self.window):
            return
        if developer_build():
            try:
                self.dev_access.lock()
            except (OSError, ValueError):
                messagebox.showerror(tr("Developer access"),
                    tr("DEV locked in this window, but the saved session could not be revoked."), parent=self.window)
                return
        self.uninstall_requested = True
        self.window.attributes("-disabled", True)
        self.close()

    def open_setup(self):
        if not self.busy and not self.closing:
            from .eidos_setup_wizard import SetupWizard
            SetupWizard(self.window, self.host_root, desktop=self)
            self.refresh_chrome_registration()

    def pair_chrome(self):
        from .eidos_desktop import managed_launcher
        if managed_launcher() is not None:
            self.open_setup()
            return
        identity = simpledialog.askstring("Pair Chrome", "EIDOS extension ID from chrome://extensions",
                                          parent=self.window)
        if identity is None:
            return
        try:
            chrome_host.register(self.host_root, identity.strip())
        except (OSError, ValueError) as error:
            messagebox.showerror("Pair Chrome", str(error), parent=self.window)
            return
        self.refresh_chrome_registration()
        messagebox.showinfo("Pair Chrome", tr("Open EIDOS in Chrome while the server is running."), parent=self.window)

    def unpair_chrome(self):
        try:
            chrome_host.unregister(self.host_root)
        except (OSError, ValueError) as error:
            messagebox.showerror("Unpair Chrome", str(error), parent=self.window)
            return
        self.refresh_chrome_registration()
        messagebox.showinfo("Unpair Chrome", tr("The local Chrome registration was removed."), parent=self.window)

    def add_tab(self, label, *, panels=False):
        tab = ttk.Frame(self.tabs)
        self.tabs.add(tab, text=tr(label))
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
        view.pack(side="left", expand=True, fill="both")
        auto_scrollbar(view, scroll)
        return tab, controls, view

    def tab_changed(self, _event):
        self.clear_review()
        selected = self.tabs.select()
        for key, (button, label) in self.nav_buttons.items():
            configure_if_changed(button, "style", "Icon.NavSelected.TButton" if key == selected else "Icon.Nav.TButton")
            if key == selected:
                self.page_title.configure(text=tr(label))
        loader = self.loaders.get(selected)
        if loader is not None:
            loader()

    def period_changed(self, _event):
        if self.period_keys[self.period.get()] == "Custom":
            self.custom.pack(after=self.filters, fill="x")
        else:
            self.custom.pack_forget()
        self.refresh_analytics()

    def refresh_analytics(self, _event=None):
        try:
            first, last = date_range(self.period_keys[self.period.get()], self.first.get(), self.last.get(), date.today())
        except ValueError:
            self.analytics_view.message(tr("Choose a valid date range"), [tr("Use YYYY-MM-DD. Both dates are included.")])
            return
        try:
            snapshot = historical.read_dashboard(self.root, first, last, include_codex=True)
        except analytics.READ_ERRORS:
            self.analytics_view.message(tr("Analytics unavailable"), [tr("Check the local SQLite database.")])
            return
        self.analytics_view.analytics(snapshot, self.root.name, first, last,
                                      include_codex=True)

    def refresh_model_advice(self, _event=None):
        try:
            results, excluded, available = models.read_history(self.root)
        except analytics.READ_ERRORS:
            results, excluded, available = {}, 0, False
        scope = self.scope_keys[self.model_scope.get()]
        self.model_view.model_advice(self.root.name, models.recommend(scope, results),
                                     models.report(scope, results, excluded, available),
                                     results, excluded, available)

    def populate_folder_menu(self):
        menu = self.folder_menu
        menu.delete(0, "end")
        menu.add_command(label=tr("Project package folder"), command=self.open_inbox)
        if self.dev_access.active():
            menu.add_command(label=tr("DEV package folder"), command=lambda: self.open_inbox(product=True))
        menu.add_separator()
        menu.add_command(label=tr("Update archive"), command=lambda: self.open_saved_folder("archive"))
        menu.add_command(label=tr("Backups"), command=lambda: self.open_saved_folder("backups"))

    def open_saved_folder(self, kind):
        if self.busy or self.closing:
            return
        try:
            path = (self.root / "archive" / "eidos-updates" if kind == "archive"
                    else engine.local_storage(self.root) / "update-backups")
            if not path.is_dir():
                messagebox.showinfo(tr("Folders"), tr("No saved files yet."), parent=self.window)
                return
            os.startfile(str(path))
        except engine.READ_ERRORS as error:
            messagebox.showerror(tr("Package folder unavailable"), str(error), parent=self.window)

    def open_inbox(self, *, product=False):
        if self.busy or self.closing:
            return
        try:
            if product:
                self.dev_access.require()
            folder = engine.prepare_inbox(self.root, product=product)
            os.startfile(str(folder))
        except engine.READ_ERRORS as error:
            messagebox.showerror(tr("Package folder unavailable"), str(error), parent=self.window)

    def recover_product(self):
        if self.busy or self.closing:
            return
        title = tr("Recover product update")
        try:
            review = product_update.recovery_review(self.dev_access, self.host_root)
            if review is None:
                messagebox.showinfo(title, tr("No unfinished product update."), parent=self.window)
                return
            detail = tr(review["state"]) + "\n\n" + "\n".join(review["paths"])
            prompt = tr("The active installation is verified. Preserve these pending files in a recovery folder? No program files or project data will be changed.")
            if not messagebox.askyesno(title, detail + "\n\n" + prompt, default="no", icon="warning", parent=self.window):
                return
            self.clear_review()
            archive = product_update.quarantine_pending_product(self.dev_access, self.host_root, review["signature"])
            messagebox.showinfo(title, tr("Pending files preserved in: {path}. Review the original package again if needed.", path=archive), parent=self.window)
            self.refresh_packages()
        except (OSError, ValueError) as error:
            messagebox.showerror(title, tr(str(error)), parent=self.window)
        finally:
            self.sync_inbox_access()

    def open_examples(self):
        self.clear_review()
        self.guide.select_topic("examples")
        self.tabs.select(self.guide_tab)

    def open_package(self):
        from pathlib import Path

        filename = filedialog.askopenfilename(parent=self.window, title=tr("Open EIDOS package"),
                                               filetypes=[("EIDOS", "*.eidos.json")])
        if filename:
            if engine.is_example_package(self.root, Path(filename)):
                self.open_examples()
                return
            self.catalog[filename] = Path(filename)
            self.refresh_package_list()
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
            write_report(view, [(tr('Choose an item first'), [])])
            return
        if action == "apply":
            try:
                if engine.is_example_package(self.root, target):
                    self.open_examples()
                    return
                raw, _ = read_package_bytes(target)
                doc = decode_document(raw)
                if isinstance(doc, dict) and isinstance(doc.get("category"), str) and doc["category"] in product_update.CATEGORIES:
                    from .eidos_desktop import can_request_uninstall
                    if not can_request_uninstall():
                        raise PermissionError(tr("Managed DEV installation required."))
                    rows, signature, _, _, _ = product_update.review(self.dev_access, self.host_root, raw)
                    status, lines = engine.preview_lines("READY", rows)
                    self.write_preview(view, f"{tr('Product update')} | {status}", str(self.host_root), lines)
                    if status == "READY":
                        self.reviewed = ("product_apply", str(target), signature, len(rows))
                        self.sync_review_actions()
                    return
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
                    raise ValueError(tr('This project requires a workspace-bound package.'))
            except (ValueError, OSError, RuntimeError) as error:
                write_report(view, [(tr('Preview blocked'), [str(error)])])
                return
        if action == "portable_rollback" or (action == "rollback" and not self.native_workspace):
            try:
                rows, _, signature = portable.rollback_preview(self.root, target)
                status, lines = engine.preview_lines("READY", rows)
            except (ValueError, OSError, RuntimeError) as error:
                write_report(view, [(tr('Portable rollback blocked'), [str(error)])])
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
            write_report(view, [(tr('Preview blocked'), [str(error)])])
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
                       selected=package_selected, reviewed=kind in ("apply", "portable_apply", "product_apply"))
        review_actions(self.rollback_preview_button, self.rollback_button,
                       selected=run_selected, reviewed=kind in ("rollback", "portable_rollback"))
        if kind in ("rollback", "portable_rollback"):
            self.rollback_button.configure(style="Danger.TButton")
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
        if kind == "product_apply" and action == "apply":
            self.confirm_product(target, signature)
            return
        if kind not in (action, "portable_" + action):
            return
        if action == "apply":
            selected = self.catalog.get(self.package.get())
            is_draft = kind == "portable_apply" and target == str(self.root) and not self.package.get()
            matches = is_draft or (selected is not None and str(selected) == target)
        else:
            matches = self.runs.get(self.run.get(), {}).get("Run ID") == target
        if not matches:
            self.clear_review()
            return
        if not self.native_workspace and not kind.startswith("portable_"):
            return
        raw = self.portable_raw
        if kind == "portable_apply" and raw is None:
            self.clear_review()
            return
        self.clear_review()
        label = tr('Install update') if action == "apply" else tr('Roll back update')
        detail = (tr('EIDOS will back up files and archive the package.') if action == "apply"
                  else tr('This restores previous versions and removes files created by the update.'))
        if not messagebox.askyesno(label, tr('{label} in {root}?\n\n{target}\nFiles: {count}\n\n{detail}', label=label, root=self.root, target=target, count=count, detail=detail),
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

    def confirm_product(self, target, signature):
        selected = self.catalog.get(self.package.get())
        if selected is None or str(selected) != target:
            self.clear_review()
            return
        self.clear_review()
        try:
            self.dev_access.require()
        except (OSError, ValueError) as error:
            messagebox.showerror(tr("Product update"), tr(str(error)), parent=self.window)
            return
        if not messagebox.askyesno(tr("Product update"), tr("Prepare this product update and restart EIDOS after installation? The previous installation is retained. Chrome may require a reload."), parent=self.window, default="no"):
            return
        self.busy = True
        self.window.attributes("-disabled", True)
        self.window.configure(cursor="watch")
        result = Future()
        def prepare():
            try:
                raw, identity = read_package_bytes(selected)
                result.set_result(product_update.stage(self.dev_access, self.host_root, raw, signature,
                    workspace=self.root, source=selected, source_identity=identity))
            except Exception as error:
                result.set_exception(error)
        Thread(target=prepare).start()
        self.window.after(100, self.finish_product, result)

    def finish_product(self, result):
        if not result.done():
            self.window.after(100, self.finish_product, result)
            return
        self.busy = False
        self.window.configure(cursor="")
        self.window.attributes("-disabled", False)
        try:
            rollback = result.result()
        except Exception as error:
            messagebox.showerror(tr("Product update"), tr(str(error)), parent=self.window)
            return
        messagebox.showinfo(tr("Product update"), tr("Staged successfully. EIDOS will restart after installation. Rollback package: ") + str(rollback), parent=self.window)
        self.product_update_requested = True
        self.close()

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
        title = tr('Operation complete') if code == 0 else tr('Check the result in Update history')
        if code == 5:
            title = tr('Files applied · Check package archive')
        write_report(view, [(title, output.splitlines() or [tr('No report. Check Update history.')])])

    def refresh_package_list(self):
        rows = []
        for key, path in self.catalog.items():
            try:
                raw, _ = read_package_bytes(path)
                doc = decode_document(raw)
                category = doc.get("category") if isinstance(doc, dict) else None
                label = {"engine-update": "Engine update", "extension-update": "Extension update"}.get(
                    category, "Project update") if isinstance(category, str) else "Project update"
            except engine.READ_ERRORS:
                label = "Unavailable"
            location = ("DEV package folder" if key.startswith("product/") else
                        "Project package folder" if key.startswith("inbox/") else
                        "Project" if key == path.name else "External file")
            rows.append((key, (path.name, tr(label), tr(location))))
        self.package.replace(rows)
        button, _ = self.nav_buttons[str(self.package_tab)]
        configure_if_changed(button, "text", navigation_text("Packages", len(rows)))

    def refresh_packages(self):
        self.clear_review()
        selected = self.package.get()
        external = self.catalog.get(selected)
        self.catalog, unavailable, total = engine.inbox_catalog(self.root, include_product=self.dev_access.active())
        if self.native_workspace:
            legacy, missing, count = engine.package_catalog(self.root, include_examples=False)
            self.catalog.update(legacy)
            unavailable += missing
            total += count
        if selected and selected not in self.catalog and external is not None and external.is_absolute() and selected == str(external):
            if not engine.is_example_package(self.root, external):
                self.catalog[selected] = external
        self.refresh_package_list()
        if selected in self.catalog:
            self.check_package()
            return
        self.package.set("")
        self.sync_review_actions()
        notes = []
        if self.catalog:
            title = tr("Select a package")
            notes.append(tr("Preview changes before installing."))
        else:
            title = tr("No pending updates")
            notes.append(tr("Open a package or paste a JSON draft to begin."))
        if unavailable:
            notes.append(tr('Some package files or folders could not be read.'))
        write_report(self.package_view, [(title, notes)])

    def check_package(self, _event=None):
        self.clear_review()
        path = self.catalog.get(self.package.get())
        if path is None:
            return
        try:
            raw, _ = read_package_bytes(path)
            doc = decode_document(raw)
            if isinstance(doc, dict) and isinstance(doc.get("category"), str) and doc["category"] in product_update.CATEGORIES:
                self.dev_access.require()
                write_report(self.package_view, [(tr("Product update"), [tr("Preview changes before installing."), str(self.host_root)])])
                return
            if isinstance(doc, dict) and doc.get("kind") == portable.ENVELOPE:
                status, rows = portable.review(self.root, raw)
                write_report(self.package_view, [(f"Workspace package · {status}",
                             [tr('Provider: {provider}', provider=doc['provider']), tr('Files: {count}', count=len(rows)), tr("Preview before installing.")])]
                             + [(row.path, [row.details]) for row in rows])
                return
            if not self.native_workspace:
                raise ValueError(tr('This project requires a workspace-bound package.'))
            summary, rows = engine.package_check(self.root, path)
        except engine.READ_ERRORS as error:
            write_report(self.package_view, [(tr('Package unavailable'), [str(error)])])
            return
        header = f"{summary['Update']}  ·  {summary['Status']}"
        sections = [(header, [tr("Preview changes before installing."), tr('Files: {count}', count=len(rows)), f"Format {summary['Format']}  ·  Minimum engine {summary['Minimum engine']}"])]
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
            self.run.replace(())
            self.run.set("")
            self.sync_review_actions()
            write_report(self.history_view, [(tr('Update history unavailable'), [tr('Check the local EIDOS journal.')])])
            return
        self.runs = {row["Run ID"]: row for row in records[:engine.HISTORY_LIMIT]}
        self.run.replace((key, (row["Started UTC"], row["Update"], row["State"],
                                number(row.get("Files"))))
                         for key, row in self.runs.items())
        if selected in self.runs:
            self.show_run()
            return
        self.run.set("")
        self.sync_review_actions()
        notes = [tr('{available:,} of {total:,} runs available.', available=len(self.runs), total=len(records))]
        if skipped:
            notes.append(tr('{skipped} journals were unreadable or invalid.', skipped=skipped))
        write_report(self.history_view, [(tr("Select an update run"), notes)])

    def show_run(self, _event=None):
        self.clear_review()
        run = self.runs.get(self.run.get())
        if run is None:
            return
        if not self.native_workspace:
            write_report(self.history_view, [(run["Update"], [run["State"], run["Run ID"],
                         tr('Select Preview rollback to inspect the proposed restoration.')])])
            return
        try:
            rows, archive = engine.execution_details(self.root, self.storage, run["Run ID"])
        except engine.READ_ERRORS:
            write_report(self.history_view, [(run["Update"], [run["State"], run["Run ID"],
                         tr('Details unavailable. Preview rollback to inspect eligible changes.')])])
            return
        sections = [(run["Update"], [tr('Preview rollback before restoring files.'), f"{run['State']}  ·  {run['Kind']}  ·  Archive {archive}", run["Run ID"]])]
        for row in rows:
            sections.append((row["File"], [f"{row['Operation']}  ·  {row['Publication']}  ·  "
                                           f"Current {row['Current']}  ·  Backup {row['Backup']}"]))
        write_report(self.history_view, sections)


def resume_project():
    from ..infrastructure.eidos_project_registry import ProjectRegistry
    registry = ProjectRegistry()
    try:
        projects = registry.load()
        return registry.open(projects[0]) if projects else None
    except (OSError, ValueError, RuntimeError):
        return None


def show_window(root, *, standalone=False, force_setup=False, resume=False):
    from .eidos_projects_window import choose_project

    load_language()
    host_root = root.resolve()
    selected = resume_project() if standalone and resume else None
    from ..infrastructure.eidos_setup import setup_reviewed, auto_start_enabled
    setup_pending = force_setup or (standalone and not setup_reviewed(host_root))
    start_once = False
    while True:
        placement = load_main_window_state()
        if resume and selected is not None and placement:
            start_once = placement["server_running"]
        window = tk.Tk()
        window.withdraw()
        window._eidos_startup_placement = placement
        try:
            if setup_pending:
                from .eidos_setup_wizard import SetupWizard
                wizard = SetupWizard(window, host_root)
                start_once = wizard.start_after_selection
                setup_pending = False
            if selected is None:
                selected = choose_project(window, initial_project=None if standalone else host_root)
            if selected is None:
                return
            native_workspace = legacy_project(selected) if standalone else selected == host_root
            archive_messages = []
            if standalone:
                try:
                    archive_messages = product_update.finalize_deliveries(host_root, selected)
                except (OSError, ValueError) as error:
                    archive_messages = ["Product archive incomplete: " + str(error)]
            desktop = DesktopWindow(window, selected, host_root=host_root, native_workspace=native_workspace)
            restore_main_window_state(window, placement)
            enable_opaque_window_buffer(window)
            window.deiconify()
            window.update_idletasks()
            window._eidos_startup_placement = None
            install_move_limiter(window)
            if resume:
                resume = False
                desktop.tabs.select(desktop.package_tab)
                window.after_idle(lambda: write_report(desktop.package_view, [(tr("Product update"), [tr("Product update installed. Chrome may require a reload."), *archive_messages])]))
            elif archive_messages:
                window.after_idle(lambda: write_report(desktop.package_view, [(tr("Product update"), archive_messages)]))
            if start_once or auto_start_enabled(host_root):
                start_once = False
                def start_if_idle():
                    if not desktop.closing and not desktop.server.running():
                        desktop.toggle_server()
                window.after(100, start_if_idle)
            window.mainloop()
            selected = desktop.next_project
            if desktop.product_update_requested is True:
                return 33
            if desktop.uninstall_requested:
                from .eidos_desktop import UNINSTALL_EXIT
                return UNINSTALL_EXIT
            if selected is None:
                return
        finally:
            try:
                window.destroy()
            except tk.TclError:
                pass
