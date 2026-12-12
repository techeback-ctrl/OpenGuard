"""P3. Partial Python installations must never reserve the UI directory."""
from concurrent.futures import Future
import importlib
import sys
from types import SimpleNamespace
from unittest.mock import Mock
from zipfile import ZipFile

import pytest

from tools import lab_setup as setup
from test_lab_setup import fake_runtime, payload, trusted_venv, write_pip


@pytest.fixture
def bundled(trusted_venv):
    return trusted_venv.parents[2] / "ensurepip/_bundled/pip-1-py3-none-any.whl"


@pytest.fixture
def ui(monkeypatch):
    monkeypatch.setitem(sys.modules, "ogk_setup_core", setup)
    return importlib.import_module("tools.lab_setup_ui")


def installation_failure(root, ui):
    def incomplete(directory, *_):
        (directory / "pyvenv.cfg").write_bytes(b"partial")
        raise RuntimeError("private-location")

    provision = Mock(side_effect=incomplete)
    with pytest.raises(setup.PythonSetupError) as caught:
        setup.install(root, payload(), provision=provision)
    assert not root.exists()
    provision.assert_not_called()
    screen = object.__new__(ui.SetupWindow)
    screen.buttons, screen.notice, screen.future = [Mock()], Mock(), Future()
    screen.future.set_exception(caught.value)
    screen.poll()
    text = screen.notice.configure.call_args.kwargs["text"]
    assert "Python 3.13" in text and "pip" in text and "venv" in text
    assert "private-location" not in text and str(root.parent) not in text
    screen.buttons[0].configure.assert_called_once_with(state="normal")


@pytest.mark.parametrize("fault", ["absent", "double", "wrong_version", "invalid_zip", "pip/__init__.py",
                                   "pip/__main__.py", "pip-1.dist-info/METADATA", "pip-1.dist-info/WHEEL",
                                   "pip-1.dist-info/RECORD", "no_ensurepip", "no_venv"])
def test_incomplete_python_leaves_no_destination_and_retries_cleanly(tmp_path, bundled, ui, monkeypatch, fault):
    root = tmp_path / "Thư mục Lab"
    with monkeypatch.context() as patch:
        if fault == "absent":
            bundled.unlink()
        elif fault == "double":
            write_pip(bundled.with_name("pip-2-py3-none-any.whl"))
        elif fault == "wrong_version":
            patch.setitem(sys.modules, "ensurepip", SimpleNamespace(version=lambda: "2"))
        elif fault == "invalid_zip":
            bundled.write_bytes(b"private-location")
        elif fault.startswith("no_"):
            patch.setitem(sys.modules, fault[3:], None)
        else:
            write_pip(bundled, fault)
        installation_failure(root, ui)
    for f in bundled.parent.glob("pip-*.whl"):
        if f != bundled:
            f.unlink()
    write_pip(bundled)
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    setup.uninstall(root, trusted=payload())
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("name", ["venvlauncher.exe", "venvwlauncher.exe"])
@pytest.mark.parametrize("mode", ["absent", "empty"])
def test_bad_launcher_is_detected_before_creating_destination(tmp_path, trusted_venv, bundled, ui, name, mode):
    target = trusted_venv / name
    if mode == "absent":
        target.unlink()
    else:
        target.write_bytes(b"")
    installation_failure(tmp_path / "lab", ui)


def test_successful_check_does_not_cache_a_later_broken_pip(tmp_path, bundled, ui):
    root = tmp_path / "lab"
    setup.install(root, payload(), provision=fake_runtime, probe=lambda _: None)
    setup.uninstall(root, trusted=payload())
    write_pip(bundled, "pip/__main__.py")
    installation_failure(root, ui)


@pytest.fixture
def startup(tmp_path, ui, monkeypatch):
    display = Mock(return_value=1)
    archive = tmp_path / "setup.pyz"
    with ZipFile(archive, "w") as stream:
        stream.writestr("payload.zip", b"input")
    monkeypatch.setattr(ui, "sys", SimpleNamespace(argv=[str(archive)], platform="win32", stderr=sys.stderr))
    monkeypatch.setattr(ui.core, "read_kit", Mock(return_value=payload()))
    monkeypatch.setattr(ui.core, "require_client", Mock())
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    import ctypes
    monkeypatch.setattr(ctypes, "windll", SimpleNamespace(user32=SimpleNamespace(MessageBoxW=display)), raising=False)
    return display


