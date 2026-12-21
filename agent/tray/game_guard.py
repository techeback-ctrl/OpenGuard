"""Foreground restriction for reviewed desktop apps in the managed session."""
from pathlib import Path
import time

from agent.policy.app_rules import AppIdentity
from agent.policy.desktop_apps import ORDINARY, ordinary
from agent.service.ipc import caller
from agent.time.windows_session import default_input_desktop, foreground_in_scope, session_active
from agent.tray.start_menu_apps import MAX_EXE_BYTES, executable_identity, local_file, same_file_version
from shared.policy import valid_hash

UNVERIFIED = "Chưa xác minh được quy tắc ứng dụng. OpenGuard đang thử lại."


def enforce(view, app, live, minimize, app_status=None):
    if not ordinary(app.name) or not valid_hash(app.sha256) or not live():
        return False
    if view.get("mode") in ("allowed", "grace") and view.get("restricted") is False and app_status:
        decision = app_status(app)
        if decision != "block":
            return False if decision == "allow" else None
    elif view.get("mode") != "restricted" or view.get("restricted") is not True:
        return False
    if not live():
        return False
    minimize()
    return True


class ForegroundIdentity:
    """Reuse only the last verified file for a short interval, never a policy decision."""
    def __init__(self):
        self.last = None

    def read(self, proc, path, current):
        before = local_file(path, MAX_EXE_BYTES)
        if self.last:
            previous, version, found, expires = self.last
            if (proc == previous and time.monotonic() < expires and found["name"] == path.name
                    and same_file_version(version, before) and current()):
                return found
        self.last = None
        found = executable_identity(path, current)
        if found and same_file_version(before, local_file(path, MAX_EXE_BYTES)):
            self.last = proc, before, found, time.monotonic() + 3
            return found
        return None


def request_minimize(hwnd):
    import win32con
    import win32gui

    win32gui.PostMessage(hwnd, win32con.WM_SYSCOMMAND, win32con.SC_MINIMIZE, 0)


def foreground_game(view, live, app_status=None, cache=None):
    import psutil
    import pywintypes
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

        version = local_file(path, MAX_EXE_BYTES)

        def eligible():
            return (session_active(expected[1]) and default_input_desktop() and foreground_in_scope(expected)
                    and same_user(pid, expected) and Path(proc.exe()) == path
                    and same_file_version(version, local_file(path, MAX_EXE_BYTES)) and current())

        found = (cache or ForegroundIdentity()).read(proc, path, current)
        if not found:
            return False
        app = AppIdentity(**found, role="ordinary")

        result = enforce(view, app, eligible, lambda: request_minimize(hwnd), app_status)
        return app.name if result else result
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
    def __init__(self, *, close_browser_windows=False, app_status=None):
        from concurrent.futures import ThreadPoolExecutor
        # A browser window may contain school or emergency tabs.
        self.close_browser_windows = close_browser_windows
        self.app_status, self.mode = app_status, None
        self.cache = ForegroundIdentity()
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.future, self.expiry, self.epoch = None, 0, 0
        self.grace = GraceTransition()
        self.last_notice = -10

    def update(self, view):
        due = self.grace.enter(view)
        mode = view.get("mode")
        now = time.monotonic()
        if mode != self.mode or now >= self.expiry:
            self.epoch += 1
            self.mode = mode
            self.future = None
            self.cache = ForegroundIdentity()
        fixed = mode == "restricted" and view.get("restricted") is True
        if not fixed and not (mode in ("allowed", "grace") and self.app_status and view.get("restricted") is False):
            self.epoch += 1
            self.future = None
            self.expiry = 0
            return
        self.expiry = now + 0.55
        epoch, deadline = self.epoch, self.expiry
        live = lambda: self.epoch == epoch and time.monotonic() < deadline
        if due and self.close_browser_windows:
            from agent.tray.browser_windows import close_browsers
            self.pool.submit(close_browsers, live)
        if self.future is None or self.future.done():
            name = False
            if self.future:
                name = None if self.future.exception() else self.future.result()
            self.future = self.pool.submit(foreground_game, view.copy(), live, self.app_status, self.cache)
            if name is not False and now - self.last_notice >= 3:
                self.last_notice = now
                if name is None:
                    return UNVERIFIED
                reason = "theo giới hạn thời gian hoặc khóa thiết bị." if fixed else "vì phụ huynh đã chặn ứng dụng này."
                return "Đã yêu cầu thu nhỏ " + name + " " + reason

    def close(self):
        self.update({})
        self.pool.shutdown(wait=False, cancel_futures=True)
