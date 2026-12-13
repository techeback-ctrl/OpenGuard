"""T009/T020. Interactive, authorized Windows Client VM only. No SCM or network changes."""
import errno
import hashlib
import io
import os
from pathlib import Path
import re
import stat
import sys
from zipfile import ZipFile

import pytest

from agent.tray.child_dashboard import require_standard_user
from tools import lab_setup as setup
from tools.windows_lab_dns import dns_watch


def authorized_fixture():
    return (sys.platform == "win32" and sys.getwindowsversion().product_type == 1
            and os.getenv("OGK_WINDOWS_LAB") == "1" and bool(os.getenv("OGK_LAB_UI_SETUP"))
            and bool(os.getenv("OGK_LAB_UI_SHA256")))


def checked_payload(path, expected):
    if not path.is_absolute() or path.drive.startswith("\\\\"):
        raise ValueError("Use a local installer file")
    setup.check_parent(path)
    if setup.attributes(path) != "file":
        raise ValueError("Expected a regular installer file")
    if not re.fullmatch("[0-9a-f]{64}", expected):
        raise ValueError("Expected the external installer digest")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Installer digest mismatch")
    tools = Path(setup.__file__).parent
    with ZipFile(io.BytesIO(raw)) as archive:
        for member, name in (("ogk_setup_core.py", "lab_setup.py"),
                             ("ogk_setup_layout.py", "lab_setup_layout.py"),
                             ("ogk_setup_ui.py", "lab_setup_ui.py")):
            if archive.read(member) != (tools / name).read_bytes():
                raise ValueError("Use the checkout matching the installer")
        payload = archive.read("payload.zip")
        digest = hashlib.sha256(payload).hexdigest()
        entry = f'from ogk_setup_ui import main\nraise SystemExit(main("{digest}"))\n'
        if archive.read("__main__.py") != entry.encode():
            raise ValueError("Unexpected setup entry point")
    return setup.read_kit(payload, digest)


def interrupt_copy(root, data, monkeypatch):
    write = setup.materialize
    writes = []

    def interrupt(base, name, raw):
        if base == root / setup.SITE:
            if writes:
                raise OSError(errno.ENOSPC, "synthetic interruption")
            writes.append(name)
        write(base, name, raw)

    with monkeypatch.context() as patch:
        patch.setattr(setup, "materialize", interrupt)
        with pytest.raises(OSError) as error:
            setup.install(root, data)
        assert error.value.errno == errno.ENOSPC
    assert len(writes) == 1 and not root.exists()


def try_read_only_receipt(root, data):
    before = setup.verify(root, trusted=data)
    receipt = root / setup.RECEIPT
    original = receipt.lstat()
    assert not original.st_file_attributes & stat.FILE_ATTRIBUTE_READONLY
    receipt.chmod(stat.S_IREAD)
    try:
        assert receipt.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY
        with pytest.raises(setup.ReadOnlySetupFile):
            setup.uninstall(root, trusted=data)
        assert setup.verify(root, trusted=data) == before
    finally:
        if setup.attributes(receipt) == "file" and os.path.samestat(receipt.lstat(), original):
            receipt.chmod(stat.S_IWRITE)


def try_shared_file(root, data):
    """Hold only our fixture's config readable, without sharing delete access."""
    import win32con
    import win32file

    before = setup.verify(root, trusted=data)
    path = root / "pyvenv.cfg"
    handle = win32file.CreateFile(str(path), win32con.GENERIC_READ,
                                  win32con.FILE_SHARE_READ | win32con.FILE_SHARE_WRITE,
                                  None, win32con.OPEN_EXISTING, win32con.FILE_ATTRIBUTE_NORMAL, None)
    try:
        assert setup.verify(root, trusted=data) == before
        with pytest.raises(OSError) as error:
            setup.uninstall(root, trusted=data)
        assert error.value.winerror == 32
        assert setup.verify(root, trusted=data) == before
    finally:
        handle.Close()


@pytest.mark.skipif(not authorized_fixture(), reason="authorized Windows Client with verified UI kit only")
def test_private_runtime_install_interruption_retry_and_uninstall(tmp_path, monkeypatch):
    setup.require_client()
    require_standard_user()
    root = tmp_path / "Góc của em"
    if not root.drive or root.drive.startswith("\\\\"):
        pytest.fail("Use a dedicated local test directory")
    setup.check_parent(root)
    data = checked_payload(Path(os.environ["OGK_LAB_UI_SETUP"]), os.environ["OGK_LAB_UI_SHA256"].lower())
    assert not root.exists() and not list(tmp_path.iterdir())
    install_cycle(root, data, monkeypatch)
    assert not root.exists() and not list(tmp_path.iterdir())


def install_cycle(root, data, monkeypatch):
    with dns_watch("client") as dns:
        interrupt_copy(root, data, monkeypatch)
        dns.check("interruption")
        setup.install(root, data)
        try:
            dns.check("installed")
            setup.check_runtime(root, trusted=data)
            dns.check("checked")
            try_read_only_receipt(root, data)
            dns.check("read-only")
            try_shared_file(root, data)
            dns.check("shared")
        finally:
            setup.uninstall(root, trusted=data)
