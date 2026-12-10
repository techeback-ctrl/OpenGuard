"""Windows user-scoped DPAPI; explicit purpose separation and no plaintext fallback."""
import sys

from shared.policy import valid_key

PREFIX = b"OGK-DPAPI-V1\0"


def entropy(purpose):
    if not isinstance(purpose, str) or not 1 <= len(purpose) <= 128 or not purpose.isascii():
        raise ValueError("explicit key purpose required")
    return PREFIX+purpose.encode("ascii")


def protect_key(key, purpose):
    if sys.platform != "win32" or not valid_key(key):
        raise ValueError("Windows and a 256-bit key required")
    import win32crypt

    return win32crypt.CryptProtectData(key, "OpenGuard Kids protected key",
                                     entropy(purpose), None, None, 1)


def unprotect_key(blob, purpose):
    if sys.platform != "win32" or not isinstance(blob, bytes) or not 1 <= len(blob) <= 16384:
        raise ValueError("invalid Windows key blob")
    import win32crypt
    import pywintypes

    try:
        _, key = win32crypt.CryptUnprotectData(blob, entropy(purpose), None, None, 1)
    except pywintypes.error:
        raise ValueError("DPAPI key unavailable") from None
    if not valid_key(key):
        raise ValueError("invalid decrypted key")
    return key
