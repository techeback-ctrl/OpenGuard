"""Visible application windows only. Never inspect titles or window contents."""
import ctypes
from ctypes import wintypes
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def window_attribute():
    api = ctypes.WinDLL("dwmapi").DwmGetWindowAttribute
    api.argtypes = (wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD)
    api.restype = ctypes.c_long
    return api


def cloaked(hwnd):
    # Hidden Store frames and windows on other virtual desktops can still
    # have WS_VISIBLE. Do not create notices for them.
    value = wintypes.DWORD()
    result = window_attribute()(hwnd, 14, ctypes.byref(value), ctypes.sizeof(value))
    return result != 0 or bool(value.value)


def visible(hwnd):
    import win32gui

    return win32gui.IsWindowVisible(hwnd) and not win32gui.IsIconic(hwnd) and not cloaked(hwnd)


def behind(active, live, after):
    import win32con
    import win32gui

    windows = []

    def collect(hwnd, _):
        if not live() or hwnd == active or not visible(hwnd):
            return True
        owner = win32gui.GetWindow(hwnd, win32con.GW_OWNER)
        # WinForms can give the main window an invisible owner. Skip visible
        # modal relationships and transient desktop surfaces, not those apps.
        if owner and win32gui.IsWindowVisible(owner):
            return True
        if win32gui.GetClassName(hwnd) not in ("Shell_TrayWnd", "Progman", "WorkerW", "tooltips_class32", "#32768"):
            windows.append(hwnd)
        return True

    win32gui.EnumWindows(collect, None)
    offset = windows.index(after) + 1 if after in windows else 0
    return windows[offset:] + windows[:offset]


def window_pid(hwnd):
    import win32process

    return win32process.GetWindowThreadProcessId(hwnd)[1]


def frame_child(hwnd, host):
    """An ApplicationFrameHost can present one packaged app. Reject ambiguous frames."""
    import win32gui

    if win32gui.GetClassName(hwnd) != "ApplicationFrameWindow":
        return None
    children = set()

    def collect(child, _):
        if win32gui.IsWindowVisible(child) and win32gui.GetClassName(child) == "Windows.UI.Core.CoreWindow":
            pid = window_pid(child)
            if pid != host:
                children.add(pid)
        return True

    win32gui.EnumChildWindows(hwnd, collect, None)
    return children.pop() if len(children) == 1 else None


def windows_folder():
    import win32api

    return Path(win32api.GetWindowsDirectory())


def ordinary_path(path, windows):
    # System hosts stay outside managed applications. Legacy accessories can
    # still live in Windows/System32 on a machine without their Store package.
    if not path.is_relative_to(windows):
        return True
    return (path.parent in (windows, windows/"System32", windows/"SysWOW64")
            and path.name.casefold() in {"notepad.exe", "mspaint.exe", "calc.exe", "snippingtool.exe", "write.exe"})


def resolve(hwnd, expected):
    import os
    import psutil
    from agent.tray.browser_windows import same_user

    host = window_pid(hwnd)
    if host == os.getpid() or not same_user(host, expected):
        return None
    proc = psutil.Process(host)
    if proc.name().casefold() != "applicationframehost.exe":
        return host, host, proc
    if Path(proc.exe()) != windows_folder()/"System32"/"ApplicationFrameHost.exe":
        return None
    pid = frame_child(hwnd, host)
    if not pid or pid == os.getpid() or not same_user(pid, expected):
        return None
    return host, pid, psutil.Process(pid)


def still_bound(hwnd, host, pid, expected):
    from agent.tray.browser_windows import same_user

    if window_pid(hwnd) != host or not same_user(host, expected):
        return False
    return pid == host or (frame_child(hwnd, host) == pid and same_user(pid, expected))
