"""T009/T020. Synthetic files and a separate, inert Python process instead of the UI."""
from contextlib import contextmanager
import importlib
import subprocess
import sys
from types import SimpleNamespace

import pytest

from tools import lab_setup as setup
from test_lab_setup import payload, trusted_venv
from test_setup_ownership import wheel_runtime

MEMBERS = ("Lib/site-packages/fixture/__init__.py", "Scripts/tool.py")
NAME = "OpenGuardKidsLab"


@pytest.mark.parametrize("name", MEMBERS)
def test_missing_dependency_never_gets_a_receipt(tmp_path, name):
    root = tmp_path / "installed"
    probes = []

    def incomplete(*args):
        wheel_runtime(*args)
        (root / name).unlink()

    with pytest.raises(ValueError):
        setup.install(root, payload(), provision=incomplete, probe=probes.append)
    assert not probes and not (root / setup.RECEIPT).exists()
    assert not (root / setup.SITE / "agent").exists()


@pytest.mark.parametrize("name", MEMBERS)
@pytest.mark.parametrize("action", ["verify", "launch", "uninstall"])
def test_shortened_receipt_cannot_hide_missing_dependency(tmp_path, monkeypatch, name, action):
    root = tmp_path / "installed"
    setup.install(root, payload(), provision=wheel_runtime, probe=lambda _: None)
    (root / name).unlink()
    before = setup.inventory(root)
    (root / setup.RECEIPT).write_bytes(setup.encode_receipt(before))
    calls = []
    monkeypatch.setattr(subprocess, "Popen", lambda *args, **kwargs: calls.append(args))
    with pytest.raises(ValueError):
        if action == "launch":
            setup.launch(root, NAME, trusted=payload())
        else:
            getattr(setup, action)(root, trusted=payload())
    assert not calls and setup.inventory(root) == before


@contextmanager
def running_ui(root, monkeypatch):
    popen = subprocess.Popen
    child_code = "import sys; sys.stdin.buffer.read(1)"

    def inert(_args, **options):
        return popen([sys.executable, "-I", "-B", "-c", child_code],
                     stdin=subprocess.PIPE, **options)

    with monkeypatch.context() as patch:
        patch.setattr(subprocess, "Popen", inert)
        process = setup.launch(root, NAME, trusted=payload())
    try:
        assert process.poll() is None
        yield
    finally:
        process.stdin.close()
        assert process.wait(timeout=10) == 0


@pytest.mark.parametrize("action", ["launch", "uninstall"])
def test_earlier_window_still_running_prevents_second_launch_or_any_removal(tmp_path, monkeypatch, action):
    root = tmp_path / "Góc của em"
    setup.install(root, payload(), provision=wheel_runtime, probe=lambda _: None)
    before = setup.inventory(root)
    receipt = (root / setup.RECEIPT).read_bytes()
    with running_ui(root, monkeypatch):
        calls = []
        monkeypatch.setattr(subprocess, "Popen", lambda *args, **kwargs: calls.append(args))
        with pytest.raises(OSError):
            if action == "uninstall":
                setup.uninstall(root, trusted=payload())
            else:
                setup.launch(root, NAME, trusted=payload())
        assert not calls and setup.inventory(root) == before
    assert (root / setup.RECEIPT).read_bytes() == receipt
    assert setup.verify(root, trusted=payload()) == before
    setup.uninstall(root, trusted=payload())
    assert not root.exists()


def test_failed_process_creation_releases_installation(tmp_path, monkeypatch):
    root = tmp_path / "lab"
    setup.install(root, payload(), provision=wheel_runtime, probe=lambda _: None)

    def fail(*args, **kwargs):
        raise OSError("no child")

    monkeypatch.setattr(subprocess, "Popen", fail)
    with pytest.raises(OSError, match="no child"):
        setup.launch(root, NAME, trusted=payload())
    setup.uninstall(root, trusted=payload())
    assert not root.exists()


@pytest.fixture
def setup_window(monkeypatch):
    monkeypatch.setitem(sys.modules, "ogk_setup_core", setup)
    monkeypatch.setitem(sys.modules, "tkinter", SimpleNamespace(messagebox=None))
    module = importlib.import_module("tools.lab_setup_ui")
    screen = object.__new__(module.SetupWindow)
    screen.future = screen.ui = screen.root = screen.data = None
    screen.buttons = []
    screen.messages = []
    screen.notice = SimpleNamespace(configure=lambda text: screen.messages.append(text))
    screen.window = SimpleNamespace(after=lambda *_: None)
    screen.executor = SimpleNamespace(submit=lambda *_: pytest.fail("invalid service submitted"))
    return screen


