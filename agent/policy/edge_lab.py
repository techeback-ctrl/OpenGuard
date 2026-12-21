"""Explicitly launched Windows Lab player. No access to existing browser profiles."""
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from agent.policy.app_rules import AppIdentity
from agent.policy.web_sessions import media_permission, reconcile_media


class EdgeLabPlayer:
    host = "www.youtube.com"

    def __init__(self, state):
        self.state = state
        self._process = self._profile = None

    def start(self):
        if self._process is not None or media_permission(self.host, self.state()) != "allow":
            return False
        edge = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
        with edge.open("rb") as source:
            self.identity = AppIdentity(edge.name, hashlib.file_digest(source, "sha256").hexdigest(), "ordinary")
        self._profile = TemporaryDirectory(prefix="OGK-Edge-Lab-", ignore_cleanup_errors=True)
        if media_permission(self.host, self.state()) != "allow":
            self._profile.cleanup()
            return False
        self._process = subprocess.Popen([
            str(edge), "--user-data-dir=" + self._profile.name, "--no-first-run",
            "--disable-background-mode", "--app=https://www.youtube.com/watch?v=aqz-KE-bpKQ",
        ])
        return True

    def running(self):
        return self._process is not None and self._process.poll() is None

    @property
    def process(self):
        return self._process

    def cleanup(self):
        if self._profile and not self.running():
            self._profile.cleanup()

    def windows(self):
        import win32gui
        import win32process

        handles = []

        def collect(hwnd, _):
            if win32process.GetWindowThreadProcessId(hwnd)[1] == self._process.pid:
                if win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "Chrome_WidgetWin_1":
                    handles.append(hwnd)
            return True

        if self.running():
            win32gui.EnumWindows(collect, None)
        return handles

    def request_close(self):
        import win32con
        import win32gui
        import win32process

        handles = self.windows()
        if len(handles) != 1:
            return False
        hwnd = handles[0]
        if not self.running() or win32process.GetWindowThreadProcessId(hwnd)[1] != self._process.pid:
            return False
        win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
        try:
            self._process.wait(timeout=4)
        except subprocess.TimeoutExpired:
            return False
        self.cleanup()
        return True

    def poll(self):
        return reconcile_media(self.host, self, self.state)
