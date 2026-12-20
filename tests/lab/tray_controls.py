"""Windows GUI controls with real handles, no tray registration, service, IPC or input."""
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace
from unittest.mock import Mock, patch

import win32gui

from agent.service.setup_ipc import UNAVAILABLE
from agent.tray.brand import create_icon
from agent.tray.product import ProductWindow
from agent.tray.tray_info import VERSION

PAIRED = dict(UNAVAILABLE, runtime="running", state="connected", heartbeat="online",
              paired=True, device_id="412e5159-bf41-4cef-ad42-d324bf0814e7")


def verify_menu(ui):
    with patch.object(tk.Menu, "tk_popup") as popup:
        ui.show_menu((20, 20))
        popup.assert_called_once_with(20, 20)
        assert ui.menu.index("end") == 3
        assert ui.menu.entrycget(1, "state") == "disabled"
        ui.menu.invoke(1)
        ui.dashboard.open.assert_not_called()
        ui.child_button.state(("!disabled",))
        ui.show_menu((21, 20))
        assert ui.menu.entrycget(1, "state") == "normal"
        ui.menu.invoke(1)
        ui.dashboard.open.assert_called_once_with()
        ui.menu.invoke(2)
        assert ui.info.kind == "connection" and "Chưa xác minh" in ui.info.lines[0]["text"]
        ui.info.refresh(PAIRED)
        assert "Đã xác nhận kết nối" in ui.info.lines[1]["text"]
        ui.info.refresh(UNAVAILABLE)
        assert "Đã xác nhận kết nối" not in ui.info.lines[1]["text"]
        ui.menu.invoke(3)
        assert ui.info.kind == "version" and VERSION in ui.info.lines[1]["text"]
        ui.info.window.destroy()
        ui.menu.invoke(3)
        assert ui.info.window.winfo_exists()


def main():
    handle = create_icon()
    assert handle
    win32gui.DestroyIcon(handle)
    root = tk.Tk()
    root.withdraw()
    try:
        ui = ProductWindow.__new__(ProductWindow)
        ui.window, ui.closed, ui.menu, ui.info = root, False, None, None
        ui.setup = SimpleNamespace(model=UNAVAILABLE)
        ui.dashboard, ui.dashboard_notice = Mock(), ttk.Label(root)
        ui.child_button = ttk.Button(root, state="disabled")
        verify_menu(ui)
        print("Native shield, menu commands and live information windows OK")
    finally:
        root.destroy()


if __name__ == "__main__":
    main()
