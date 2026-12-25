"""Windows notification icon, owned by Tk's GUI thread."""
from .eidos_text import tr
import ctypes as c
from ctypes import wintypes as w

from .eidos_classic_theme import window_icon_path

user = c.WinDLL("user32")
shell = c.WinDLL("shell32")
controls = c.WinDLL("comctl32")
CALLBACK = 0x8000 + 74
TASKBAR_CREATED = user.RegisterWindowMessageW("TaskbarCreated")
Procedure = c.WINFUNCTYPE(c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM, c.c_size_t, c.c_size_t)


class IconData(c.Structure):
    # NOTIFYICONDATAW V2, through dwInfoFlags.
    _fields_ = [
        ("size", w.DWORD), ("window", w.HWND), ("identity", w.UINT),
        ("flags", w.UINT), ("message", w.UINT), ("icon", w.HICON),
        ("tip", w.WCHAR * 128), ("state", w.DWORD), ("mask", w.DWORD),
        ("info", w.WCHAR * 256), ("timeout", w.UINT),
        ("title", w.WCHAR * 64), ("info_flags", w.DWORD),
    ]


user.GetAncestor.argtypes = [w.HWND, w.UINT]
user.GetAncestor.restype = w.HWND
user.LoadIconW.argtypes = [w.HINSTANCE, c.c_void_p]
user.LoadIconW.restype = w.HICON
user.LoadImageW.argtypes = [w.HINSTANCE, w.LPCWSTR, w.UINT, c.c_int, c.c_int, w.UINT]
user.LoadImageW.restype = w.HICON
user.DestroyIcon.argtypes = [w.HICON]
user.DestroyIcon.restype = w.BOOL
user.GetSystemMetrics.argtypes = [c.c_int]
user.GetSystemMetrics.restype = c.c_int
controls.SetWindowSubclass.argtypes = [w.HWND, Procedure, c.c_size_t, c.c_size_t]
controls.RemoveWindowSubclass.argtypes = [w.HWND, Procedure, c.c_size_t]
controls.DefSubclassProc.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
controls.DefSubclassProc.restype = c.c_ssize_t
shell.Shell_NotifyIconW.argtypes = [w.DWORD, c.POINTER(IconData)]


class TrayIcon:
    def __init__(self, window, restore):
        self.window = window
        self.restore = restore
        self.callback = Procedure(self.on_message)
        self.installed = False
        self.data = IconData()
        self.data.size = c.sizeof(IconData)
        self.data.window = user.GetAncestor(window.winfo_id(), 2)
        self.data.identity = 1
        self.data.flags = 7  # message, icon and tooltip
        self.data.message = CALLBACK
        self.owned_icon = None
        self.data.tip = tr("EIDOS ENGINE · Click to restore")

    def show(self):
        if not self.installed:
            if not controls.SetWindowSubclass(self.data.window, self.callback, 1, 0):
                return False
            self.installed = True
        if not self.data.icon:
            # IMAGE_ICON, system small-icon dimensions, LR_LOADFROMFILE.
            self.owned_icon = user.LoadImageW(
                None, str(window_icon_path()), 1,
                user.GetSystemMetrics(49), user.GetSystemMetrics(50), 0x10,
            )
            self.data.icon = self.owned_icon or user.LoadIconW(None, 32512)
        if shell.Shell_NotifyIconW(0, c.byref(self.data)):
            return True
        self.remove()
        return False

    def on_message(self, hwnd, message, key, value, identity, data):
        if message == CALLBACK and key == 1:
            if value in (0x202, 0x205, 0x400, 0x401):
                self.window.after_idle(self.restore)
            return 0
        if TASKBAR_CREATED and message == TASKBAR_CREATED:
            self.window.after_idle(self.restore)
        return controls.DefSubclassProc(hwnd, message, key, value)

    def remove(self):
        if self.installed:
            shell.Shell_NotifyIconW(2, c.byref(self.data))
            controls.RemoveWindowSubclass(self.data.window, self.callback, 1)
            self.installed = False
        if self.owned_icon:
            user.DestroyIcon(self.owned_icon)
            self.owned_icon = None
        self.data.icon = None
