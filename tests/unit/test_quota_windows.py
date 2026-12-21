"""Synthetic Windows windows and actual Core policy/pipe decisions, no desktop access."""
import hashlib
from unittest.mock import Mock, patch
import sys

import pytest

from agent.policy.app_rules import AppIdentity
from agent.policy.desktop_apps import parent_rule
from agent.service.quota_ipc import quota_request, QuotaPipeClient
from agent.tray import game_guard

LIMIT = dict(mode="restricted", reason="quota_exhausted", restricted=True)
NORMAL = dict(mode="allowed", restricted=False)
SID = ("synthetic", 3)
STORE = "SolitaireCasualGamesStub.exe"


def client(view, rules):
    def decide(app):
        return parent_rule(app, {"app_rules": rules}, view)
    pipe = QuotaPipeClient.__new__(QuotaPipeClient)
    pipe.exchange = lambda request: quota_request(request, SID, SID, None, decide)
    return pipe.app_status


@pytest.mark.parametrize("name", [STORE, "SimpleSolitaire.UWP.exe", "New Game.exe", "Học bài.exe",
                                   "portable.exe", "Notepad.exe"])
def test_core_and_guard_default_limit_with_exact_exceptions(name):
    app = AppIdentity(name, "a"*64, "ordinary")
    rules, minimized = [], Mock()
    check = client(LIMIT, rules)
    def run():
        return game_guard.enforce(LIMIT, app, lambda: True, minimized, check)
    assert check(app) == "quota_exhausted" and run() and run()
    assert client(NORMAL, rules)(app) == "allow"
    rules.append(dict(name=name, sha256=app.sha256, action="allow"))
    assert check(app) == "allow" and not run()
    assert client(dict(LIMIT, reason="manual"), rules)(app) == "manual"
    assert client(dict(LIMIT, reason="schedule"), rules)(app) == "schedule"
    rules[0]["sha256"] = "b"*64
    assert run()
    rules[0].update(action="block", sha256=app.sha256)
    assert check(app) == "block" and run()
    assert minimized.call_count == 4


def test_missing_or_stale_decision_does_not_minimize():
    app = AppIdentity("Notepad.exe", "a"*64, "ordinary")
    effect = Mock()
    for status in [None, lambda _: "safe_stop", lambda _: "schedule", lambda _: "allow"]:
        assert not game_guard.enforce(LIMIT, app, lambda: True, effect, status)
    effect.assert_not_called()


@pytest.fixture
def desktop(monkeypatch):
    monkeypatch.setattr(game_guard.app_windows, "cloaked", lambda _: False)
    gui, process, system, api = Mock(), Mock(), Mock(), Mock()
    gui.GetForegroundWindow.return_value = 7
    gui.IsWindowVisible.return_value = True
    gui.IsIconic.return_value = False
    gui.GetWindow.return_value = 0
    gui.GetClassName.side_effect = lambda hwnd: {10:"ApplicationFrameWindow", 11:"Windows.UI.Core.CoreWindow"}.get(hwnd, "App")
    gui.EnumChildWindows.side_effect = lambda hwnd, cb, arg: cb(11, arg)
    process.GetWindowThreadProcessId.side_effect = lambda hwnd: (1, 51000+hwnd)
    api.GetWindowsDirectory.return_value = "C:/Windows"
    names = {7:"msedge.exe", 8:"My Game.exe", 10:"ApplicationFrameHost.exe", 11:STORE}
    procs = {n:Mock() for n in names}
    for n, p in procs.items():
        p.name.return_value = names[n]
        p.exe.return_value = ("C:/Windows/System32/" if n==10 else "C:/Program Files/WindowsApps/demo/")+names[n]
    system.Process.side_effect = lambda pid: procs[pid-51000]
    modules = dict(win32gui=gui, win32api=api, win32process=process, win32con=Mock(),
                   pywintypes=Mock(error=OSError), psutil=system)
    for key, value in modules.items():
        monkeypatch.setitem(sys.modules, key, value)
    with patch("agent.tray.browser_windows.same_user", return_value=True) as owner, patch.multiple(
            game_guard, caller=lambda: SID, foreground_in_scope=lambda _: True, local_file=Mock(),
            same_file_version=lambda *_: True, session_active=lambda _: True, default_input_desktop=lambda: True):
        cache = game_guard.ForegroundIdentity()
        cache.read = lambda proc, path, current: dict(name=path.name, sha256="b"*64)
        yield gui, cache, owner


