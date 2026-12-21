"""Application window restrictions in the managed session."""
from pathlib import Path
import time

from agent.policy.app_rules import AppIdentity
from agent.policy.desktop_apps import selectable
from agent.tray import app_windows
from agent.service.ipc import caller
from agent.time.windows_session import default_input_desktop, foreground_in_scope, session_active
from agent.tray.app_files import MAX_EXE_BYTES, executable_identity, local_file, same_file_version
from agent.tray.browser_handler import default_handler
from shared.policy import valid_hash

UNVERIFIED = "Chưa xác minh được quy tắc ứng dụng. OpenGuard đang thử lại."


def decision_for(view, app, live, app_status):
    if (getattr(app, "role", "ordinary") != "ordinary" or not selectable(app.name)
            or not valid_hash(app.sha256) or not live() or not app_status):
        return False
    limited = view.get("mode") == "restricted" and view.get("restricted") is True
    normal = view.get("mode") in ("allowed", "grace") and view.get("restricted") is False
    if not (normal or limited):
        return False
    decision = app_status(app)
    if decision == "allow":
        return False
    if decision == "block" or (limited and decision in ("quota_exhausted", "schedule", "manual")
                               and decision == view.get("reason")):
        return decision if live() else False
    return None


def enforce(view, app, live, minimize, app_status=None):
    decision = decision_for(view, app, live, app_status)
    if not decision:
        return decision
    minimize()
    return notice_target(app, decision)


class ForegroundIdentity:
    """Keep bounded hash progress between ticks. Never cache a policy decision."""
    def __init__(self):
        self.entries = {}
        self.cursor = None

    def read(self, proc, path, current):
        now = time.monotonic()
        self.entries = {key: item for key, item in self.entries.items() if item[0] > now}
        key = proc, path
        expires, progress = self.entries.pop(key, (now + 3, {}))
        result = executable_identity(path, current, progress=progress)
        if len(self.entries) >= 16:
            self.entries.pop(next(iter(self.entries)))
        if progress:
            self.entries[key] = (expires, progress)
        return result


def request_minimize(hwnd):
    import win32con
    import win32gui

    win32gui.PostMessage(hwnd, win32con.WM_SYSCOMMAND, win32con.SC_MINIMIZE, 0)


def candidate_path(proc, path, view, app_status):
    if proc.name().casefold() != path.name.casefold() or not selectable(path.name):
        return False
    if not app_status or not app_windows.ordinary_path(path, app_windows.windows_folder()):
        return False
    if default_handler(path):
        return False
    return view.get("mode") == "restricted" or app_status(path.name) == "candidate"


def notice_target(app, decision):
    return app.name if decision == "block" else ("limit", app.name)


def inspect_window(hwnd, active, expected, view, live, app_status, cache):
    import win32gui

    binding = app_windows.resolve(hwnd, expected)
    if not binding:
        return False
    host, pid, proc = binding
    path = Path(proc.exe())
    if not candidate_path(proc, path, view, app_status) or not live():
        return False

    def current():
        return (live() and proc.is_running() and win32gui.GetForegroundWindow() == active
                and app_windows.window_pid(hwnd) == host and (active == hwnd or app_windows.visible(hwnd)))

    version = local_file(path, MAX_EXE_BYTES)

    def eligible():
        return (session_active(expected[1]) and default_input_desktop() and foreground_in_scope(expected)
                and app_windows.still_bound(hwnd, host, pid, expected) and Path(proc.exe()) == path
                and same_file_version(version, local_file(path, MAX_EXE_BYTES)) and current())

    found = cache.read(proc, path, current)
    if not found:
        return False
    app = AppIdentity(**found, role="ordinary")
    return enforce(view, app, eligible, lambda: request_minimize(hwnd), app_status)


def foreground_game(view, live, app_status=None, cache=None):
    import psutil
    import pywintypes
    import win32gui

    errors = (pywintypes.error, OSError, ValueError, psutil.Error)
    cache = cache or ForegroundIdentity()
    try:
        expected = caller()
        active = win32gui.GetForegroundWindow()
        if not active or not live() or not foreground_in_scope(expected):
            return False
        # Recheck the focused window first on every tick, including a restore.
        try:
            result = inspect_window(active, active, expected, view, live, app_status, cache)
        except errors:
            result = False
        if result or view.get("mode") != "restricted" or not live():
            return result
        # Limit work per tick. Rotate through windows already visible behind it.
        for hwnd in app_windows.behind(active, live, cache.cursor)[:4]:
            if not live():
                break
            cache.cursor = hwnd
            try:
                notice = inspect_window(hwnd, active, expected, view, live, app_status, cache)
                if notice:
                    return notice
            except errors:
                continue
        return result
    except errors:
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
        if name is False or (name is None and self.last_name is None and now - self.last_notice < 3):
            return
        self.last_name, self.last_notice = name, now
        if name is None:
            return UNVERIFIED
        if isinstance(name, tuple):
            return "Đã yêu cầu thu nhỏ " + name[1] + " theo giới hạn thời gian hoặc khóa thiết bị."
        self.appeal_name = name
        return f"{name} đã bị bố mẹ chặn. Em có thể báo chặn nhầm trong cửa sổ Trạng thái."

    def popup_event(self, view):
        """A window restriction creates a popup. A quota tick alone does not."""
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
        state = mode, view.get("reason")
        if state != self.mode or now >= self.expiry:
            self.epoch += 1
            self.mode = state
            self.last_name, self.last_notice = None, -10
            self.future = None
            self.cache = ForegroundIdentity()
        limited = mode == "restricted" and view.get("restricted") is True
        if not limited and not (mode in ("allowed", "grace") and self.app_status and view.get("restricted") is False):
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
