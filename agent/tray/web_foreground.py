"""Read only foreground window identity. No title, URL, UI content or input capture."""
import ctypes
from ctypes import wintypes
from pathlib import PureWindowsPath

from agent.service.ipc import caller
from agent.time.windows_session import default_input_desktop, read_idle, session_active
from agent.tray.browser_windows import browser_window, same_user


def default_handler(path):
    """Also recognize other browsers registered as the Windows HTTP/S handler."""
    query = ctypes.WinDLL("shlwapi").AssocQueryStringW
    query.argtypes = (wintypes.DWORD, wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR,
                      wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))
    query.restype = wintypes.LONG
    protocol, executable = 0x1000, 2  # ASSOCF_IS_PROTOCOL, ASSOCSTR_EXECUTABLE
    buffer = ctypes.create_unicode_buffer(32768)
    for scheme in ("https", "http"):
        size = wintypes.DWORD(len(buffer))
        if query(protocol, executable, scheme, "open", buffer, ctypes.byref(size)) == 0:
            if PureWindowsPath(buffer.value) == PureWindowsPath(path):
                return True
    return False


def browser(name, cls, default=lambda: False):
    # This display-only fallback never expands the targets of close_browsers.
    if browser_window(name, cls):
        return True
    if cls == "Chrome_WidgetWin_1" and name.casefold() in {"browser.exe", "chromium.exe", "arc.exe"}:
        return True
    if cls == "MozillaWindowClass" and name.casefold() in {"librewolf.exe", "waterfox.exe"}:
        return True
    return default()


def current_window():
    import win32gui
    import win32process

    hwnd = win32gui.GetForegroundWindow()
    if hwnd and win32gui.IsWindowVisible(hwnd) and not win32gui.IsIconic(hwnd):
        return hwnd, win32process.GetWindowThreadProcessId(hwnd)[1]
    return None


def foreground_browser():
    import psutil
    import win32gui

    window = current_window()
    if not window or read_idle() > 5:
        return None
    expected = caller()
    hwnd, pid = window
    if not session_active(expected[1]) or not default_input_desktop() or not same_user(pid, expected):
        return None
    process = psutil.Process(pid)
    if not browser(process.name(), win32gui.GetClassName(hwnd), lambda: default_handler(process.exe())):
        return None
    return window if process.is_running() and current_window() == window else None
