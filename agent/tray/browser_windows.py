"""Cooperative close on quota expiry, limited to this Standard User desktop."""
from pathlib import Path

from agent.service.ipc import caller, identity
from agent.time.windows_session import default_input_desktop, session_active
from agent.tray.start_menu_apps import executable_identity

CHROMIUM = {"msedge.exe", "chrome.exe", "brave.exe", "opera.exe", "vivaldi.exe",
            "coccoc.exe"}


def browser_window(name, cls):
    exe = name.casefold()
    return ((exe in CHROMIUM and cls == "Chrome_WidgetWin_1") or
            (exe == "firefox.exe" and cls == "MozillaWindowClass"))


def same_user(pid, expected):
    import win32api
    import win32con
    import win32security

    process = win32api.OpenProcess(0x1000, False, pid)
    try:
        token = win32security.OpenProcessToken(process, win32con.TOKEN_QUERY)
        try:
            return (identity(token) == expected and
                    not win32security.GetTokenInformation(token, win32security.TokenElevation))
        finally:
            token.Close()
    finally:
        process.Close()


def close_browsers(live, *, only_pid=None):
    import psutil
    import pywintypes
    import win32con
    import win32gui
    import win32process

    expected, candidates = caller(), []
    if expected[1] <= 0 or not default_input_desktop():
        return 0

    def collect(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and not win32gui.GetWindow(hwnd, win32con.GW_OWNER):
            candidates.append(hwnd)
        return True

    win32gui.EnumWindows(collect, None)
    sent = 0
    for hwnd in candidates:
        if not live():
            break
        try:
            pid = win32process.GetWindowThreadProcessId(hwnd)[1]
            if only_pid is not None and pid != only_pid:
                continue
            proc = psutil.Process(pid)
            if not browser_window(proc.name(), win32gui.GetClassName(hwnd)) or not same_user(pid, expected):
                continue
            path = Path(proc.exe())
            if not browser_window(path.name, win32gui.GetClassName(hwnd)) or not executable_identity(path, live):
                continue
            if (session_active(expected[1]) and default_input_desktop() and proc.is_running()
                    and same_user(pid, expected) and win32process.GetWindowThreadProcessId(hwnd)[1] == pid
                    and live()):
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                sent += 1
        except (OSError, ValueError, pywintypes.error, psutil.Error):
            continue
    return sent
