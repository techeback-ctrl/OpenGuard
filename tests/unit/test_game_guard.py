from types import SimpleNamespace


def test_only_restricted_visible_game_is_minimized():
    from agent.tray.game_guard import enforce
    effects = []
    game = SimpleNamespace(name="RobloxPlayerBeta.exe", sha256="a" * 64)
    def check(mode, app=game, live=lambda: True):
        return enforce({"mode":mode, "reason":"quota_exhausted", "restricted":mode == "restricted"}, app, live,
                       lambda: effects.append(True), lambda _: "quota_exhausted")
    for mode in ("allowed", "grace", "safe_stop"):
        assert not check(mode)
    for name in ("explorer.exe", "msedge.exe", "cmd.exe", "ApplicationFrameHost.exe"):
        assert not check("restricted", SimpleNamespace(name=name, sha256="a" * 64))
    assert not check("restricted", live=lambda:False)
    assert not effects
    assert check("restricted")
    assert effects == [True]


def test_close_browsers_once_after_live_grace():
    from agent.tray.game_guard import GraceTransition
    event = GraceTransition()
    locked = {"mode":"restricted", "reason":"quota_exhausted", "grace_sec":0, "restricted":True}
    grace = dict(locked, mode="grace", grace_sec=60, restricted=False)
    assert not event.enter(locked)
    assert not event.enter(grace)
    assert not event.enter(dict(grace, grace_sec=1))
    assert event.enter(locked)
    assert not event.enter(locked)
    assert not event.enter({"mode":"safe_stop"})
    assert not event.enter(locked)
    assert not event.enter(grace)
    assert not event.enter(dict(locked, reason="schedule"))
    assert not event.enter(locked)


def test_browser_window_scope():
    from agent.tray.browser_windows import browser_window
    for exe, cls in (("chrome.exe","Chrome_WidgetWin_1"),("msedge.exe","Chrome_WidgetWin_1"),
                     ("firefox.exe","MozillaWindowClass")):
        assert browser_window(exe,cls)
    assert not browser_window("msedgewebview2.exe","Chrome_WidgetWin_1")
    assert not browser_window("chrome.exe","#32770")
    assert not browser_window("explorer.exe","Chrome_WidgetWin_1")


def test_trial_guard_closes_only_owned_targets_and_rejects_reopen():
    from agent.tray.trial_windows import TrialWindows
    from unittest.mock import Mock
    ui = TrialWindows()
    child = Mock()
    child.running.return_value = True
    ui.active["app"] = child
    locked = dict(mode="restricted", reason="quota_exhausted", restricted=True, grace_sec=0)
    for view in (dict(mode="safe_stop"), dict(locked, mode="grace", restricted=False, grace_sec=1)):
        ui.update(view)
        child.request_close.assert_not_called()
    ui.update(locked)
    child.request_close.assert_called_once()
    child.running.return_value = False
    assert "đã đóng" in ui.update(locked).lower()
    assert "hết thời gian" in ui.launch("app", locked).lower()
    assert "hết thời gian" in ui.launch("video", locked).lower()


def test_quota_explains_why_and_how_to_request_more():
    from agent.tray.quota import quota_text
    view = dict(mode="restricted", reason="quota_exhausted", remaining_sec=0, warning_sec=None)
    _, title, detail = quota_text(view)
    assert "hết thời gian" in title.lower() and "xin thêm" in detail.lower()
    assert "ngoài lịch" in quota_text(dict(view, reason="schedule"))[1].lower()


def test_only_verified_ordinary_app_is_eligible():
    from agent.policy.desktop_apps import selectable as ordinary
    for name in ("explorer.exe", "cmd.exe", "msedge.exe", "Narrator.exe", "lsass.exe", "OpenGuardKids.exe"):
        assert not ordinary(name)
    assert ordinary("Notepad.exe") and ordinary("Spotify.exe")
    assert ordinary("unknown.exe") and ordinary("New Portable App.exe")


def test_observed_grace_requires_uninterrupted_start():
    from agent.tray.trial_windows import TrialWindows
    trials = TrialWindows()
    locked = dict(mode="restricted", reason="quota_exhausted", restricted=True)
    trials.measure(dict(mode="grace", grace_sec=60), 21)
    trials.measure(dict(mode="grace", grace_sec=60), 21.2)
    trials.measure(locked, 81.1)
    assert "60.1" in trials.duration
    trials.measure(dict(mode="safe_stop"), 82)
    trials.measure(dict(mode="grace", grace_sec=2), 83)
    trials.measure(locked, 85)
    assert not trials.duration
