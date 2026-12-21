"""Foreground restriction for reviewed desktop apps in the managed session."""
from pathlib import Path
import time

from agent.policy.app_rules import AppIdentity
from agent.service.ipc import caller
from agent.time.windows_session import default_input_desktop, foreground_in_scope, session_active
from agent.tray.start_menu_apps import executable_identity
from shared.policy import valid_hash

GAMES = frozenset({"robloxplayerbeta.exe", "valorant-win64-shipping.exe",
                   "fortniteclient-win64-shipping.exe", "cs2.exe", "dota2.exe", "minecraft.windows.exe"})
ORDINARY = GAMES | frozenset({
    "notepad.exe", "mspaint.exe", "calculatorapp.exe", "calculator.exe", "snippingtool.exe",
    "spotify.exe", "vlc.exe", "wmplayer.exe", "music.ui.exe", "video.ui.exe", "microsoft.media.player.exe",
    "steam.exe", "steamwebhelper.exe", "epicgameslauncher.exe", "riotclientux.exe", "battle.net.exe",
    "minecraftlauncher.exe", "leagueclientux.exe", "genshinimpact.exe",
    "robloxstudiobeta.exe", "terraria.exe", "discord.exe",
    "tiktok.exe", "netflix.exe", "mpc-hc64.exe", "mpv.exe", "potplayermini64.exe",
})


def ordinary(name):
    return name.casefold() in ORDINARY


def enforce(view, app, live, minimize):
    if (view.get("mode") != "restricted" or view.get("restricted") is not True
            or not ordinary(app.name) or not valid_hash(app.sha256) or not live()):
        return False
    minimize()
    return True


def foreground_game(view, live):
    import psutil
    import pywintypes
    import win32con
    import win32gui
    import win32process
    from agent.tray.browser_windows import same_user

    try:
        expected = caller()
        hwnd = win32gui.GetForegroundWindow()
        if not hwnd or not live() or not foreground_in_scope(expected):
            return False
        pid = win32process.GetWindowThreadProcessId(hwnd)[1]
        proc = psutil.Process(pid)
        if not ordinary(proc.name()) or not same_user(pid, expected):
            return False
        path = Path(proc.exe())

        def current():
            return (live() and proc.is_running() and win32gui.GetForegroundWindow() == hwnd
                    and win32process.GetWindowThreadProcessId(hwnd)[1] == pid)

        def eligible():
            return (session_active(expected[1]) and default_input_desktop() and foreground_in_scope(expected)
                    and current() and same_user(pid, expected) and Path(proc.exe()) == path)

        found = executable_identity(path, current)
        if not found:
            return False
        app = AppIdentity(**found, role="ordinary")
        if enforce(view, app, eligible, lambda: win32gui.PostMessage(
                hwnd, win32con.WM_SYSCOMMAND, win32con.SC_MINIMIZE, 0)):
            return app.name
        return False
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
    def __init__(self, *, close_browser_windows=False):
        from concurrent.futures import ThreadPoolExecutor
        # A browser window may contain school or emergency tabs.
        self.close_browser_windows = close_browser_windows
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.future, self.expiry, self.epoch = None, 0, 0
        self.grace = GraceTransition()
        self.last_notice = -10

    def update(self, view):
        due = self.grace.enter(view)
        if view.get("mode") != "restricted" or view.get("restricted") is not True:
            self.epoch += 1
            self.expiry = 0
            self.future = None
            return
        self.expiry = time.monotonic() + 0.55
        epoch = self.epoch
        live = lambda: self.epoch == epoch and time.monotonic() < self.expiry
        if due and self.close_browser_windows:
            from agent.tray.browser_windows import close_browsers
            self.pool.submit(close_browsers, live)
        if self.future is None or self.future.done():
            name = self.future.result() if self.future and not self.future.exception() else None
            self.future = self.pool.submit(foreground_game, view.copy(), live)
            if name and time.monotonic() - self.last_notice >= 3:
                self.last_notice = time.monotonic()
                return "Đã yêu cầu thu nhỏ " + name + " theo giới hạn của phụ huynh."

    def close(self):
        self.update({})
        self.pool.shutdown(wait=False, cancel_futures=True)
