"""Standard User foreground game guard. Never terminate processes or inspect window content."""
from pathlib import Path
import time

from agent.policy.app_rules import AppIdentity
from agent.service.ipc import caller
from agent.time.windows_session import default_input_desktop, foreground_in_scope, session_active
from agent.tray.start_menu_apps import executable_identity
from shared.policy import valid_hash

GAMES = frozenset({"robloxplayerbeta.exe", "valorant-win64-shipping.exe",
                   "fortniteclient-win64-shipping.exe", "cs2.exe", "dota2.exe", "minecraft.windows.exe"})


def enforce(view, app, live, minimize):
    if (view.get("mode") != "restricted" or view.get("restricted") is not True
            or app.name.casefold() not in GAMES or not valid_hash(app.sha256) or not live()):
        return False
    minimize()
    return True


def foreground_game(view, live):
    import psutil
    import pywintypes
    import win32con
    import win32gui
    import win32process

    try:
        expected = caller()
        hwnd = win32gui.GetForegroundWindow()
        if not hwnd or not live() or not foreground_in_scope(expected):
            return False
        pid = win32process.GetWindowThreadProcessId(hwnd)[1]
        proc = psutil.Process(pid)
        if proc.name().casefold() not in GAMES:
            return False
        path = Path(proc.exe())

        def current():
            return (live() and proc.is_running() and win32gui.GetForegroundWindow() == hwnd
                    and win32process.GetWindowThreadProcessId(hwnd)[1] == pid)

        def eligible():
            return (session_active(expected[1]) and default_input_desktop() and foreground_in_scope(expected)
                    and current() and Path(proc.exe()) == path)

        found = executable_identity(path, current)
        if not found:
            return False
        app = AppIdentity(**found, role="ordinary")
        return enforce(view, app, eligible, lambda: win32gui.PostMessage(
            hwnd, win32con.WM_SYSCOMMAND, win32con.SC_MINIMIZE, 0))
    except (pywintypes.error, OSError, ValueError, psutil.Error):
        return False


class GraceTransition:
    def __init__(self):
        self.armed = False

    def enter(self, view):
        due = (self.armed and view.get("mode") == "restricted" and view.get("restricted") is True
               and view.get("reason") == "quota_exhausted" and view.get("grace_sec") == 0)
        self.armed = (view.get("mode") == "grace" and view.get("reason") == "quota_exhausted"
                      and 0 < view.get("grace_sec", 0) <= 60)
        return due


class GameGuard:
    def __init__(self):
        from concurrent.futures import ThreadPoolExecutor
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.future, self.expiry, self.epoch = None, 0, 0
        self.grace = GraceTransition()

    def update(self, view):
        due = self.grace.enter(view)
        if view.get("mode") != "restricted" or view.get("restricted") is not True:
            self.epoch += 1
            self.expiry = 0
            return
        self.expiry = time.monotonic() + 0.55
        epoch = self.epoch
        live = lambda: self.epoch == epoch and time.monotonic() < self.expiry
        if due:
            from agent.tray.browser_windows import close_browsers
            self.pool.submit(close_browsers, live)
        if self.future is None or self.future.done():
            self.future = self.pool.submit(foreground_game, view.copy(), live)

    def close(self):
        self.update({})
        self.pool.shutdown(wait=False, cancel_futures=True)
