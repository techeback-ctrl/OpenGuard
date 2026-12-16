"""A real manual denial can straddle a sampler second before outbox insertion."""
import pytest

from agent.policy.app_controller import AppController, AppOutcome
from agent.policy.app_rules import AppIdentity
from test_dns_activity_scope import owned_dns
from test_native_quota import signal
from test_quota_engine import BASE, command


@pytest.mark.parametrize("change", ["second", "hidden", "stop", "deletion", "unlock", "epoch", "disabled"])
def test_app_denial_scope_at_collection(owned_dns, monkeypatch, change):
    lab = owned_dns
    service = lab.service
    service.app_controller = AppController(service._app_decision, synthetic=True)
    command(lab.engine, "lock", BASE + lab.clock.tick)
    admit = service.app_controller.admission

    def transition(identity):
        outcome = admit(identity)
        lab.clock.tick += 300_000 if change == "second" else 1
        now = BASE + lab.clock.tick
        if change == "hidden":
            lab.quota.observe(signal(lab.clock.tick * 1000, visible=False))
        elif change == "stop":
            service._stop.set()
        elif change == "deletion":
            lab.outbox.reconcile({"device_id": "device", "child_id": "child", "server_time_utc": now,
                                  "current_generation": 1, "deleted_through": now - 1})
        elif change == "unlock":
            command(lab.engine, "unlock", now)
        elif change == "epoch":
            lab.quota.runtime.invalidate("test")
        elif change == "disabled":
            lab.quota.view = {**lab.quota.view, "collection": False}
        return outcome

    monkeypatch.setattr(service.app_controller, "admission", transition)
    app = AppIdentity("ordinary.exe", "b" * 64, "ordinary")
    assert service.lab_application_admission(app) == AppOutcome("launch_denied", "manual")
    if change == "second":
        assert lab.engine.clock.read()[0] >= lab.quota.view["valid_until_us"]
        assert lab.outbox.count() == 1, "lost blocked_app across sampler second"
        event, = lab.outbox.prepare()["events"]
        assert (event["type"], event["subject"], len(event)) == ("blocked_app", app.name, 7)
    else:
        assert lab.outbox.count() == 0


def test_app_denial_rechecks_visibility_after_writer_wait(owned_dns, monkeypatch):
    lab = owned_dns
    service = lab.service
    service.app_controller = AppController(service._app_decision, synthetic=True)
    command(lab.engine, "lock", BASE + lab.clock.tick)
    connect = lab.outbox._connect

    def interrupted(*args, **kwargs):
        lab.clock.tick += 1
        lab.quota.observe(signal(lab.clock.tick * 1000, visible=False))
        return connect(*args, **kwargs)

    monkeypatch.setattr(lab.outbox, "_connect", interrupted)
    app = AppIdentity("ordinary.exe", "b" * 64, "ordinary")
    assert service.lab_application_admission(app) == AppOutcome("launch_denied", "manual")
    monkeypatch.setattr(lab.outbox, "_connect", connect)
    assert lab.outbox.count() == 0
