"""Visible same-session Windows observations. Never inspect input or window contents."""
import ctypes
import time
from ctypes import wintypes

from agent.service.ipc import caller, identity
from agent.storage.acl import SYSTEM


class LastInput(ctypes.Structure):
    _fields_ = [("cbSize",wintypes.UINT),("dwTime",wintypes.DWORD)]


def idle_seconds(now_ms,last_ms):
    # LASTINPUTINFO is a DWORD. Saturate at the accounting threshold.
    return min(300,((now_ms-last_ms)&0xffffffff)//1000)


def read_idle():
    user = ctypes.WinDLL("user32",use_last_error=True)
    kernel = ctypes.WinDLL("kernel32",use_last_error=True)
    kernel.GetTickCount64.restype = ctypes.c_ulonglong
    value = LastInput(ctypes.sizeof(LastInput),0)
    if not user.GetLastInputInfo(ctypes.byref(value)):
        raise OSError("session idle unavailable")
    return idle_seconds(kernel.GetTickCount64(),value.dwTime)


def default_input_desktop():
    user = ctypes.WinDLL("user32",use_last_error=True)
    user.OpenInputDesktop.argtypes = [wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]
    user.OpenInputDesktop.restype = wintypes.HANDLE
    user.CloseDesktop.argtypes = [wintypes.HANDLE]
    user.GetUserObjectInformationW.argtypes = [wintypes.HANDLE,ctypes.c_int,
                                               ctypes.c_void_p,wintypes.DWORD,ctypes.c_void_p]
    desktop = user.OpenInputDesktop(0,False,1)
    if not desktop:
        return False
    try:
        name = ctypes.create_unicode_buffer(64)
        needed = wintypes.DWORD()
        ok = user.GetUserObjectInformationW(desktop,2,name,ctypes.sizeof(name),ctypes.byref(needed))
        return bool(ok and name.value.lower()=="default")
    finally:
        user.CloseDesktop(desktop)


def foreground_pid(expected):
    import pywintypes
    import win32api
    import win32con
    import win32gui
    import win32process
    import win32security

    hwnd = win32gui.GetForegroundWindow()
    if not hwnd:
        return None
    try:
        _,pid = win32process.GetWindowThreadProcessId(hwnd)
        process = win32api.OpenProcess(0x1000,False,pid)
        try:
            token = win32security.OpenProcessToken(process,win32con.TOKEN_QUERY)
            try:
                if identity(token) == expected and win32gui.GetForegroundWindow() == hwnd:
                    return pid
                return None
            finally:
                token.Close()
        finally:
            process.Close()
    except pywintypes.error:
        return None


def foreground_in_scope(expected):
    return foreground_pid(expected) is not None


def session_active(session):
    import pywintypes
    import win32ts

    try:
        return win32ts.WTSQuerySessionInformation(0,session,win32ts.WTSConnectState)==win32ts.WTSActive
    except (pywintypes.error,TypeError,ValueError):
        return False


def visible_window(hwnd, *, include_minimized=False):
    import win32gui

    user = ctypes.WinDLL("user32",use_last_error=True)
    user.GetAncestor.argtypes = [wintypes.HWND,wintypes.UINT]
    user.GetAncestor.restype = wintypes.HWND
    root = user.GetAncestor(hwnd,2)
    return bool(root and win32gui.IsWindowVisible(root) and
                (include_minimized or not win32gui.IsIconic(root)))


class WindowsSampler:
    """Require a visible status window or the verified interactive tray indicator."""
    def __init__(self,hwnd,*,tray=None, taskbar=False):
        self.hwnd,self.expected = hwnd,caller()
        self.tray = tray
        self.taskbar = taskbar
        if self.expected[0]==SYSTEM or self.expected[1]==0:
            raise ValueError("interactive non-SYSTEM user session required")

    def read(self):
        import pywintypes

        try:
            visible = visible_window(self.hwnd, include_minimized=self.taskbar)
            visible = visible or bool(self.tray and self.tray.visible())
            locked = not (session_active(self.expected[1]) and default_input_desktop())
            pid = foreground_pid(self.expected) if visible and not locked else None
            idle = read_idle() if pid else 300
        except (pywintypes.error,OSError,ValueError):
            visible,locked,pid,idle = False,True,None,300
        sample = {"visible":visible,"locked":locked,"foreground":bool(pid),
                  "idle_sec":idle,"sampled_ns":time.monotonic_ns()}
        if pid and idle < 300:
            sample["foreground_pid"] = pid
        return sample
