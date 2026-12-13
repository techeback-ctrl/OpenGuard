"""Offline comparison with real certificates, controlled widgets and no Windows activation."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import sys

import pytest

from agent.tray import child_dashboard, server_check
from test_server_lan import HOST
from tools.lab_tls import certificate_pin, generate


@pytest.fixture
def public(tmp_path):
    root = generate(tmp_path/"private", lan_ip=HOST)
    directory = tmp_path/"Bản công khai"
    directory.mkdir()
    for name in ("ca.pem", "server.pem"):
        (directory/name).write_bytes((root/name).read_bytes())
    return {"host": HOST, "port": "8443", "folder": str(directory), "pin": certificate_pin(root).hex()}


def form(fields):
    screen = object.__new__(server_check.ServerCheck)
    screen.fields = {name: SimpleNamespace(get=lambda key=name: fields[key]) for name in fields}
    screen.notice = Mock()
    return screen


def result(screen):
    assert screen.notice.configure.called, "no result displayed"
    return screen.notice.configure.call_args.kwargs["text"]


@pytest.mark.parametrize("name", ["host", "port", "folder", "pin"])
def test_every_edit_invalidates_success_and_rechecks_locally(public, name):
    screen = form(public)
    screen.compare()
    message = result(screen)
    assert "khớp" in message and "Chưa kết nối" in message and "chưa lưu" in message
    assert not any(value in message for value in public.values())
    original = public[name]
    public[name] = "invalid-canary"
    screen.changed(name, "", "write")
    assert "Chưa đối chiếu" in result(screen)
    screen.compare()
    assert "Không thể xác nhận" in result(screen) and "canary" not in result(screen)
    public[name] = original
    screen.compare()
    assert result(screen) == message


@pytest.mark.parametrize("folder", ["", "relative", "//host/share", r"\\?\C:\unexpected", "../fixture"])
def test_form_rejects_nonlocal_paths_before_read(public, folder, monkeypatch):
    public["folder"] = folder
    screen = form(public)
    monkeypatch.setattr(Path, "lstat", lambda *_: pytest.fail("unexpected path probe"))
    screen.compare()
    assert "Không thể xác nhận" in result(screen)


def test_file_changes_do_not_reuse_matching_result(public):
    screen = form(public)
    screen.compare()
    assert "khớp" in result(screen)
    (Path(public["folder"])/"server.pem").write_bytes(b"wrong")
    screen.compare()
    assert "Không thể xác nhận" in result(screen)


@pytest.mark.parametrize("args", [[], ["--host", HOST]])
def test_rejects_untrusted_session_or_arguments_before_window(monkeypatch, args):
    check = Mock(side_effect=PermissionError("private"))
    monkeypatch.setattr(child_dashboard, "require_standard_user", check)
    monkeypatch.setattr(sys, "argv", ["server_check", *args])
    monkeypatch.setitem(sys.modules, "tkinter", SimpleNamespace(Tk=lambda: pytest.fail("unexpected window")))
    assert server_check.main() == 2
    assert check.call_count == (0 if args else 1)
