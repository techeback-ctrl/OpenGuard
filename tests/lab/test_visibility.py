"""T007/T018: interactive Client-only check, solely our synthetic notification icon."""
import os
import platform
import sys
import time
from types import SimpleNamespace

import pytest

from agent.tray.child_dashboard import require_standard_user
from agent.tray.notification import NotificationIcon, VisibleSampler
from agent.tray.setup import StartupNotice


def client_lab():
    if sys.platform != "win32" or os.environ.get("OGK_WINDOWS_LAB") != "1":
        return False
    win = sys.getwindowsversion()
    return (win.major == 10 and win.product_type == 1 and win.build >= 10240
            and platform.machine().lower() in ("x86_64", "amd64") and sys.maxsize > 2**32)


def wait_icon(window, icon, expected, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        window.update()
        icon.poll()
        if icon.ready is expected:
            return
        time.sleep(.05)
    pytest.fail("Lab taskbar did not reach the expected notification state")


@pytest.mark.skipif(not client_lab(), reason="authorized Windows 10/11 x64 interactive Client Lab only")
def test_notice_reflows_before_sampling_and_when_status_reopens():
    require_standard_user()
    import tkinter as tk

    window = tk.Tk()
    window.title("OpenGuard Kids · Kiểm tra thông báo trong Lab")
    try:
        notice = StartupNotice(window)
        calls = []
        signal = SimpleNamespace(read=lambda: calls.append(True) or {"visible": True})
        sampler = VisibleSampler(signal, SimpleNamespace(visible=lambda: True), notice)
        assert not sampler.read()["visible"] and not calls
        for geometry in ("660x560", "420x480", "850x680"):
            window.geometry(geometry)
            window.update()
            assert notice.visible() and sampler.read()["visible"]
            assert notice.title.cget("text") == notice.OPEN
            assert notice.body.cget("text") == notice.DETAILS
        window.withdraw()
        window.update()
        assert not sampler.read()["visible"] and len(calls) == 3
        window.deiconify()
        window.update()
        assert sampler.read()["visible"] and len(calls) == 4
        notice.body.destroy()
        assert not sampler.read()["visible"] and len(calls) == 4
    finally:
        window.destroy()


@pytest.mark.skipif(not client_lab(), reason="authorized Windows 10/11 x64 interactive Client Lab only")
def test_remove_only_own_icon_while_taskbar_stays_running():
    require_standard_user()
    import tkinter as tk
    import win32gui

    window = tk.Tk()
    window.title("OpenGuard Kids · Kiểm tra hiển thị trong Lab")
    tk.Label(window, text="Đang thử biểu tượng OGK. Không đo hoạt động hay hạn chế truy cập.").pack(padx=24, pady=24)
    window.update()
    icon = None
    try:
        icon = NotificationIcon()
        wait_icon(window, icon, True, 5)
        callbacks = []

        def synthetic():
            callbacks.append(True)
            return {"visible": True, "foreground": False, "locked": False,
                    "idle_sec": 300, "sampled_ns": time.monotonic_ns()}

        sampler = VisibleSampler(SimpleNamespace(read=synthetic), icon)
        assert sampler.read()["visible"]
        taskbar = icon.shell
        win32gui.Shell_NotifyIcon(win32gui.NIM_DELETE, (icon.hwnd, 0))
        wait_icon(window, icon, False, 1.5)
        assert taskbar and win32gui.FindWindow("Shell_TrayWnd", None) == taskbar
        assert not sampler.read()["visible"] and callbacks == [True]
        wait_icon(window, icon, True, 5)
        assert icon.visible() and sampler.read()["visible"] and callbacks == [True, True]
    finally:
        if icon is not None:
            icon.close()
        window.destroy()
