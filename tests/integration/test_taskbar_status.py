"""Explicit Windows lab check with a standalone window, no service or user data."""
import os
import sys

import pytest


@pytest.mark.skipif(sys.platform != "win32" or os.getenv("OGK_TASKBAR_TEST") != "1",
                    reason="requires interactive Windows lab")
def test_resident_entry_in_real_explorer():
    import tkinter as tk
    from agent.tray.notification import NotificationIcon
    from agent.tray.product import ProductWindow
    from agent.tray.setup import StartupNotice

    root = tk.Tk()
    root.geometry("680x280")
    root.title("OpenGuard · Kiểm thử nút X")
    status = ProductWindow.__new__(ProductWindow)
    status.window, status.startup = root, StartupNotice(root)
    status.closed = status.notice_shown = False
    status.icon = NotificationIcon(resident=True)
    try:
        root.update()
        assert status.icon.visible()
        status.hide_to_tray()
        root.update()
        assert root.state() == "withdrawn" and status.visible()
        assert not status.icon.poll()
        assert root.state() == "withdrawn"
    finally:
        status.icon.close()
        root.destroy()


@pytest.mark.skipif(sys.platform != "win32" or os.getenv("OGK_TASKBAR_TEST") != "1",
                    reason="requires interactive Windows lab")
def test_minimized_status_survives_missing_tray():
    import tkinter as tk
    from types import SimpleNamespace
    from unittest.mock import Mock
    from agent.time.windows_session import visible_window
    from agent.tray.product import ProductWindow
    from agent.tray.setup import StartupNotice

    root = tk.Tk()
    try:
        root.title("OpenGuard · Kiểm thử thu nhỏ")
        root.geometry("680x280")
        status = ProductWindow.__new__(ProductWindow)
        status.window, status.startup = root, StartupNotice(root)
        status.closed = status.notice_shown = False
        status.icon = SimpleNamespace(ready=False, stopped=True, poll=lambda: False,
                                     take_menu=lambda: None, notify=lambda text: False)
        status.dashboard = SimpleNamespace(reap=lambda: None)
        status.app_picker, status.icon_notice, status.retry_icon = None, Mock(), Mock()
        root.update()
        assert status.startup.visible()
        status.notice_shown = True
        status.icon.visible = lambda: False
        root.iconify()
        root.update()
        status.tick()
        status.show_block_notice()
        root.update()
        assert root.state() == "iconic" and status.visible()
        assert visible_window(root.winfo_id(), include_minimized=True)
        assert not visible_window(root.winfo_id())
        status.icon.visible = lambda: True
        status.hide_to_tray()
        root.update()
        assert root.state() == "withdrawn" and status.visible()
        status.icon.visible = lambda: False
        status.show_block_notice()
        root.update()
        assert root.state() == "withdrawn"
        assert not status.visible() and not visible_window(root.winfo_id(), include_minimized=True)
        root.after_cancel(status.job)
    finally:
        root.destroy()
