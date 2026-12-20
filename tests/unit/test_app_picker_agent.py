"""Synthetic Start menu and relay tests, runnable without Windows or SCM."""
import hashlib
import os
import threading
import time
from uuid import uuid4

import pytest

from agent.time.native_runtime import NativeQuota
from shared.app_picker import DEVICE_APP_PICKER


def menu_fixture(path, names):
    path.mkdir()
    links = [path / (name + ".lnk") for name in names]
    for link in links:
        link.write_bytes(b"fixture")
    return links


def test_menu_returns_friendly_labels_for_distinct_local_executables(tmp_path):
    from agent.tray.start_menu_apps import menu_choices

    personal = tmp_path / "Programs"
    common = tmp_path / "Common"
    windows = tmp_path / "Windows"
    windows.mkdir()
    good = tmp_path / "sample.exe"
    good.write_bytes(b"MZsample")
    system = windows / "system.exe"
    system.write_bytes(b"MZsystem")
    remote = r"\\demo\shared\outside.exe"
    links = menu_fixture(personal, ("Ứng dụng mẫu", "System", "Remote"))
    aliases = menu_fixture(common, ("Alias", "Missing"))
    outside = tmp_path / "OtherUser"
    unrelated = menu_fixture(outside, ("Another account",))
    redirect = personal / "Redirect"
    try:
        redirect.symlink_to(outside, target_is_directory=True)
    except OSError as error:
        if os.name != "nt" or error.winerror != 1314:
            raise
        # Standard Users can create a directory junction without symlink privilege.
        import _winapi
        _winapi.CreateJunction(str(outside), str(redirect))
        assert redirect.is_junction() and redirect.samefile(outside)
    targets = dict(zip(links + aliases + unrelated, (str(good), str(system), remote, str(good),
                                                    str(tmp_path / "absent.exe"), str(good))))
    entries = menu_choices((personal, common), windows, targets.__getitem__, lambda: True)
    assert [(entry.label, entry.target) for entry in entries] == [("Ứng dụng mẫu", good)]


def test_executable_identity_ignores_non_executables_and_cancelled_scans(tmp_path):
    from agent.tray.start_menu_apps import executable_identity

    program = tmp_path / "sample.exe"
    program.write_bytes(b"MZsample")
    expected = {"name": "sample.exe", "sha256": hashlib.sha256(b"MZsample").hexdigest()}
    assert executable_identity(program, lambda: True) == expected
    assert executable_identity(program, lambda: False) is None
    program.write_bytes(b"fixture text")
    assert executable_identity(program, lambda: True) is None


@pytest.mark.skipif(os.name != "nt", reason="requires Windows Shell and pywin32")
def test_reads_windows_shell_link_from_a_synthetic_menu(tmp_path):
    import pythoncom
    import win32api
    from pathlib import Path
    from win32com.shell import shell

    from agent.tray.start_menu_apps import menu_choices, read_shortcut_target, shell_apartment

    root = tmp_path / "Programs"
    root.mkdir()
    path = tmp_path / "sample.exe"
    path.write_bytes(b"MZsample")
    with shell_apartment():
        link = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None, pythoncom.CLSCTX_INPROC_SERVER,
                                         shell.IID_IShellLink)
        link.SetPath(str(path))
        link.QueryInterface(pythoncom.IID_IPersistFile).Save(str(root / "App mẫu.lnk"), True)
        del link
        entries = menu_choices((root,), Path(win32api.GetWindowsDirectory()), read_shortcut_target, lambda: True)
    assert [(entry.label, entry.target) for entry in entries] == [("App mẫu", path)]


def test_catalog_sends_names_then_identifies_only_the_selected_app():
    from agent.tray.app_catalog import AppCatalog

    calls, now = [], [80]
    entry = type("Entry", (), {"label": "Ứng dụng mẫu"})()
    identity = {"name": "sample.exe", "sha256": "a" * 64}

    def identify(selected, current):
        assert selected is entry and current()
        calls.append(selected)
        return identity

    catalog = AppCatalog(lambda _: [entry], identify, clock=lambda: now[0])
    current = lambda: True
    items = catalog.answer(None, 2, current)["apps"]
    assert len(items) == 1 and set(items[0]) == {"id", "label"} and calls == []
    assert catalog.answer(items[0]["id"], 2, current) == {"app": identity}
    assert catalog.answer(items[0]["id"], 3, current) == {"unavailable": True}
    items = catalog.answer(None, 3, current)["apps"]
    now[0] += 121
    assert catalog.answer(items[0]["id"], 3, current) == {"unavailable": True}
    assert calls == [entry]


def test_visible_session_generation_exists_before_the_first_policy():
    quota = NativeQuota(object(), 17, clock=lambda: 10, active=lambda session: session == 17)
    assert quota.visible_session_generation() is None
    quota.observe({"visible": True, "locked": False, "foreground": False, "idle_sec": 300, "sampled_ns": 10})
    assert quota.visible_session_generation() == 0
    quota.session_event(17, 7)
    assert quota.visible_session_generation() is None


def test_agent_relay_requires_same_visible_session(synthetic_agent_storage):
    from agent.service.app_picker_ipc import ApplicationPickerPipe
    from agent.sync.app_picker import AgentApplicationPicker

    request_id, ident = str(uuid4()), ("test-sid", 17)
    job = {"request_id": request_id, "choice_id": None}
    messages, generation = [], [0]

    def request(route, token, data=None):
        assert route == DEVICE_APP_PICKER and token == "token"
        if data is not None:
            messages.append(data)
        return {"job": job} if data is None else {"received": True}

    transport = type("Transport", (), {"request": staticmethod(request)})()
    credentials = type("Credentials", (), {"__call__": lambda _: "token", "current": lambda *_: True})()
    picker = AgentApplicationPicker(transport, credentials, lambda: generation[0])
    pipe = ApplicationPickerPipe("ogk-report-test-apps", *ident, picker)
    stop = threading.Event()
    worker = threading.Thread(target=picker.poll_once, args=(stop,))
    worker.start()
    try:
        assert pipe.dispatch({"operation": "app_picker_pull"}, (ident[0], 18)) == {"job": None}
        for _ in range(100):
            value = pipe.dispatch({"operation": "app_picker_pull"}, ident)
            if value["job"] is not None:
                break
            time.sleep(0.005)
        assert value == {"job": job, "generation": 0}
        generation[0] = 1
        result = {"operation": "app_picker_finish", "request_id": request_id, "result": {"apps": []}}
        assert pipe.dispatch(result, ident) == {"received": False}
    finally:
        stop.set()
        worker.join(2)
    assert not worker.is_alive() and messages == []
