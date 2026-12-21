"""Keep Windows DNS bound only while the installed Core has a live managed session."""
import re
import subprocess
import threading
import time
from pathlib import Path


def instance_id(pipe):
    if not re.fullmatch("ogk-report-[0-9a-f]{32}", pipe):
        raise ValueError("a provisioned Cloud Core is required")
    return pipe[11:]


def active_session(expected):
    import win32ts

    try:
        active = [s["SessionId"] for s in win32ts.WTSEnumerateSessions(None, 1, 0)
                  if s["State"] == win32ts.WTSActive]
        return active == [expected] and win32ts.WTSGetActiveConsoleSessionId() == expected
    except Exception:
        return False


class RouteSignal:
    def __init__(self, authorized):
        self.authorized = authorized
        self.previous = None

    def next(self, snapshot, healthy):
        if not healthy or snapshot.mode == "safe_stop" or self.authorized() is not True:
            self.previous = None
            return "release"
        previous, self.previous = self.previous, snapshot
        if previous is None:
            return "apply"
        return "hold" if previous == snapshot else "flush"


class CloudRoute:
    def __init__(self, exe, pipe, session, proxy):
        self.exe = exe
        self.id = instance_id(pipe)
        self.signal = RouteSignal(lambda: active_session(session))
        self.proxy = proxy
        self.child = None
        self.sent = 0
        self.retry = 0
        self.verified_at = None

    @property
    def ready(self):
        stamp = self.verified_at
        return (self.signal.previous is not None and stamp is not None
                and 0 <= time.monotonic() - stamp < 8)

    def _observe(self, child):
        with child.stdout:
            for line in child.stdout:
                if child is self.child:
                    self.verified_at = time.monotonic() if line.strip() == b"active" else None
        if child is self.child:
            self.verified_at = None

    def _launch(self):
        self.child = subprocess.Popen([str(self.exe), self.id], cwd=self.exe.parent,
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
        self.signal.previous = None
        self.verified_at = None
        threading.Thread(target=self._observe, args=(self.child,), daemon=True).start()

    def update(self, healthy):
        now = time.monotonic()
        if now < self.retry:
            return
        if self.child is not None and self.child.poll() is not None:
            self.child.stdin.close()
            self.child = None
            self.verified_at = None
            self.retry = now + 15
            return
        try:
            if self.child is None:
                self._launch()
            instruction = self.signal.next(self.proxy.state(), healthy)
            if instruction == "hold" and now - self.sent < 1:
                return
            self.child.stdin.write((instruction + "\n").encode("ascii"))
            self.child.stdin.flush()
            self.sent = now
        except OSError:
            self.close()
            self.retry = now + 15

    def close(self):
        child, self.child = self.child, None
        self.verified_at = None
        if child is not None:
            try:
                child.stdin.close()
            except OSError:
                pass
            try:
                child.wait(timeout=9)
            except subprocess.TimeoutExpired as error:
                raise RuntimeError("DNS restoration pending") from error


def installed_route(state, pipe, session, proxy):
    from agent.service.core_host import protected_directory, protected_file
    from agent.storage.acl import current_sid, SYSTEM

    if current_sid() != SYSTEM:
        return None
    import win32com.shell.shell as shell
    from win32com.shell import shellcon

    base = Path(shell.SHGetFolderPath(0, shellcon.CSIDL_PROGRAM_FILES, 0, 0)) / "OpenGuardKidsCloudLab"
    if state != base / "Core" / "state":
        return None
    stage = protected_directory(base / "Installer")
    exe = protected_file(stage / "DnsRoute.exe")
    return CloudRoute(exe, pipe, session, proxy)
