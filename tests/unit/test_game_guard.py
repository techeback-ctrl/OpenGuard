from types import SimpleNamespace


def test_only_restricted_visible_game_is_minimized():
    from agent.tray.game_guard import enforce
    effects = []
    game = SimpleNamespace(name="RobloxPlayerBeta.exe", sha256="a" * 64)
    def check(mode, app=game, live=lambda: True):
        return enforce({"mode":mode, "restricted":mode == "restricted"}, app, live,
                       lambda: effects.append(True))
    for mode in ("allowed", "grace", "safe_stop"):
        assert not check(mode)
    for name in ("explorer.exe", "msedge.exe", "cmd.exe", "unknown.exe"):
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
