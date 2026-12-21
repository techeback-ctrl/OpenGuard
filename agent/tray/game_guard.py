"""Foreground restriction for reviewed desktop apps in the managed session."""
import os
from pathlib import Path
import time

from agent.policy.app_rules import AppIdentity
from agent.policy.desktop_apps import ORDINARY, ordinary, selectable
from agent.service.ipc import caller
from agent.time.windows_session import default_input_desktop, foreground_in_scope, session_active
from agent.tray.start_menu_apps import MAX_EXE_BYTES, executable_identity, local_file, same_file_version
from shared.policy import valid_hash

UNVERIFIED = "Chưa xác minh được quy tắc ứng dụng. OpenGuard đang thử lại."


def enforce(view, app, live, minimize, app_status=None):
    if (getattr(app, "role", "ordinary") != "ordinary" or not selectable(app.name)
            or not valid_hash(app.sha256) or not live()):
        return False
    limited = view.get("mode") == "restricted" and view.get("restricted") is True
    normal = view.get("mode") in ("allowed", "grace") and view.get("restricted") is False
    if not (limited and ordinary(app.name)):
        if not (normal or limited) or not app_status:
            return False
        decision = app_status(app)
        if decision != "block":
            return False if decision == "allow" else None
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


def candidate_path(proc, path, app_status):
    if proc.name().casefold() != path.name.casefold() or not selectable(path.name):
        return False
    if ordinary(path.name):
        return True
    import win32api

    if not app_status or path.is_relative_to(Path(win32api.GetWindowsDirectory())):
        return False
    return app_status(path.name) == "candidate"


def notice_target(app, view, app_status, live):
    # A time limit alone must never create a mistaken-app appeal.
    if view.get("mode") == "restricted" and ordinary(app.name):
        if not app_status or not live() or app_status(app) != "block":
            return ("limit", app.name)
    return app.name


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
        if pid == os.getpid() or not same_user(pid, expected):
            return False
        path = Path(proc.exe())
        if not candidate_path(proc, path, app_status) or not live():
            return False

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
        return notice_target(app, view, app_status, live) if result else result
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
        self.appeal_name = self.last_name = None

    def _notice(self, name, now):
        if name is False or (name == self.last_name and now - self.last_notice < 3):
            return
        self.last_name, self.last_notice = name, now
        if name is None:
            return UNVERIFIED
        if isinstance(name, tuple):
            return "Đã yêu cầu thu nhỏ " + name[1] + " theo giới hạn thời gian hoặc khóa thiết bị."
        self.appeal_name = name
        return f"{name} đã bị bố mẹ chặn. Em có thể báo chặn nhầm trong cửa sổ Trạng thái."

    def popup_event(self, view):
        """Only called for a newly emitted foreground notice, never a quota tick alone."""
        if self.appeal_name and self.appeal_name == self.last_name:
            return "app_rule", self.appeal_name
        if (isinstance(self.last_name, tuple) and view.get("mode") == "restricted"
                and view.get("reason") in ("schedule", "quota_exhausted")):
            return view["reason"], self.last_name[1]
        return None

    def update(self, view):
        self.appeal_name = None
        due = self.grace.enter(view)
        mode = view.get("mode")
        now = time.monotonic()
        if mode != self.mode or now >= self.expiry:
            self.epoch += 1
            self.mode = mode
            self.last_name, self.last_notice = None, -10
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
                if name is False:
                    self.last_name = None
            self.future = self.pool.submit(foreground_game, view.copy(), live, self.app_status, self.cache)
            return self._notice(name, now)

    def close(self):
        self.update({})
        self.pool.shutdown(wait=False, cancel_futures=True)
