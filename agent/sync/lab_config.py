"""Offline checks for administrator-supplied public Lab configuration."""
import csv
import os
import stat
from datetime import datetime, timezone
from pathlib import Path

from cryptography import x509
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives.serialization import Encoding

from shared.events import domain_allowlist

MAX_PEM = 64 * 1024


def local_path(value):
    if not isinstance(value, (str, Path)) or str(value).replace("\\", "/").startswith("//"):
        raise ValueError("explicit local Lab path required")
    path = Path(value)
    if not path.is_absolute() or ".." in path.parts or "\0" in str(path):
        raise ValueError("explicit local Lab path required")
    if os.name == "nt":
        import win32file

        reserved = getattr(os.path, "isreserved", lambda part: Path(part).is_reserved())
        if (any(":" in part or reserved(part) for part in path.parts[1:])
                or win32file.GetDriveType(path.anchor) != 3):  # DRIVE_FIXED
            raise ValueError("local Lab drive required")
    return path


def checked_stat(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("unexpected Lab link")
    return info


def existing_directory(path):
    try:
        info = checked_stat(path)
    except FileNotFoundError:
        return False
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError("expected Lab directory")
    return True


def inspect_state(root):
    """Walk parents in order before probing descendants. Never follow a redirected store."""
    try:
        for directory in (*reversed(root.parents), root):
            if not existing_directory(directory):
                return False, False
        runtime = existing_directory(root/"runtime")
        if not existing_directory(root/"credentials"):
            return runtime, False
        try:
            info = checked_stat(root/"credentials"/"credentials.db")
        except FileNotFoundError:
            return runtime, False
    except OSError:
        raise ValueError("cannot inspect protected Lab storage") from None
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("unexpected Lab credential store")
    return runtime, True


def public_file(value):
    path = local_path(value)
    try:
        for parent in reversed(path.parents):
            if not stat.S_ISDIR(checked_stat(parent).st_mode):
                raise ValueError
        info = checked_stat(path)
        if path.is_symlink() or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError
    except (OSError, ValueError):
        raise ValueError("explicit Lab CA file required") from None
    return path, info


def public_chain(value):
    path, before = public_file(value)
    if not 0 < before.st_size <= MAX_PEM:
        raise ValueError("unexpected Lab certificate size")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        if not os.path.samestat(before, opened) or opened.st_nlink != 1:
            raise ValueError("Lab certificate file changed")
        raw = stream.read(MAX_PEM + 1)
        after = os.fstat(stream.fileno())
    if (len(raw) != before.st_size or before.st_mtime_ns != after.st_mtime_ns
            or after.st_nlink != 1 or not os.path.samestat(after, checked_stat(path))):
        raise ValueError("Lab certificate file changed")
    chain = x509.load_pem_x509_certificates(raw)
    remaining = raw.replace(b"\r\n", b"\n").strip()
    for cert in chain:
        block = cert.public_bytes(Encoding.PEM).strip()
        if not remaining.startswith(block):
            raise ValueError("unexpected Lab certificate data")
        remaining = remaining[len(block):].lstrip()
    if remaining or not chain:
        raise ValueError("unexpected Lab certificate data")
    return chain


def public_certificate(value):
    chain = public_chain(value)
    if len(chain) != 1:
        raise ValueError("one public Lab certificate required")
    return chain[0]


def validate_ca(path):
    try:
        cert = public_certificate(path)
        now = datetime.now(timezone.utc)
        if not cert.not_valid_before_utc <= now < cert.not_valid_after_utc:
            raise ValueError
        if not cert.extensions.get_extension_for_class(x509.BasicConstraints).value.ca:
            raise ValueError
        try:
            usage = cert.extensions.get_extension_for_class(x509.KeyUsage).value
        except x509.ExtensionNotFound:
            return cert
        if not usage.key_cert_sign:
            raise ValueError
        return cert
    except (OSError, ValueError, UnsupportedAlgorithm, x509.ExtensionNotFound, x509.DuplicateExtension):
        raise ValueError("invalid public Lab CA file") from None


def checked_domains(domains):
    if not isinstance(domains, (tuple, list, set, frozenset)):
        raise ValueError("explicit Lab domain list required")
    return domain_allowlist(tuple(domains))


def validate_dns(upstream):
    if upstream is not None:
        from agent.dns.proxy import validate_endpoint
        from shared.domain_categories import load_catalog

        if upstream != ("windows", 53):
            validate_endpoint(upstream)
        try:
            load_catalog()
        except (csv.Error, OSError, ValueError):
            raise ValueError("invalid Lab domain catalog") from None
