"""OpenGuard Kids shield. Build a native 32-bit icon without external assets."""
import ctypes
from ctypes import wintypes
from functools import lru_cache
import struct
import sys
import zlib


def _pixel(x, y):
    # A white tick and inset blue shield on a transparent 32-unit grid.
    dx = abs(x - 16)
    if dx > 14 or y < 1 + dx * .32 or y > 31 - dx * .54 - .32 * max(0, dx - 7)**2:
        return None
    if dx > 12.8 or y < 2.3 + dx * .32 or y > 29.5 - dx * .54 - .32 * max(0, dx - 6)**2:
        return (232, 246, 255)
    if (abs(y - x - 7) <= 2.8 and 21 <= x + y <= 36.8 or
            abs(y + x - 34) <= 2.8 and -16 <= y - x <= 9.8):
        return (255, 255, 255)
    return (23, 89, 183) if x >= 16 else (30, 115, 218)


def _sample(x, y, scale):
    red = green = blue = alpha = 0
    for sy in range(4):
        for sx in range(4):
            rgb = _pixel((x + (sx + .5) / 4) * scale, (y + (sy + .5) / 4) * scale)
            if rgb:
                red += rgb[0]
                green += rgb[1]
                blue += rgb[2]
                alpha += 255
    return bytes((blue // 16, green // 16, red // 16, alpha // 16))


@lru_cache(maxsize=6)
def icon_resource(size):
    if not 16 <= size <= 128:
        raise ValueError("Unsupported icon size")
    pixels = bytearray()
    stride = ((size + 31) // 32) * 4
    mask = bytearray(stride * size)
    for row in range(size):
        for x in range(size):
            bgra = _sample(x, size - row - 1, 32 / size)
            pixels.extend(bgra)
            if not bgra[3]:
                mask[row * stride + x // 8] |= 128 >> (x % 8)
    header = struct.pack("<IiiHHIIiiII", 40, size, 2 * size, 1, 32, 0, len(pixels), 0, 0, 0, 0)
    return header + pixels + mask


def _chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


@lru_cache(maxsize=6)
def _shield_png(size):
    """Tk accepts PNG in memory. Convert the tray bitmap from premultiplied BGRA."""
    bitmap = icon_resource(size)
    rows = bytearray()
    for y in reversed(range(size)):
        rows.append(0)  # unfiltered PNG scanline
        for x in range(size):
            b, g, r, a = struct.unpack_from("4B", bitmap, 40 + (y * size + x) * 4)
            if a:
                rows.extend((r * 255 // a, g * 255 // a, b * 255 // a, a))
            else:
                rows.extend((0, 0, 0, 0))
    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header)
            + _chunk(b"IDAT", zlib.compress(rows)) + _chunk(b"IEND", b""))


def application_window():
    """Use the same identity for Status and its separate dashboard process."""
    import tkinter as tk

    if sys.platform == "win32":
        set_id = ctypes.WinDLL("shell32").SetCurrentProcessExplicitAppUserModelID
        set_id.argtypes = [wintypes.LPCWSTR]
        set_id.restype = ctypes.c_long
        set_id("OpenGuard.Kids.Desktop")
    root = tk.Tk()
    # Let Tk own the icons for the lifetime of this interpreter, including
    # future Toplevel dialogs. This also works when launched from ui.pyz.
    images = [root.tk.call("image", "create", "photo", "-data", _shield_png(size))
              for size in (32, 16, 24, 48, 64)]
    root.iconphoto(True, *images)   # class defaults for child windows
    root.iconphoto(False, *images)  # explicit WM_GETICON handles on the taskbar window
    return root


def create_icon():
    user = ctypes.WinDLL("user32", use_last_error=True)
    size = max(16, min(128, user.GetSystemMetrics(49)))  # SM_CXSMICON
    data = icon_resource(size)
    create = user.CreateIconFromResourceEx
    create.argtypes = (ctypes.c_char_p, wintypes.DWORD, wintypes.BOOL, wintypes.DWORD,
                       ctypes.c_int, ctypes.c_int, wintypes.UINT)
    create.restype = wintypes.HICON
    handle = create(data, len(data), True, 0x00030000, size, size, 0)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    return handle
