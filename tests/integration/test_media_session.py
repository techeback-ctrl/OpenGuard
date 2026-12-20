from types import SimpleNamespace

from agent.policy.domain_rules import DomainState


def test_media_gate_tracks_grace_and_live_exceptions():
    from agent.policy.web_sessions import media_permission
    rules = (("youtube.com", True, "allow"), ("music.youtube.com", False, "block"))
    locked = DomainState(4, "restricted", rules)
    assert media_permission("www.youtube.com", locked) == "allow"
    assert media_permission("music.youtube.com", locked) == "block"
    assert media_permission("www.youtube.com", DomainState(4, "grace", ())) == "allow"
    assert media_permission("www.youtube.com", DomainState(4, "restricted", ())) == "block"
    assert media_permission("a.edu", locked) == media_permission("x.edu.vn", locked) == "allow"
    assert media_permission("a.edu.vn.bad.com", locked) == "block"
    assert media_permission("www.youtube.com", DomainState(0, "safe_stop", ())) == "safe_stop"


def test_media_rechecks_before_close():
    from agent.policy.web_sessions import reconcile_media
    locked = DomainState(4, "restricted", ())
    allowed = DomainState(4, "allowed", ())
    calls = []
    target = SimpleNamespace(running=lambda: True, request_close=lambda: calls.append(1))
    states = iter([locked, allowed])
    assert reconcile_media("www.youtube.com", target, lambda: next(states)) == "unchanged"
    assert not calls
    assert reconcile_media("www.youtube.com", target, lambda: locked) == "unverified"
    assert calls == [1]
