"""Negative controls for offline candidate verification."""
import hashlib
import io
import zipfile

import pytest

from tools.release.client_delivery_check import inventory, digest


def archive(entries):
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as package:
        for name, data in entries:
            package.writestr(name, data)
    return zipfile.ZipFile(raw)


def test_digest_is_exact():
    assert digest(b"abc") == hashlib.sha256(b"abc").hexdigest()


@pytest.mark.filterwarnings("ignore:Duplicate name:UserWarning")
@pytest.mark.parametrize("change", ["modified", "missing", "unexpected", "duplicate", "receipt", "renamed"])
def test_inventory_rejects_invalid_delivery(change):
    receipt = (digest(b"original") + "  file.exe\r\n").encode()
    entries = [("file.exe", b"original"), ("SHA256SUMS", receipt)]
    with archive(entries) as package:
        inventory(package, digest(receipt), {"file.exe"})
    if change == "modified":
        entries[0] = ("file.exe", b"replacement")
    elif change == "missing":
        entries.pop(0)
    elif change == "unexpected":
        entries.append(("../extra", b"unsafe"))
    elif change == "duplicate":
        entries.append(entries[0])
    elif change == "receipt":
        entries[1] = ("SHA256SUMS", receipt + b"\n")
    else:
        entries[0] = ("FILE.exe", b"original")
    with archive(entries) as package, pytest.raises(ValueError):
        inventory(package, digest(receipt), {"file.exe"})
