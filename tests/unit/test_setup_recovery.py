"""T009/T020. Failures before removal and between verified source writes."""
import errno
import stat
from concurrent.futures import Future
from pathlib import Path
from unittest.mock import Mock

import pytest

from tools import lab_setup as setup
from test_lab_setup import fake_runtime, payload, trusted_venv
from test_setup_preflight import ui


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


def install(root):
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)


def retry(root):
    install(root)
    setup.verify(root, trusted=payload())
    setup.uninstall(root, trusted=payload())
    assert not root.exists()


@pytest.mark.parametrize("entry", ["agent/__init__.py", "agent/tray/product.py", "shared/__init__.py",
                                   setup.CATALOG, setup.RECEIPT])
@pytest.mark.parametrize("error", [errno.ENOSPC, errno.EACCES])
def test_copy_error_before_opening_file_rolls_back_and_allows_retry(tmp_path, monkeypatch, entry, error):
    root = tmp_path / "Góc của em"
    sentinel = tmp_path / "outside.txt"
    sentinel.write_bytes(b"untouched")
    target = root / ("" if entry == setup.RECEIPT else setup.SITE) / entry
    native = Path.open
    attempts = []

    def interrupt(path, *args, **kwargs):
        if path == target and args == ("xb",):
            attempts.append(True)
            raise OSError(error, "private-location")
        return native(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", interrupt)
        with pytest.raises(OSError) as caught:
            install(root)
        assert caught.value.errno == error
    assert attempts == [True]
    assert not root.exists() and list(tmp_path.iterdir()) == [sentinel]
    retry(root)
    assert sentinel.read_bytes() == b"untouched"


@pytest.mark.parametrize("name", ["agent", "tray", "shared", "fixtures"])
def test_source_directory_creation_failure_only_reverts_known_tree(tmp_path, name, monkeypatch):
    root = tmp_path / "test"
    native = Path.mkdir

    def interrupt(path, *args, **kwargs):
        if path.name == name and root in path.parents and not path.exists():
            raise OSError(errno.ENOSPC, "no space")
        return native(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "mkdir", interrupt)
        with pytest.raises(OSError) as caught:
            install(root)
        assert caught.value.errno == errno.ENOSPC
    assert not root.exists()
    retry(root)


@pytest.mark.parametrize("fault", ["partial", "extra", "receipt", "changed", "directory", "missing", "same"])
def test_copy_failure_does_not_remove_unverified_output(tmp_path, fault, monkeypatch):
    root = tmp_path / "lab"
    native = setup.materialize
    before = {}

    def interrupt(base, name, raw):
        if name != "shared/__init__.py":
            return native(base, name, raw)
        if fault in ("partial", "same"):
            dest = base / name
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(raw if fault == "same" else b"unfinished")
        elif fault == "extra":
            (root / "notes.txt").write_bytes(b"preserve")
        elif fault == "receipt":
            (root / setup.RECEIPT).write_bytes(b"unrelated")
        elif fault == "changed":
            (base / "agent/tray/product.py").write_bytes(b"keep")
        elif fault == "directory":
            (root / "new").mkdir()
        else:
            (root / "Scripts/pythonw.exe").unlink()
        before.update(snapshot(root))
        raise OSError(errno.ENOSPC, "no space")

    monkeypatch.setattr(setup, "materialize", interrupt)
    with pytest.raises((OSError, ValueError)):
        install(root)
    assert before and snapshot(root) == before


class ReadOnly:
    def __init__(self, info):
        self.info = info
        self.st_file_attributes = getattr(info, "st_file_attributes", 0) | stat.FILE_ATTRIBUTE_READONLY

    def __getattr__(self, key):
        return getattr(self.info, key)


def block_deletion(patch, target, attempts):
    lstat, unlink = Path.lstat, Path.unlink

    def flagged(path):
        info = lstat(path)
        return ReadOnly(info) if path == target else info

    def deny(path, *args, **kwargs):
        if target.parent == path.parent or target == path:
            attempts.append(path.name)
        if path == target:
            raise PermissionError("private-location")
        return unlink(path, *args, **kwargs)

    patch.setattr(Path, "lstat", flagged)
    patch.setattr(Path, "unlink", deny)


def explain(ui, error):
    screen = object.__new__(ui.SetupWindow)
    screen.buttons, screen.notice, screen.future = [Mock()], Mock(), Future()
    screen.future.set_exception(error)
    screen.poll()
    text = screen.notice.configure.call_args.kwargs["text"]
    assert "chỉ đọc" in text and "quản trị viên" in text
    assert "private-location" not in text and setup.RECEIPT not in text
    screen.buttons[0].configure.assert_called_once_with(state="normal")


@pytest.mark.parametrize("entry", [setup.RECEIPT, "pyvenv.cfg", "Scripts/python.exe",
                                   setup.SITE + "agent/tray/product.py", setup.SITE + "fixture/__init__.py"])
def test_read_only_preflight_preserves_whole_tree_before_first_unlink(tmp_path, monkeypatch, entry, ui):
    root = tmp_path / "lab"
    install(root)
    before, attempts = snapshot(root), []
    with monkeypatch.context() as patch:
        block_deletion(patch, root / entry, attempts)
        setup.verify(root, trusted=payload())
        with pytest.raises(PermissionError) as caught:
            setup.uninstall(root, trusted=payload())
        assert snapshot(root) == before
        assert not attempts
        explain(ui, caught.value)
    setup.uninstall(root, trusted=payload())
    assert not root.exists()


def test_unreceipted_rollback_checks_every_file_before_removal(tmp_path, monkeypatch, ui):
    root = tmp_path / "lab"
    before, attempts = {}, []

    def fail(path):
        before.update(snapshot(path))
        block_deletion(monkeypatch, path / "pyvenv.cfg", attempts)
        raise RuntimeError("probe failed")

    with pytest.raises(PermissionError) as caught:
        setup.install(root, payload(), provision=fake_runtime, probe=fail)
    assert not attempts and before and snapshot(root) == before
    explain(ui, caught.value)


def test_read_only_folder_does_not_require_clearing_windows_folder_attributes(tmp_path, monkeypatch):
    root = tmp_path / "lab"
    install(root)
    target = root / "Scripts"
    lstat = Path.lstat
    monkeypatch.setattr(Path, "lstat", lambda p: ReadOnly(lstat(p)) if p == target else lstat(p))
    setup.uninstall(root, trusted=payload())
    assert not root.exists()


@pytest.mark.parametrize("code", [errno.ENOSPC, errno.EIO])
def test_installation_io_error_explains_next_step_without_exposing_paths(ui, code):
    screen = object.__new__(ui.SetupWindow)
    screen.buttons, screen.notice, screen.future = [Mock()], Mock(), Future()
    screen.future.set_exception(OSError(code, "private-location"))
    screen.poll()
    text = screen.notice.configure.call_args.kwargs["text"]
    assert "private-location" not in text and "giữ nguyên" in text.lower()
    assert ("dung lượng" in text.lower()) == (code == errno.ENOSPC)
    assert "đã gỡ" not in text.lower() and "đã cài" not in text.lower()


def test_preflight_does_not_block_read_only_installation_checks(tmp_path, monkeypatch):
    root = tmp_path / "lab"
    install(root)
    checked = []
    with monkeypatch.context() as patch:
        block_deletion(patch, root / setup.RECEIPT, [])
        patch.setattr(setup, "probe_runtime", checked.append)
        setup.check_runtime(root, trusted=payload())
    assert checked == [root]
    setup.uninstall(root, trusted=payload())
    assert not root.exists()
