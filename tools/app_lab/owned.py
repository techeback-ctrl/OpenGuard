"""Native application Lab: only children launched here from a fixed fixture script.

All process references are retained in memory. No arbitrary PID/path input,
system process intervention, privilege elevation, or background persistence.
"""
import hashlib
import os
import queue
import subprocess
import sys
import threading
from contextlib import contextmanager
from pathlib import Path

from agent.policy.app_rules import AppIdentity
from agent.policy.app_controller import AppOutcome
from agent.service.ipc import caller
from agent.time.windows_session import foreground_in_scope

SCRIPT = Path(__file__).with_name("fixture_window.py").resolve()


def executable_hash(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def fixture_identity(role="ordinary"):
    path = Path(sys.executable).resolve()
    return AppIdentity(path.name,executable_hash(path),role)


def foreground_owned(targets):
    """Resolve only a current foreground PID that is already a Lab child."""
    import win32gui
    import win32process

    hwnd = win32gui.GetForegroundWindow()
    if not hwnd or not foreground_in_scope(caller()):
        return None
    _,pid = win32process.GetWindowThreadProcessId(hwnd)
    for target in targets:
        if target.process.pid==pid and target.running():
            return target.identity
    return None


class OwnedWindow:
    def __init__(self,process,identity):
        self.process,self.identity = process,identity

    def running(self):
        return self.process.poll() is None

    def request_close(self):
        if not self.running():
            return False
        self.process.stdin.write("close\n")
        self.process.stdin.flush()
        try:
            return self.process.wait(timeout=4)==0
        except subprocess.TimeoutExpired:
            return False


def wait_ready(process):
    result = queue.Queue()

    def read():
        result.put(process.stdout.readline().strip())

    threading.Thread(target=read,daemon=True).start()
    if result.get(timeout=10)!="ready" or process.poll() is not None:
        raise RuntimeError("fixture window not ready")


@contextmanager
def owned_window(role="ordinary"):
    if sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1" or os.getenv("GITHUB_ACTIONS")!="true":
        raise ValueError("disposable hosted Windows Lab only")
    if caller()[1]<=0:
        raise ValueError("interactive Lab session required")
    identity = fixture_identity(role)
    process = subprocess.Popen([sys.executable,"-I",str(SCRIPT)],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL,text=True,encoding="ascii")
    target = OwnedWindow(process,identity)
    try:
        wait_ready(process)
        yield target
    finally:
        try:
            if target.running():
                try:
                    target.request_close()
                except (OSError,ValueError):
                    pass
            # Test cleanup only: terminate our own child if cooperative exit failed.
            if target.running():
                process.terminate()
                process.wait(timeout=5)
        finally:
            process.stdin.close()
            process.stdout.close()

@contextmanager
def admitted_window(controller,role="ordinary"):
    """Launch gate for this one fixed Lab program, not a Windows-wide hook."""
    identity = fixture_identity(role)
    outcome = controller.admission(identity)
    if outcome.state!="not_restricted":
        yield outcome,None
        return
    with owned_window(role) as target:
        if target.identity != identity:
            yield AppOutcome("unavailable", "target_unavailable"), None
            return
        fresh = controller.admission(identity)
        if fresh.state == "launch_denied":
            fresh = controller.reconcile(identity, target)
        yield fresh, target if fresh.state == "not_restricted" else None
