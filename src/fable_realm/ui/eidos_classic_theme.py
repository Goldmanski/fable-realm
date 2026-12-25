"""Shared EIDOS Classic styles for native Tk windows."""

import sys
import os
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import time
import ctypes
from ctypes import wintypes
import tkinter as tk
from tkinter import ttk

from ..infrastructure.eidos_runtime import installation_root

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
BRANDING_DIR = installation_root() / "eidos-branding"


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


# Window-position flags used only for the native title-bar move loop.
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010


class WindowPosition(ctypes.Structure):
    _fields_ = [("hwnd", wintypes.HWND), ("insert_after", wintypes.HWND),
                ("x", ctypes.c_int), ("y", ctypes.c_int),
                ("cx", ctypes.c_int), ("cy", ctypes.c_int), ("flags", wintypes.UINT)]


class MonitorInfo(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("monitor", wintypes.RECT),
                ("work", wintypes.RECT), ("flags", wintypes.DWORD),
                ("device", wintypes.WCHAR * 32)]


def drag_interval(refresh_hz):
    # Windows may report 0/1 for an unknown or driver-default frequency.
    # Only use the monitor's rate up to the interactively tested 120 Hz.
    if not isinstance(refresh_hz, int) or refresh_hz < 24:
        refresh_hz = 60
    return 1 / min(refresh_hz, 120)


def monitor_refresh_hz(hwnd):
    """Query the display nearest the HWND once at the beginning of a drag."""
    try:
        user = ctypes.WinDLL("user32", use_last_error=True)
        gdi = ctypes.WinDLL("gdi32", use_last_error=True)
        user.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
        user.MonitorFromWindow.restype = wintypes.HANDLE
        user.GetMonitorInfoW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MonitorInfo)]
        user.GetMonitorInfoW.restype = wintypes.BOOL
        gdi.CreateDCW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p]
        gdi.CreateDCW.restype = wintypes.HDC
        gdi.GetDeviceCaps.argtypes = [wintypes.HDC, ctypes.c_int]
        gdi.GetDeviceCaps.restype = ctypes.c_int
        gdi.DeleteDC.argtypes = [wintypes.HDC]
        gdi.DeleteDC.restype = wintypes.BOOL
        monitor = user.MonitorFromWindow(hwnd, 2)  # MONITOR_DEFAULTTONEAREST
        info = MonitorInfo()
        info.size = ctypes.sizeof(info)
        if not monitor or not user.GetMonitorInfoW(monitor, ctypes.byref(info)):
            return 60
        dc = gdi.CreateDCW("DISPLAY", info.device, None, None)
        if not dc:
            return 60
        try:
            return gdi.GetDeviceCaps(dc, 116)  # VREFRESH
        finally:
            gdi.DeleteDC(dc)
    except (OSError, AttributeError, ctypes.ArgumentError):
        return 60


class MoveCadence:
    """Coalesce intermediate mouse-driven moves, never resize or keyboard moves."""
    interval = 1 / 60

    def __init__(self):
        self.start = None
        self.last_rect = None
        self.last_commit = None
        self.pending = None
        self.moving = False

    def enter(self, rect):
        self.start = self.last_rect = rect
        self.last_commit = self.pending = None
        self.moving = False

    def cancel(self):
        self.start = self.pending = None
        self.moving = False

    def propose(self, position, now, mouse_down):
        moving, self.moving = self.moving, False
        if self.start is None or position.flags & SWP_NOMOVE:
            return False
        # Any native placement outside WM_MOVING (snap, cancellation, etc.)
        # supersedes the queued position. A resize is never throttled.
        if not moving or (not position.flags & SWP_NOSIZE and
                          (position.cx, position.cy) != self.start[2:]):
            self.pending = None
            return False
        if mouse_down and self.last_commit is not None and now - self.last_commit < self.interval:
            self.pending = (position.x, position.y)
            return True
        self.pending = None
        self.last_commit = now
        return False

    def finish(self, rect, cancelled=False):
        pending = self.pending
        valid = (not cancelled and rect is not None and self.start is not None and rect == self.last_rect
                 and rect[2:] == self.start[2:])
        self.cancel()
        return pending if valid else None