@pytest.mark.parametrize("name", ["", "   ", "OpenGuardKidsLab-xx", "OtherService"])
def test_invalid_service_name_is_explained_without_launch(setup_window, name):
    setup_window.service = SimpleNamespace(get=lambda: name)
    setup_window.start("open")
    assert "tên dịch vụ" in setup_window.messages[-1].lower()


@pytest.mark.parametrize("error", [BlockingIOError(), PermissionError()])
def test_in_use_message_asks_to_close_both_windows(setup_window, error):
    def busy():
        raise error

    setup_window.future = SimpleNamespace(done=lambda: True, result=busy)
    setup_window.poll()
    text = setup_window.messages[-1]
    assert "Trạng thái" in text and "Góc của em" in text


def test_early_process_exit_does_not_leave_a_success_notice(setup_window):
    child = SimpleNamespace(poll=lambda: 2)
    setup_window.future = SimpleNamespace(done=lambda: True, result=lambda: ("Đã gửi yêu cầu mở.", child))
    setup_window.poll()
    assert "Không mở được" in setup_window.messages[-1]
    assert setup_window.ui is None


@pytest.mark.parametrize("current,code,failed", [(True, 1, True), (True, 0, False), (False, 1, False)])
def test_late_check_only_reports_failure_for_current_launch(setup_window, current, code, failed):
    callbacks = []
    child = SimpleNamespace(poll=lambda: None)
    setup_window.window = SimpleNamespace(after=lambda _, callback: callbacks.append(callback))
    setup_window.future = SimpleNamespace(done=lambda: True, result=lambda: ("Đã gửi yêu cầu mở.", child))
    setup_window.poll()
    child.poll = lambda: code
    if not current:
        setup_window.ui = None
    callbacks.pop()()
    assert ("Không mở được" in setup_window.messages[-1]) == failed


def test_check_prevents_removal_while_import_probe_uses_files(tmp_path, monkeypatch):
    root = tmp_path / "lab"
    setup.install(root, payload(), provision=wheel_runtime, probe=lambda _: None)
    before = setup.inventory(root)
    probes = []

    def probe(directory):
        probes.append(directory)
        with pytest.raises(OSError):
            setup.uninstall(directory, trusted=payload())
        assert setup.inventory(directory) == before

    monkeypatch.setattr(setup, "probe_runtime", probe)
    setup.check_runtime(root, trusted=payload())
    assert probes == [root]
    setup.uninstall(root, trusted=payload())
    assert not root.exists()


@pytest.mark.parametrize("failed", [False, True])
def test_only_receipt_handle_is_inherited_during_windows_launch(monkeypatch, failed):
    import os

    inheritance = []
    monkeypatch.setattr(os, "set_handle_inheritable", lambda *args: inheritance.append(args), raising=False)
    monkeypatch.setitem(sys.modules, "msvcrt", SimpleNamespace(get_osfhandle=lambda fd: fd + 1))
    monkeypatch.setattr(subprocess, "STARTUPINFO", SimpleNamespace, raising=False)

    def spawn(args, **options):
        assert inheritance == [(987, True)]
        assert options["close_fds"] is True
        assert options["startupinfo"].lpAttributeList == {"handle_list": [987]}
        if failed:
            raise OSError("failed launch")
        return "child"

    monkeypatch.setattr(subprocess, "Popen", spawn)
    if failed:
        with pytest.raises(OSError, match="failed launch"):
            setup.launch_windows("root", ["fixture"], 986)
    else:
        assert setup.launch_windows("root", ["fixture"], 986) == "child"
    assert inheritance == [(987, True), (987, False)]


@pytest.mark.parametrize("failed", [False, True])
def test_windows_open_is_read_only_exclusive_and_never_creates_a_receipt(monkeypatch, failed):
    import ctypes
    import os

    closed = []

    def open_file(path, access, sharing, security, disposition, flags, template):
        assert (path, access, sharing, disposition, flags) == ("receipt", 0x80000000, 0, 3, 0x00200000)
        assert security is template is None
        return 741

    def wrap(handle, flags):
        assert handle == 741 and flags == os.O_RDONLY | os.O_BINARY | os.O_NOINHERIT
        if failed:
            raise OSError("no descriptor")
        return 285

    kernel = SimpleNamespace(CreateFileW=open_file, CloseHandle=lambda handle: closed.append(handle.value))
    monkeypatch.setattr(ctypes, "WinDLL", lambda *a, **kw: kernel, raising=False)
    monkeypatch.setattr(os, "O_BINARY", 0x8000, raising=False)
    monkeypatch.setattr(os, "O_NOINHERIT", 0x80, raising=False)
    monkeypatch.setitem(sys.modules, "msvcrt", SimpleNamespace(open_osfhandle=wrap))
    if failed:
        with pytest.raises(OSError, match="no descriptor"):
            setup.windows_receipt("receipt")
    else:
        assert setup.windows_receipt("receipt") == 285
    assert closed == ([741] if failed else [])
