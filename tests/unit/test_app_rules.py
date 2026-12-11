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


@pytest.mark.parametrize("reason",["manual","schedule","quota_exhausted"])
def test_quota_restriction_precedes_allow(reason):
    assert evaluate(APP,[ALLOW],view("restricted",reason),authorized=True).reason==reason
    assert evaluate(APP,[ALLOW],view("restricted",reason),authorized=True).mode=="block"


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