class NativeMoveLimiter:
    """Limit Windows drag positions at the native HWND, not the Tk event queue.

    Forward the ordinary Windows move/size loop intact. Suppress only the
    intermediate SetWindowPos move bit; preserve every other flag and message.
    Keep the final native placement (e.g. snap) if Windows supplies one.
    """
    def __init__(self, window):
        self.user = ctypes.WinDLL("user32", use_last_error=True)
        self.controls = ctypes.WinDLL("comctl32", use_last_error=True)
        self.user.GetParent.argtypes = [wintypes.HWND]
        self.user.GetParent.restype = wintypes.HWND
        self.user.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        self.user.GetWindowRect.restype = wintypes.BOOL
        self.user.GetAsyncKeyState.argtypes = [ctypes.c_int]
        self.user.GetAsyncKeyState.restype = ctypes.c_short
        self.user.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int,
                                          ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
        self.user.SetWindowPos.restype = wintypes.BOOL
        callback = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT,
                                     ctypes.c_size_t, ctypes.c_ssize_t, ctypes.c_size_t, ctypes.c_size_t)
        self.controls.SetWindowSubclass.argtypes = [wintypes.HWND, callback, ctypes.c_size_t, ctypes.c_size_t]
        self.controls.SetWindowSubclass.restype = wintypes.BOOL
        self.controls.RemoveWindowSubclass.argtypes = [wintypes.HWND, callback, ctypes.c_size_t]
        self.controls.RemoveWindowSubclass.restype = wintypes.BOOL
        self.controls.DefSubclassProc.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
        self.controls.DefSubclassProc.restype = ctypes.c_ssize_t
        child = window.winfo_id()
        if not isinstance(child, int) or not child:
            raise OSError("Native window handle unavailable.")
        self.hwnd = self.user.GetParent(child)
        self.cadence = MoveCadence()
        self.callback = callback(self.on_message)
        if not self.hwnd or not self.controls.SetWindowSubclass(self.hwnd, self.callback, 1, 0):
            raise OSError("Could not install Windows move limiter.")

    def rect(self, hwnd):
        rect = wintypes.RECT()
        if not self.user.GetWindowRect(hwnd, ctypes.byref(rect)):
            return None
        return (rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top)

    def pressed(self, key):
        return bool(self.user.GetAsyncKeyState(key) & 0x8000)

    def on_message(self, hwnd, message, wparam, lparam, _subclass_id, _ref):
        cadence = self.cadence
        # No Python/Tk geometry changes, disk IO, or sleeps inside the native loop.
        try:
            if message == 0x0231:  # WM_ENTERSIZEMOVE
                cadence.enter(self.rect(hwnd))
                cadence.interval = drag_interval(monitor_refresh_hz(hwnd))
            elif message == 0x0216 and cadence.start is not None:  # WM_MOVING
                cadence.moving = True
            elif message in (0x0214, 0x001F):  # WM_SIZING / WM_CANCELMODE
                cadence.cancel()
            elif message == 0x0046 and cadence.start is not None and lparam:  # WM_WINDOWPOSCHANGING
                position = ctypes.cast(lparam, ctypes.POINTER(WindowPosition)).contents
                if cadence.propose(position, time.perf_counter(), self.pressed(1)):
                    position.flags |= SWP_NOMOVE
            elif message == 0x0082:  # WM_NCDESTROY
                self.controls.RemoveWindowSubclass(hwnd, self.callback, 1)
                cadence.cancel()
        except Exception:
            # Never leave a stale movement request or interrupt native handling.
            cadence.cancel()
        result = self.controls.DefSubclassProc(hwnd, message, wparam, lparam)
        try:
            if message == 0x0047 and cadence.start is not None:  # WM_WINDOWPOSCHANGED
                cadence.last_rect = self.rect(hwnd)
            elif message == 0x0232:  # WM_EXITSIZEMOVE
                pending = cadence.finish(self.rect(hwnd), cancelled=self.pressed(0x1B))
                if pending is not None:
                    self.user.SetWindowPos(hwnd, None, *pending, 0, 0,
                                           SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE)
        except Exception:
            cadence.cancel()
        return result


def install_move_limiter(window):
    if sys.platform == "win32" and getattr(window, "_eidos_move_limiter", None) is None:
        # Keep the native callback alive until the HWND is destroyed.
        try:
            window._eidos_move_limiter = NativeMoveLimiter(window)
        except (OSError, AttributeError, tk.TclError):
            # If unavailable, retain the original Windows movement behavior.
            pass


def configure_window_motion(window):
    """Apply the shared move standard to an owned Tk window on its first map."""
    if sys.platform != "win32" or getattr(window, "_eidos_motion_bound", False):
        return
    window._eidos_motion_bound = True

    def mapped(event):
        if event.widget is window:
            install_move_limiter(window)

    window.bind("<Map>", mapped, add="+")
    if window.winfo_ismapped():
        install_move_limiter(window)


def monitor_work_area(x, y, window):
    """Use the nearest monitor's work area, including negative desktop coordinates."""
    if sys.platform == "win32":
        try:
            user = ctypes.WinDLL("user32", use_last_error=True)
            user.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]
            user.MonitorFromPoint.restype = wintypes.HANDLE
            user.GetMonitorInfoW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MonitorInfo)]
            user.GetMonitorInfoW.restype = wintypes.BOOL
            handle = user.MonitorFromPoint(wintypes.POINT(x, y), 2)
            info = MonitorInfo()
            info.size = ctypes.sizeof(info)
            if handle and user.GetMonitorInfoW(handle, ctypes.byref(info)):
                return (info.work.left, info.work.top, info.work.right, info.work.bottom)
        except (OSError, AttributeError, ctypes.ArgumentError):
            pass
    return (0, 0, window.winfo_screenwidth(), window.winfo_screenheight())


