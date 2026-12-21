"""Inspect both Windows icon slots of our disposable Tk windows, without a Service."""
import sys
from unittest.mock import Mock

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Win32 Tk icons")


def check_pixels(handle, size):
    import win32gui as gui
    import win32con as con

    assert handle, "missing window icon"
    screen = gui.GetDC(0)
    dc = gui.CreateCompatibleDC(screen)
    bitmap = gui.CreateCompatibleBitmap(screen, size, size)
    previous = gui.SelectObject(dc, bitmap)
    try:
        gui.DrawIconEx(dc, 0, 0, handle, size, size, 0, 0, con.DI_NORMAL)
        pixel = gui.GetPixel(dc, size//4, size//3)
        red, green, blue = pixel & 255, (pixel >> 8) & 255, (pixel >> 16) & 255
        assert blue > 160 and red < 60 and 70 < green < 150, (red, green, blue)
        assert gui.GetPixel(dc, 0, 0) == 0
    finally:
        gui.SelectObject(dc, previous)
        gui.DeleteObject(bitmap)
        gui.DeleteDC(dc)
        gui.ReleaseDC(0, screen)


def check_window(window, *, inherited=False):
    import ctypes
    import win32gui as gui
    import win32con as con

    get_class = ctypes.WinDLL("user32").GetClassLongPtrW
    get_class.argtypes = (ctypes.c_void_p, ctypes.c_int)
    get_class.restype = ctypes.c_void_p
    window.update()
    hwnd = gui.GetParent(window.winfo_id())
    for kind, size in ((0, 16), (1, 32)):
        handle = gui.SendMessage(hwnd, con.WM_GETICON, kind, 0)
        if inherited and not handle:
            handle = get_class(hwnd, -34 if kind == 0 else -14)
        check_pixels(handle, size)


def test_product_uses_blue_shield_on_taskbar_and_preview(monkeypatch):
    import tkinter as tk
    from agent.tray import product

    def inspect(root, clients, dashboard):
        try:
            check_window(root)
            root.withdraw()
            root.update()
            root.deiconify()
            check_window(root)
            check_window(tk.Toplevel(root), inherited=True)
        finally:
            root.destroy()
        return Mock()

    monkeypatch.setattr(sys, "argv", ["ogk", "--service", "OpenGuardKidsLab"])
    monkeypatch.setattr(product, "require_standard_user", Mock())
    monkeypatch.setattr(product, "clients_for", Mock())
    monkeypatch.setattr(product, "DashboardProcess", Mock())
    monkeypatch.setattr(product, "ProductWindow", inspect)
    product.main()
