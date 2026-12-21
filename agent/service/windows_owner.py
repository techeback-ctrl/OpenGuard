"""Read-only owner verification. No window content, file access or process control."""
from pathlib import PureWindowsPath
import time

from agent.policy.desktop_apps import selectable
from agent.service.ipc import identity
from shared.events import APP

BROWSERS = frozenset("msedge.exe chrome.exe firefox.exe brave.exe opera.exe vivaldi.exe coccoc.exe "
                     "browser.exe chromium.exe waterfox.exe librewolf.exe arc.exe".split())


def scoped_process(pid, expected, sampled_ns, *, name=False):
    import psutil
    import pywintypes
    import win32api
    import win32con
    import win32security

    try:
        # Hold a query-only handle while checking token and PID lifetime.
        process = win32api.OpenProcess(0x1000, False, pid)
        try:
            token = win32security.OpenProcessToken(process, win32con.TOKEN_QUERY)
            try:
                if identity(token) != expected or win32security.GetTokenInformation(token, win32security.TokenElevation):
                    return None
            finally:
                token.Close()
            proc = psutil.Process(pid)
            observed = time.time_ns() - (time.monotonic_ns() - sampled_ns)
            if proc.create_time() * 1e9 > observed:
                return None
            result = reportable_name(proc.exe()) if name else True
            return result if proc.is_running() else None
        finally:
            process.Close()
    except (OSError, pywintypes.error, psutil.Error, ValueError, OverflowError):
        return None


def reportable_name(path):
    """A report label only. This cannot authorize an app restriction or exemption."""
    image = PureWindowsPath(path)
    name = image.name.lower()
    if not image.is_absolute() or not APP.fullmatch(name):
        return None
    return name if name in BROWSERS or selectable(name) else None
