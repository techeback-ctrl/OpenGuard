"""T009/T020 and T014/T025. The setup can only start the read-only checker."""
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from test_lab_setup import payload, trusted_venv
from test_setup_lifecycle import setup_window
from test_setup_ownership import wheel_runtime
from test_setup_preflight import ui
from tools import lab_setup as setup

MODULE = "agent/tray/server_check.py"


@pytest.fixture
def installed(tmp_path):
    root = tmp_path/"Góc của em"
    data = {**payload(), MODULE: b"# inert fixture"}
    setup.install(root, data, provision=wheel_runtime, probe=lambda _: None)
    return root, data


def test_start_only_fixed_checker_with_receipt(installed, ui, monkeypatch):
    root, data = installed
    before = setup.inventory(root)
    original = subprocess.Popen
    commands = []

    def inert(args, **options):
        commands.append(args)
        return original([sys.executable, "-I", "-B", "-c", "import sys; sys.stdin.buffer.read(1)"],
                        stdin=subprocess.PIPE, **options)
    monkeypatch.setattr(subprocess, "Popen", inert)
    message, child = ui.operate(root, data, "server", "do not pass")
    try:
        assert "đối chiếu" in message.lower()
        assert commands == [[root/"Scripts/pythonw.exe", "-I", "-B", "-m", "agent.tray.server_check"]]
        assert child.poll() is None
        with pytest.raises(OSError):
            setup.uninstall(root, trusted=data)
        with pytest.raises(OSError):
            setup.launch(root, "OpenGuardKidsLab", trusted=data)
        with pytest.raises(OSError):
            ui.operate(root, data, "server", "")
        assert len(commands) == 1 and setup.inventory(root) == before
    finally:
        child.stdin.close()
        assert child.wait(timeout=10) == 0
    setup.uninstall(root, trusted=data)
    assert not root.exists()


def test_edited_checker_never_launched(installed, ui, monkeypatch):
    root, data = installed
    (root/setup.SITE/MODULE).write_bytes(b"changed")
    monkeypatch.setattr(subprocess, "Popen", lambda *_a, **_k: pytest.fail("started tampered checker"))
    with pytest.raises(ValueError, match="does not match the trusted package"):
        ui.operate(root, data, "server", "")


def test_missing_checker_in_kit_never_launched(tmp_path, ui, monkeypatch):
    root = tmp_path/"older"
    setup.install(root, payload(), provision=wheel_runtime, probe=lambda _: None)
    monkeypatch.setattr(subprocess, "Popen", lambda *_a, **_k: pytest.fail("started missing checker"))
    with pytest.raises(ValueError, match="checker"):
        ui.operate(root, payload(), "server", "")


def test_setup_does_not_pass_service_or_paths_when_comparing(setup_window):
    screen = setup_window
    screen.service = Mock()
    screen.service.get.side_effect = AssertionError("unrelated input")
    screen.executor = Mock()
    screen.start("server")
    args = screen.executor.submit.call_args.args
    assert args[1:] == (screen.root, screen.data, "server", "")


@pytest.mark.parametrize("action", ["open", "remove", "server"])
def test_busy_checker_explains_what_to_close(setup_window, action):
    screen = setup_window
    screen.ui, screen.active_view = Mock(), "server"
    screen.ui.poll.return_value = None
    screen.start(action)
    assert "Đối chiếu máy chủ" in screen.messages[-1]


@pytest.mark.parametrize("early", [True, False])
def test_checker_failure_names_correct_view(setup_window, early):
    screen = setup_window
    screen.pending_view = "server"
    calls = []
    process = Mock()
    process.poll.return_value = 2 if early else None
    screen.window.after = lambda _, callback: calls.append(callback)
    screen.future = SimpleNamespace(done=lambda: True, result=lambda: ("Đang mở", process))
    screen.poll()
    if not early:
        process.poll.return_value = 2
        calls.pop()()
    assert "Đối chiếu máy chủ" in screen.messages[-1] and "Trạng thái" not in screen.messages[-1]


def test_checker_finishing_normally_cannot_leave_false_error(setup_window):
    screen = setup_window
    screen.pending_view = "server"
    child = Mock()
    child.poll.return_value = 0
    screen.future = SimpleNamespace(done=lambda: True, result=lambda: ("Đang mở", child))
    screen.poll()
    assert screen.ui is None and "Đã đóng" in screen.messages[-1]