def test_store_host_targets_only_verified_child_and_reopening(desktop):
    gui, cache, owner = desktop
    gui.GetForegroundWindow.return_value = 10
    rules = []
    def check():
        return game_guard.foreground_game(LIMIT, lambda: True, client(LIMIT, rules), cache)
    for _ in range(2):
        assert check() == ("limit", STORE)
        assert gui.PostMessage.call_args.args[0] == 10
    rules.append(dict(name=STORE, sha256="b"*64, action="allow"))
    assert not check()
    rules.clear()
    owner.side_effect = lambda pid, _: pid != 51011
    assert not check()
    owner.return_value, owner.side_effect = True, None
    gui.EnumChildWindows.side_effect = None
    assert not check()
    assert gui.PostMessage.call_count == 2


def test_open_window_behind_browser_stays_in_session(desktop):
    gui, cache, owner = desktop
    gui.EnumWindows.side_effect = lambda cb, arg: [cb(i, arg) for i in (7, 8)]
    def check():
        return game_guard.foreground_game(LIMIT, lambda: True, client(LIMIT, []), cache)
    owner.side_effect = lambda pid, _: pid == 51007
    assert not check()
    owner.side_effect = None
    assert check() == ("limit", "My Game.exe")
    gui.IsIconic.return_value = True
    assert not check()
    assert gui.PostMessage.call_count == 1 and gui.PostMessage.call_args.args[0] == 8


def test_package_choice_and_manifest_boundary(tmp_path):
    from agent.tray.store_apps import package_entry
    root = tmp_path/"WindowsApps"/"Example_1.2.3.4_x64__publisher"
    root.mkdir(parents=True)
    target = root/STORE
    target.write_bytes(b"MZfixture")
    manifest = root/"AppxManifest.xml"
    def pick(exe, app="App"):
        manifest.write_text(f'<Package xmlns="urn:test"><Applications><Application Id="App" Executable="{exe}"/></Applications></Package>')
        return package_entry("Solitaire", root, app)
    assert pick(STORE).target == target
    assert pick(STORE, "Other") is None
    assert pick("../outside.exe") is None
    assert pick("cmd.exe") is None


def test_immediate_reopen_emits_notice_again():
    from agent.tray.popup_model import app_card

    assert "Solitaire & Casual Games" in app_card("quota_exhausted", STORE).body
    guard = game_guard.GameGuard()
    try:
        for now in (1, 1.3):
            assert guard._notice(("limit", STORE), now)
            assert guard.popup_event(LIMIT) == ("quota_exhausted", STORE)
    finally:
        guard.close()


def test_large_binary_resumes_hashing_and_rejects_content_replacement(tmp_path):
    cache = game_guard.ForegroundIdentity()
    path = tmp_path/"Large Game.exe"
    raw = b"MZ" + b"x"*(4*1024*1024)
    path.write_bytes(raw)
    def read():
        budget = iter([True, True, True])
        return cache.read(12, path, lambda: next(budget, False))
    assert read() is None
    assert read() is None
    assert read()["sha256"] == hashlib.sha256(raw).hexdigest()
    path.write_bytes(b"MZnew")
    assert cache.read(12, path, lambda: True)["sha256"] == hashlib.sha256(b"MZnew").hexdigest()


def test_store_frame_changes_owner_before_minimize(desktop):
    gui, cache, owner = desktop
    gui.GetForegroundWindow.return_value = 10
    def stale(_):
        owner.side_effect = lambda pid, session: pid != 51011
        return "quota_exhausted"
    assert not game_guard.foreground_game(LIMIT, lambda: True, stale, cache)
    gui.PostMessage.assert_not_called()


def test_default_browser_is_separate_even_with_unlisted_name(desktop, monkeypatch):
    gui, cache, _ = desktop
    gui.GetForegroundWindow.return_value = 8
    monkeypatch.setattr(game_guard, "default_handler", lambda path: True)
    assert not game_guard.foreground_game(LIMIT, lambda: True, client(LIMIT, []), cache)
    gui.PostMessage.assert_not_called()


def test_hidden_virtual_desktop_never_receives_action(desktop, monkeypatch):
    gui, cache, _ = desktop
    gui.EnumWindows.side_effect = lambda cb, arg: cb(8, arg)
    monkeypatch.setattr(game_guard.app_windows, "cloaked", lambda _: True)
    assert not game_guard.foreground_game(LIMIT, lambda: True, client(LIMIT, []), cache)
    gui.PostMessage.assert_not_called()
