"""T009/T020. Simulate file-sharing conflicts in an owned, disposable UI installation."""
import ctypes
from ctypes import wintypes
import errno
import os
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

from tools import lab_setup as setup
from test_lab_setup import fake_runtime, payload, trusted_venv
from test_setup_preflight import ui
from test_setup_recovery import install, retry, snapshot


def busy():
    error = PermissionError(errno.EACCES, "private-location")
    error.winerror = 32
    return error


@pytest.mark.parametrize("target", ["", "Scripts", "pyvenv.cfg", "Scripts/python.exe",
                                    setup.SITE + "agent/tray/product.py", setup.SITE + "fixture/__init__.py"])
def test_busy_entry_preserves_entire_tree_before_first_unlink(tmp_path, monkeypatch, target):
    root = tmp_path / "Góc của em"
    install(root)
    before, checked, removed = snapshot(root), [], []
    native = Path.unlink

    def probe(path, directory):
        assert directory == path.is_dir()
        checked.append(path)
        if path == root / target:
            raise busy()

    def unlink(path, *args, **kwargs):
        removed.append(path)
        if path == root / target:
            raise busy()
        return native(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(setup, "probe_removal", probe, raising=False)
        patch.setattr(Path, "unlink", unlink)
        patch.setattr(setup, "probe_runtime", lambda _: None)
        setup.check_runtime(root, trusted=payload())
        assert not checked
        with pytest.raises(PermissionError):
            setup.uninstall(root, trusted=payload())
        assert not removed and root / target in checked
        assert snapshot(root) == before
    setup.uninstall(root, trusted=payload())
    retry(root)


def test_interrupted_install_probes_before_rollback(tmp_path, monkeypatch):
    root = tmp_path / "Lab"
    before = {}

    def fail(folder):
        before.update(snapshot(folder))
        raise RuntimeError("probe failed")

    def locked(path, directory):
        if path == root / "pyvenv.cfg":
            raise busy()

    monkeypatch.setattr(setup, "probe_removal", locked, raising=False)
    with pytest.raises(PermissionError):
        setup.install(root, payload(), provision=fake_runtime, probe=fail)
    assert setup.RECEIPT not in {str(key) for key in before}
    assert before and snapshot(root) == before


def interrupt_second_file(patch, root, fault, attempts):
    unlink = Path.unlink

    def interrupt(path, *args, **kwargs):
        if root not in path.parents:
            return unlink(path, *args, **kwargs)
        attempts.append(path)
        if len(attempts) == 2:
            if fault == "extra":
                (root / "notes.txt").write_bytes(b"keep")
            if fault == "changed":
                (root / "pyvenv.cfg").write_bytes(b"preserve")
            if fault == "missing":
                unlink(root / "Scripts/pythonw.exe")
            if fault == "denied":
                raise PermissionError("private-location")
            raise busy()
        if fault == "persistent" and len(attempts) > 2:
            raise busy()
        return unlink(path, *args, **kwargs)

    patch.setattr(Path, "unlink", interrupt)


def test_one_late_sharing_conflict_can_finish_in_same_removal(tmp_path, monkeypatch):
    root, attempts = tmp_path / "Lab", []
    install(root)
    with monkeypatch.context() as patch:
        interrupt_second_file(patch, root, "once", attempts)
        setup.uninstall(root, trusted=payload())
    assert not root.exists() and attempts[0] != attempts[1] == attempts[2]
    retry(root)


def check_partial_ui(ui, error):
    from concurrent.futures import Future
    from unittest.mock import Mock

    screen = object.__new__(ui.SetupWindow)
    screen.buttons, screen.notice, screen.future = [Mock()], Mock(), Future()
    screen.future.set_exception(error)
    screen.poll()
    message = screen.notice.configure.call_args.kwargs["text"].lower()
    assert "chưa hoàn tất" in message and "quản trị viên" in message and "giữ nguyên" in message
    assert "thử lại" not in message and "private-location" not in message


@pytest.mark.parametrize("fault", ["persistent", "extra", "changed", "missing", "denied"])
def test_no_resume_from_an_incomplete_or_changed_tree(tmp_path, monkeypatch, fault, ui):
    root, attempts = tmp_path / "Lab", []
    install(root)
    with monkeypatch.context() as patch:
        interrupt_second_file(patch, root, fault, attempts)
        with pytest.raises(setup.PartialRemovalError) as caught:
            setup.uninstall(root, trusted=payload())
    check_partial_ui(ui, caught.value)
    assert len(attempts) == (3 if fault == "persistent" else 2)
    remaining = snapshot(root)
    assert setup.RECEIPT in {str(key) for key in remaining}
    assert not attempts[0].exists() and attempts[1].exists()
    with pytest.raises(ValueError):
        setup.uninstall(root, trusted=payload())
    assert snapshot(root) == remaining


@pytest.mark.parametrize("kind", ["receipt", "root", "directory"])
def test_failure_at_end_is_not_reported_as_retryable_before_removal(tmp_path, monkeypatch, kind, ui):
    root = tmp_path / "Lab"
    install(root)
    target = {"directory": root / "Scripts", "root": root, "receipt": root / setup.RECEIPT}[kind]
    attr = "unlink" if kind == "receipt" else "rmdir"
    native, attempts = getattr(Path, attr), []

    def fail(path, *args, **kwargs):
        if path == target:
            attempts.append(True)
            raise busy()
        return native(path, *args, **kwargs)

    monkeypatch.setattr(Path, attr, fail)
    with pytest.raises(setup.PartialRemovalError) as caught:
        setup.uninstall(root, trusted=payload())
    check_partial_ui(ui, caught.value)
    assert len(attempts) == (2 if kind == "directory" else 1)
    assert target.exists()


@pytest.fixture
def fake_windows(monkeypatch):
    calls, closed = [], []

    def create(*args):
        calls.append(args)
        return 987

    def close(handle):
        closed.append(handle.value)
        return True

    kernel = SimpleNamespace(CreateFileW=create, CloseHandle=close)
    monkeypatch.setattr(ctypes, "WinDLL", lambda *a, **kw: kernel, raising=False)
    monkeypatch.setattr(ctypes, "get_last_error", lambda: 32, raising=False)
    monkeypatch.setattr(ctypes, "WinError", lambda code: busy(), raising=False)
    return calls, closed, kernel


@pytest.mark.parametrize("directory", [True, False])
def test_windows_probe_only_requests_delete_access_and_releases_handle(fake_windows, directory):
    calls, closed, _ = fake_windows
    setup.windows_probe("fixture", directory)
    flags = 0x00200000 | (0x02000000 if directory else 0)
    assert calls == [("fixture", 0x00010000, 7, None, 3, flags, None)]
    assert closed == [987]


def test_windows_probe_failure_never_closes_an_invalid_handle(fake_windows):
    _, closed, kernel = fake_windows
    kernel.CreateFileW = lambda *args: wintypes.HANDLE(-1).value
    with pytest.raises(PermissionError) as caught:
        setup.windows_probe("fixture", False)
    assert caught.value.winerror == 32 and not closed


def test_windows_removal_checks_delete_on_exclusive_receipt(fake_windows, monkeypatch):
    calls, closed, _ = fake_windows
    monkeypatch.setattr(os, "O_BINARY", 0x8000, raising=False)
    monkeypatch.setattr(os, "O_NOINHERIT", 0x80, raising=False)
    monkeypatch.setitem(sys.modules, "msvcrt", SimpleNamespace(open_osfhandle=lambda *_: 42))
    assert setup.windows_receipt("receipt", removing=True) == 42
    assert calls == [("receipt", 0x80010000, 0, None, 3, 0x00200000, None)]
    assert not closed


def test_windows_probe_does_not_ignore_failed_handle_close(fake_windows):
    _, _, kernel = fake_windows
    kernel.CloseHandle = lambda _: False
    with pytest.raises(OSError):
        setup.windows_probe("fixture", False)


@pytest.mark.skipif(os.name == "nt", reason="Windows holds the receipt exclusively during removal")
@pytest.mark.parametrize("fault", ["receipt_bytes", "receipt_replaced", "root_replaced"])
def test_retry_after_path_or_receipt_change_cannot_delete_more_files(tmp_path, monkeypatch, fault):
    root, moved = tmp_path / "Lab", tmp_path / "old"
    install(root)
    original, attempts = Path.unlink, []

    def conflict(path, *args, **kwargs):
        attempts.append(path)
        if len(attempts) == 2:
            receipt = root / setup.RECEIPT
            if fault == "receipt_bytes":
                receipt.write_bytes(b"unexpected")
            elif fault == "receipt_replaced":
                receipt.rename(moved)
                receipt.write_bytes(moved.read_bytes())
            else:
                root.rename(moved)
                root.mkdir()
                (root / "notes.txt").write_bytes(b"preserve")
            raise busy()
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", conflict)
    with pytest.raises(setup.PartialRemovalError):
        setup.uninstall(root, trusted=payload())
    assert len(attempts) == 2
    if fault == "root_replaced":
        assert (root / "notes.txt").read_bytes() == b"preserve"
        assert (moved / setup.RECEIPT).is_file()
    else:
        assert (root / setup.RECEIPT).is_file()
