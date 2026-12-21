"""Windows browser registration shared by independent app and web checks."""
import ctypes
import sys
from ctypes import wintypes
from pathlib import PureWindowsPath


def default_handler(path):
    """Also recognize other browsers registered as the Windows HTTP/S handler."""
    if sys.platform != "win32":
        return False
    query = ctypes.WinDLL("shlwapi").AssocQueryStringW
    query.argtypes = (wintypes.DWORD, wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR,
                      wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))
    query.restype = wintypes.LONG
    protocol, executable = 0x1000, 2  # ASSOCF_IS_PROTOCOL, ASSOCSTR_EXECUTABLE
    buffer = ctypes.create_unicode_buffer(32768)
    for scheme in ("https", "http"):
        size = wintypes.DWORD(len(buffer))
        if query(protocol, executable, scheme, "open", buffer, ctypes.byref(size)) == 0:
            if PureWindowsPath(buffer.value) == PureWindowsPath(path):
                return True
    return False