def clamp_window_position(x, y, width, height, work):
    left, top, right, bottom = work
    # Leave room for standard Windows borders and title bar.
    return (max(left, min(x, right - width - 16)),
            max(top, min(y, bottom - height - 40)))


def native_window_rectangle(window):
    """Read the actual outer Windows rectangle, not Tk's cached client position."""
    if sys.platform != "win32":
        return None
    try:
        child = window.winfo_id()
        if type(child) is not int or not child:
            return None
        user = ctypes.WinDLL("user32", use_last_error=True)
        user.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
        user.GetAncestor.restype = wintypes.HWND
        user.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user.GetWindowRect.restype = wintypes.BOOL
        hwnd = user.GetAncestor(child, 2)  # GA_ROOT: top-level wrapper
        rect = wintypes.RECT()
        if hwnd and user.GetWindowRect(hwnd, ctypes.byref(rect)):
            return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top
    except (OSError, AttributeError, ctypes.ArgumentError, tk.TclError):
        pass
    return None


def place_owned_window(window, parent, width, height):
    """Anchor a child before it maps, including the hidden startup owner."""
    if parent.winfo_viewable():
        # Windows knows where an HWND really is even after a native title-bar move.
        native = native_window_rectangle(parent)
        px, py = native[:2] if native else (parent.winfo_rootx(), parent.winfo_rooty())
        rect = (px, py, parent.winfo_width(), parent.winfo_height())
    else:
        saved = getattr(parent, "_eidos_startup_placement", None)
        if not isinstance(saved, dict):
            return  # First launch: retain the operating system default.
        rect = tuple(saved[key] for key in ("x", "y", "width", "height"))
    px, py, pw, ph = rect
    x, y = px + (pw - width) // 2, py + (ph - height) // 2
    work = monitor_work_area(px + pw // 2, py + ph // 2, window)
    x, y = clamp_window_position(x, y, width, height, work)
    window.geometry(f"{width}x{height}+{x}+{y}")


def main_window_state_path():
    local = os.environ.get("LOCALAPPDATA")
    return (Path(local) / "EIDOS" if local else Path.home() / ".eidos") / "window-state-v1.json"


def load_main_window_state(path=None):
    try:
        data = json.loads((path or main_window_state_path()).read_text(encoding="utf8"))
        if set(data) != {"version", "x", "y", "width", "height", "server_running"} or data["version"] != 1:
            return None
        if any(type(data[key]) is not int or abs(data[key]) > 100000 for key in ("x", "y", "width", "height")):
            return None
        if not (910 <= data["width"] <= 16000 and 560 <= data["height"] <= 16000) or type(data["server_running"]) is not bool:
            return None
        return data
    except (OSError, ValueError, TypeError, KeyError):
        return None


def save_main_window_state(window, server_running, path=None):
    path = path or main_window_state_path()
    temporary = None
    try:
        state = window.state()
        if not isinstance(state, str):
            return
        if state != "normal":
            previous = load_main_window_state(path)
            if previous is None:
                return
            data = previous
        else:
            rectangle = native_window_rectangle(window)
            x, y = rectangle[:2] if rectangle else (window.winfo_x(), window.winfo_y())
            data = {"version": 1, "x": x, "y": y,
                    "width": window.winfo_width(), "height": window.winfo_height()}
            if any(type(data[key]) is not int for key in ("x", "y", "width", "height")):
                return
        data["server_running"] = bool(server_running)
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(data, handle)
        os.replace(temporary, path)
    except (OSError, ValueError, TypeError, tk.TclError):
        pass
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass


def restore_main_window_state(window, state):
    if not state:
        return
    x, y, width, height = (state[key] for key in ("x", "y", "width", "height"))
    work = monitor_work_area(x + width // 2, y + height // 2, window)
    width = max(910, min(width, work[2] - work[0] - 16))
    height = max(560, min(height, work[3] - work[1] - 40))
    x, y = clamp_window_position(x, y, width, height, work)
    window.geometry(f"{width}x{height}+{x}+{y}")


def auto_scrollbar(widget, bar, *, side="right"):
    """Keep the viewport scrollable and display its bar only when needed."""
    axis = "x" if side == "bottom" else "y"
    def update(first, last):
        bar.set(first, last)
        needed = float(first) > 0.00001 or float(last) < 0.99999
        if needed and not bar.winfo_manager():
            bar.pack(side=side, fill=axis, before=widget)
        elif not needed and bar.winfo_manager():
            bar.pack_forget()
    widget.configure(**{axis + "scrollcommand": update})


def fit_label_width(label):
    """Wrap a full-width label inside its allocated space, including after resize."""
    def resize(event):
        width = max(1, event.width - 4)
        if int(label.cget("wraplength")) != width:
            label.configure(wraplength=width)
    label.bind("<Configure>", resize, add="+")


def configure_classic(window):
    """Use square, raised controls and consistently readable dark fields."""
    style = ttk.Style(window)
    style.theme_use("clam")
    configure_button_focus(window)
    configure_window_motion(window)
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
    style.configure("SideSection.TLabel", background=SIDEBAR, foreground=MUTED,
                    font=("Segoe UI", 9, "bold"))
    style.configure("StatusReady.TLabel", foreground=SIGNAL)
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
    style.configure("Utility.TButton", background=BACKGROUND, lightcolor=EDGE)
    style.configure("Danger.TButton", foreground="#FFA7A7", background="#352630")
    style.map("Danger.TButton",
              foreground=[("disabled", "#8290A2"), ("!disabled", "#FFA7A7")],
              background=[("disabled", "#1A2331"), ("pressed", "#45242D"), ("active", "#59313B")])
    style.configure("TMenubutton", padding=(11, 8), background="#202D3F",
                    foreground=TEXT, arrowcolor=SIGNAL, relief="raised", borderwidth=2)
    style.map("TMenubutton",
              background=[("disabled", "#1A2331"), ("pressed", "#12232E"),
                          ("active", "#2B4053"), ("!disabled", "#202D3F")],
              foreground=[("disabled", "#8290A2"), ("!disabled", TEXT)],
              arrowcolor=[("disabled", "#8290A2"), ("!disabled", SIGNAL)],
              relief=[("pressed", "sunken"), ("!pressed", "raised")])
    # Classic bevel and stable dimensions for both selected and normal states.
    style.configure("Nav.TButton", anchor="center", padding=(8, 9), background="#202D3F",
                    relief="raised", lightcolor=EDGE, darkcolor=SHADOW)
    style.map("Nav.TButton",
              padding=[("pressed", (9, 10, 7, 8)), ("!disabled", (8, 9)), ("disabled", (8, 9))],
              background=[("disabled", "#1A2331"), ("pressed", "#12232E"),
                          ("active", "#2B4053"), ("!disabled", "#202D3F")])
    style.configure("NavSelected.TButton", anchor="center", padding=(8, 9),
                    background="#1B333C", foreground=SIGNAL,
                    relief="sunken", lightcolor=EDGE, darkcolor=SHADOW)
    style.map("NavSelected.TButton", relief=[("!disabled", "sunken")],
              padding=[("pressed", (9, 10, 7, 8)), ("!disabled", (8, 9)), ("disabled", (8, 9))],
              foreground=[("disabled", "#8290A2"), ("!disabled", SIGNAL)],
              background=[("disabled", "#1A2331"), ("pressed", "#183039"),
                          ("active", "#25434D"), ("!disabled", "#1B333C")])
    # Report tabs retain the centred text-only styles.
    for name in ("Icon.Nav.TButton", "Icon.NavSelected.TButton"):
        style.configure(name, anchor="w", padding=(10, 7))
        style.map(name, padding=[("pressed", (11, 8, 9, 6)), ("!pressed", (10, 7))])
    style.configure("TCombobox", arrowcolor=SIGNAL, fieldbackground=FIELD,
                    foreground=TEXT, background="#202D3F", padding=(4, 9),
                    arrowsize=14, bordercolor=EDGE, lightcolor=EDGE, darkcolor=SHADOW)
    style.map("TCombobox",
              background=[("disabled", "#1A2331"), ("pressed", "#12232E"),
                          ("active", "#2B4053"), ("!disabled", "#202D3F")],
              fieldbackground=[("disabled", "#1A2331"), ("!disabled", FIELD)],
              foreground=[("disabled", "#8290A2"), ("!disabled", TEXT)],
              arrowcolor=[("disabled", "#8290A2"), ("!disabled", SIGNAL)],
              selectbackground=[("readonly", FIELD)],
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
    window.option_add("*Menu.background", PANEL)
    window.option_add("*Menu.foreground", TEXT)
    window.option_add("*Menu.activeBackground", "#2B4053")
    window.option_add("*Menu.activeForeground", TEXT)
    window.option_add("*Menu.disabledForeground", "#8290A2")
    window.option_add("*TCombobox*Listbox.background", FIELD)
    window.option_add("*TCombobox*Listbox.foreground", TEXT)
    window.option_add("*TCombobox*Listbox.selectBackground", "#305465")
    window.option_add("*TCombobox*Listbox.selectForeground", TEXT)
    return style
