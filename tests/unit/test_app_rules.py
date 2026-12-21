"""T044/T049: application policy precedence and fail-safe decisions."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from agent.policy.app_rules import AppIdentity,evaluate
from agent.policy.app_controller import AppController,AppOutcome
from agent.tray.explanations import explanation
from agent.time.native_runtime import NativeQuota
from agent.time.runtime import QuotaRuntime
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import SyncCycle,PolicySync
from shared.policy import sign_policy
from shared.safety import SAFE_ROLES
from test_quota_engine import Clock,make,policy,SIGN,confirm,BASE,SECOND,command
from test_native_quota import signal

APP = AppIdentity("lab-game.exe","a"*64,"ordinary")
ALLOW = {"name":"lab-game.exe","sha256":APP.sha256,"action":"allow"}
BLOCK = {**ALLOW,"action":"block"}


def view(mode="allowed",reason="quota_available"):
    return {"mode":mode,"reason":reason}


@pytest.mark.parametrize("reason",["manual","schedule"])
def test_manual_and_schedule_restrictions_precede_allow(reason):
    assert evaluate(APP,[ALLOW],view("restricted",reason),authorized=True).reason==reason
    assert evaluate(APP,[ALLOW],view("restricted",reason),authorized=True).mode=="block"


def test_quota_exception_requires_current_name_and_hash():
    limited = view("restricted", "quota_exhausted")
    for app in (APP, replace(APP, name="LAB-GAME.EXE")):
        assert evaluate(app, [ALLOW], limited, authorized=True).mode == "allow"
    for app in (replace(APP, name="different.exe"), replace(APP, sha256="b"*64)):
        assert evaluate(app, [ALLOW], limited, authorized=True).reason == "quota_exhausted"
    assert evaluate(APP, [], limited, authorized=True).reason == "quota_exhausted"


@pytest.mark.parametrize("role",sorted(SAFE_ROLES))
def test_safety_exempt_even_when_blocked(role):
    target = replace(APP,role=role)
    assert evaluate(target,[BLOCK,ALLOW],view("restricted","manual"),authorized=False).mode=="exempt"
    assert evaluate(target,[BLOCK],view("restricted","manual"),authorized=True).mode=="exempt"


def test_hash_match_survives_rename_and_case():
    renamed = replace(APP,name="renamed.exe")
    assert evaluate(renamed,[BLOCK],view(),authorized=True).mode=="block"
    assert evaluate(replace(APP,name="LAB-GAME.EXE"),[ALLOW],view(),authorized=True).mode=="allow"
    assert evaluate(replace(APP,sha256="b"*64),[BLOCK],view(),authorized=True).reason=="identity_unverified"


def test_conflicting_hash_and_unknown_scope_are_safe_stop():
    assert evaluate(APP,[ALLOW,BLOCK],view(),authorized=True).mode=="safe_stop"
    assert evaluate(replace(APP,role="unknown"),[BLOCK],view("restricted","manual"),authorized=True).mode=="safe_stop"
    assert evaluate(APP,[BLOCK],view(),authorized=False).mode=="safe_stop"
    assert evaluate(APP,[BLOCK],view("safe_stop"),authorized=True).mode=="safe_stop"


def test_grace_keeps_normal_policy():
    assert evaluate(APP,[BLOCK],view("grace","quota_exhausted"),authorized=True).mode=="block"
    assert evaluate(APP,[ALLOW],view("grace","quota_exhausted"),authorized=True).mode=="allow"
    assert evaluate(APP,[],view(),authorized=True).mode=="allow"


def test_controller_only_confirms_observed_exit():
    controller = AppController(lambda app:evaluate(app,[BLOCK],view(),authorized=True),synthetic=True)
    assert controller.admission(APP)==AppOutcome("launch_denied","app_rule")
    target = SimpleNamespace(identity=APP,running=lambda:True,request_close=lambda:True)
    assert controller.reconcile(APP,target).state=="unverified"
    target = SimpleNamespace(identity=APP,running=lambda:False,request_close=lambda:pytest.fail("already exited"))
    assert controller.reconcile(APP,target).state=="unavailable"
    target = SimpleNamespace(identity=replace(APP,role="school"),running=lambda:True,
                             request_close=lambda:pytest.fail("wrong target"))
    assert controller.reconcile(APP,target).state=="unavailable"


def test_explanation_distinguishes_attempt_and_success():
    title,reason,author = explanation(AppOutcome("closed","app_rule"))
    assert "đã đóng" in title and "chặn" in reason and "phụ huynh" in author
    assert "Chưa xác minh" in explanation(AppOutcome("unverified","app_rule"))[0]
    assert APP.sha256 not in " ".join((title,reason,author))


def build_runtime(tmp_path):
    clock = Clock()
    engine = make(tmp_path,clock,weekday=3600)
    value = policy(version=2,weekday=3600)
    value["app_rules"] = [ALLOW]
    engine.cache.accept(sign_policy(value,SIGN))
    confirm(engine,BASE,2)
    runtime = QuotaRuntime(engine,SyncCycle(Heartbeat(object()),PolicySync(object(),engine.cache)))
    native = NativeQuota(runtime,1,clock=lambda:clock.tick*1000,active=lambda _:True)
    native.observe(signal(clock.tick*1000))
    native.tick()
    return engine,clock,native


def test_current_quota_manual_lock_unlock_and_visibility(tmp_path):
    engine,clock,native = build_runtime(tmp_path)
    assert native.application_decision(APP).mode=="allow"
    clock.advance()
    native.observe(signal(clock.tick*1000))
    _,receipt = command(engine,"lock",BASE+clock.tick)
    assert receipt["status"]=="applied"
    native.tick()
    assert native.application_decision(APP).reason=="manual"
    assert native.application_decision(replace(APP,role="emergency")).mode=="exempt"
    clock.advance()
    native.observe(signal(clock.tick*1000))
    command(engine,"unlock",BASE+clock.tick)
    native.tick()
    assert native.application_decision(APP).mode=="allow"
    clock.advance()
    assert native.application_decision(APP).mode=="safe_stop"


def test_expired_view_and_unconfirmed_revision_release(tmp_path):
    engine,clock,native = build_runtime(tmp_path)
    clock.advance()
    native.observe(signal(clock.tick*1000))
    assert native.application_decision(APP).mode=="safe_stop"
    native.tick()
    assert native.application_decision(APP).mode=="allow"
    value = policy(version=3,weekday=3600)
    value["app_rules"] = [BLOCK]
    engine.cache.accept(sign_policy(value,SIGN))
    assert native.application_decision(APP).mode=="safe_stop"
    confirm(engine,BASE+clock.tick,3)
    native.tick()
    assert native.application_decision(APP).reason=="app_rule"


def test_app_matches_dns_between_command_commit_and_next_sample(tmp_path):
    engine, clock, native = build_runtime(tmp_path)
    original = engine.store.snapshot()
    for kind, mode, expected in (("lock", "restricted", "block"), ("unlock", "allowed", "allow")):
        clock.tick += 50_000
        _, ack = command(engine, kind, BASE + clock.tick)
        assert ack["status"] == "applied"
        assert native.domain_state().mode == mode
        assert native.application_decision(APP).mode == expected
        assert native.application_decision(replace(APP, role="school")).mode == "exempt"
        assert engine.store.snapshot() == original


def test_app_cannot_close_using_a_previously_locked_view(tmp_path):
    engine, clock, native = build_runtime(tmp_path)
    command(engine, "lock", BASE)
    assert native.tick()["reason"] == "manual"
    controller = AppController(native.application_decision, synthetic=True)
    target = SimpleNamespace(identity=APP, running=lambda:True,
                             request_close=lambda:pytest.fail("stale close after unlock"))
    clock.tick += 50_000
    command(engine, "unlock", BASE + clock.tick)
    assert controller.reconcile(APP, target).state == "not_restricted"


@pytest.mark.parametrize("damage", ["UPDATE lab_command_state SET sealed=zeroblob(64)",
                                    "DELETE FROM lab_command_state"])
def test_fresh_view_with_unreadable_command_state_fails_open(tmp_path, damage):
    from contextlib import closing

    engine, _, native = build_runtime(tmp_path)
    command(engine, "lock", BASE)
    assert native.tick()["reason"] == "manual"
    with closing(engine.journal._connect()) as db:
        db.execute(damage)
    assert native.domain_state().mode == "safe_stop"
    assert native.application_decision(APP).mode == "safe_stop"


def test_missing_command_state_is_not_silently_reset_on_reopen(tmp_path):
    from contextlib import closing
    from agent.sync.command_journal import CommandJournal

    engine, _, _ = build_runtime(tmp_path)
    journal = engine.journal
    command(engine, "lock", BASE)
    with closing(journal._connect()) as db:
        db.execute("DELETE FROM lab_command_state")
    with pytest.raises(ValueError, match="command state"):
        CommandJournal(journal.path, journal.device, journal.child, journal.key, synthetic=True)


@pytest.mark.parametrize("failure", ["visibility", "session", "clock", "wal"])
@pytest.mark.parametrize("route", ["app", "dns"])
def test_app_and_dns_do_not_reuse_authority_after_slow_read(tmp_path, monkeypatch, failure, route):
    engine, clock, native = build_runtime(tmp_path)
    command(engine, "lock", BASE)
    assert native.tick()["reason"] == "manual"
    current = engine.cache.current
    def read():
        value = current()
        if failure == "visibility":
            clock.tick = 900_000
        if failure == "session":
            native.active = lambda _:False
        if failure == "wal":
            raise RuntimeError("policy cache WAL required")
        return value

    def unavailable():
        raise OSError("clock unavailable")

    monkeypatch.setattr(engine.cache, "current", read)
    if failure == "clock":
        monkeypatch.setattr(engine.clock, "read", unavailable)
    decision = native.application_decision(APP) if route == "app" else native.domain_state()
    assert decision.mode == "safe_stop"


def test_manual_lock_requires_fresh_sampler_view_after_second_boundary(tmp_path):
    engine, clock, native = build_runtime(tmp_path)
    _, ack = command(engine, "lock", BASE)
    assert ack["status"] == "applied"
    assert native.tick()["reason"] == "manual"
    controller = AppController(native.application_decision, synthetic=True)
    assert controller.admission(APP) == AppOutcome("launch_denied", "manual")
    clock.advance()
    native.observe(signal(clock.tick*1000))
    # New visibility alone cannot extend the previous quota decision.
    assert controller.admission(APP) == AppOutcome("not_restricted", "scope_unavailable")
    native.tick()
    assert controller.admission(APP) == AppOutcome("launch_denied", "manual")


def test_owned_application_supervisor_only_reconciles_registered_targets():
    from agent.policy import app_controller

    assert hasattr(app_controller, "OwnedApplications"), "RED: no owned application supervisor"
    mode = ["allowed"]
    controller = AppController(lambda app: evaluate(
        app, [], view(mode[0], "manual" if mode[0] == "restricted" else "quota_available"),
        authorized=True), synthetic=True)
    registry = app_controller.OwnedApplications(controller)
    calls = []

    def target(identity):
        running = [True]

        def close():
            calls.append(identity.role)
            running[0] = False
            return True

        return SimpleNamespace(identity=identity, running=lambda: running[0], request_close=close)

    ordinary = target(APP)
    safe = target(replace(APP, role="school"))
    outside = target(APP)
    with registry.watch(APP, ordinary) as watched, registry.watch(safe.identity, safe):
        registry.poll(lambda: True)
        assert watched.outcome is None and not calls
        mode[0] = "restricted"
        registry.poll(lambda: True)
        assert watched.outcome == AppOutcome("closed", "manual")
        assert calls == ["ordinary"] and not ordinary.running()
        assert safe.running() and outside.running()
        registry.poll(lambda: True)
        assert calls == ["ordinary"]


def test_owned_application_rechecks_registration_after_slow_probe():
    from agent.policy import app_controller

    assert hasattr(app_controller, "OwnedApplications"), "RED: no owned application supervisor"
    controller = AppController(lambda app: evaluate(app, [BLOCK], view(), authorized=True),
                               synthetic=True)
    registry = app_controller.OwnedApplications(controller)
    live = [True]

    def running():
        live[0] = False
        return True

    target = SimpleNamespace(identity=APP, running=running,
                             request_close=lambda: pytest.fail("stale registration close"))
    with registry.watch(APP, target) as watched:
        registry.poll(lambda: live[0])
        assert watched.outcome is None
    live[0] = True
    registry.poll(lambda: live[0])


def test_owned_launch_rechecks_policy_after_process_start(monkeypatch):
    from contextlib import contextmanager
    from tools.app_lab import owned

    mode = ["allowed"]
    running = [True]

    def close():
        running[0] = False
        return True

    target = SimpleNamespace(identity=APP, running=lambda: running[0], request_close=close)

    @contextmanager
    def spawn(role):
        mode[0] = "restricted"
        yield target

    controller = AppController(lambda app: evaluate(
        app, [], view(mode[0], "manual" if mode[0] == "restricted" else "quota_available"),
        authorized=True), synthetic=True)
    monkeypatch.setattr(owned, "fixture_identity", lambda _: APP)
    monkeypatch.setattr(owned, "owned_window", spawn)
    with owned.admitted_window(controller) as (outcome, process):
        assert outcome == AppOutcome("closed", "manual"), "RED: stale launch admission"
        assert process is None and not running[0]


@pytest.mark.parametrize("route", ["app", "dns"])
def test_recovery_requires_new_quota_tick(tmp_path, route):
    engine, clock, native = build_runtime(tmp_path)
    command(engine, "lock", BASE)
    assert native.tick()["mode"] == "restricted"
    clock.tick += 10000
    native.observe(signal(clock.tick*1000, visible=False))
    clock.tick += 10000
    native.observe(signal(clock.tick*1000))
    def decision():
        return native.domain_state() if route == "dns" else native.application_decision(APP)
    assert decision().mode == "safe_stop"
    native.tick()
    assert decision().mode == ("restricted" if route == "dns" else "block")