@pytest.mark.parametrize("failure", ["import", "tk", "ttk"])
def test_tk_startup_error_is_explained_without_traceback(tmp_path, startup, ui, monkeypatch, failure):
    tk = Mock()
    if failure == "tk":
        tk.Tk.side_effect = RuntimeError("private-location")
    if failure == "ttk":
        tk.ttk.Frame.side_effect = RuntimeError("private-location")
    monkeypatch.setitem(sys.modules, "tkinter", None if failure == "import" else tk)
    assert ui.main("hash") == 2
    startup.assert_called_once()
    hwnd, text, title, flags = startup.call_args.args
    assert hwnd is None and title == "OpenGuard Kids" and flags == 16
    assert "Tcl/Tk" in text and "Python 3.13" in text and "private-location" not in text
    assert str(tmp_path) not in text and not (tmp_path / "OpenGuardKidsLabUI").exists()
    if failure == "ttk":
        tk.Tk.return_value.destroy.assert_called_once()


def test_no_window_available_falls_back_to_sanitized_stderr(startup, ui, monkeypatch, capsys):
    startup.return_value = 0
    ui.sys.stderr = sys.stderr
    monkeypatch.setitem(sys.modules, "tkinter", None)
    assert ui.main("hash") == 2
    error = capsys.readouterr().err
    assert "Tcl/Tk" in error and "Traceback" not in error


def test_payload_verification_requires_neither_tk_nor_windows(startup, ui, monkeypatch):
    monkeypatch.setitem(sys.modules, "tkinter", None)
    ui.sys.argv.append("--check")
    assert ui.main("hash") == 0
    ui.core.read_kit.assert_called_once_with(b"input", "hash")
    ui.core.require_client.assert_not_called()
    startup.assert_not_called()


@pytest.mark.parametrize("fault", ["missing", "bad_zip", "hash"])
@pytest.mark.parametrize("inspection", [True, False])
def test_corrupt_package_stops_before_accessing_host(startup, ui, capsys, fault, inspection):
    ui.sys.stderr = sys.stderr
    if inspection:
        ui.sys.argv.append("--check")
    if fault == "missing":
        ui.sys.argv[0] += ".missing"
    elif fault == "bad_zip":
        with open(ui.sys.argv[0], "wb") as stream:
            stream.write(b"broken")
    else:
        ui.core.read_kit.side_effect = ValueError("private-location")
    assert ui.main("hash") == 2
    ui.core.require_client.assert_not_called()
    if inspection:
        startup.assert_not_called()
        text = capsys.readouterr().err
    else:
        startup.assert_called_once()
        text = startup.call_args.args[1]
    assert "SHA-256" in text and "private-location" not in text and "Traceback" not in text


@pytest.mark.parametrize("stderr", [None, "encoding"])
def test_start_failure_without_usable_console_still_returns_failure(startup, ui, stderr):
    output = Mock()
    output.write.side_effect = UnicodeEncodeError("ascii", "ữ", 0, 1, "cannot encode")
    ui.sys.stderr = output if stderr else None
    startup.side_effect = OSError("no session")
    ui.core.require_client.side_effect = RuntimeError("private-location")
    assert ui.main("hash") == 2
    startup.assert_called_once()
    assert "Standard User" in startup.call_args.args[1]


def test_missing_venv_builder_leaves_destination_free(tmp_path, bundled, ui, monkeypatch):
    import venv

    monkeypatch.delattr(venv, "EnvBuilder")
    installation_failure(tmp_path / "lab", ui)


def test_normal_startup_reaches_the_interactive_window(startup, ui, monkeypatch, tmp_path):
    tk = Mock()
    monkeypatch.setitem(sys.modules, "tkinter", tk)
    screen = Mock()
    monkeypatch.setattr(ui, "SetupWindow", screen)
    assert ui.main("hash") == 0
    window = tk.Tk.return_value
    screen.assert_called_once_with(window, tmp_path / "OpenGuardKidsLabUI", ui.core.read_kit.return_value)
    window.deiconify.assert_called_once()
    window.mainloop.assert_called_once()
    startup.assert_not_called()
