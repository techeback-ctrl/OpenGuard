"""Re-enrollment after a verified refresh rejection. Real TLS, synthetic Windows storage."""
import threading
import time

import pytest

from agent.service.runtime import ServiceRuntime
from agent.service.setup_ipc import valid_status
from agent.tray.setup import wizard_title
from test_product_lan import lan, provisioned_product


def until(predicate):
    end = time.monotonic() + 6
    while time.monotonic() < end:
        if predicate():
            return
        time.sleep(.05)
    raise AssertionError("No return to pairing after rejected session")


def revoked(lan):
    first = provisioned_product(lan)
    assert first.pair(lan.code, True)["paired"]
    old = first.credentials.record
    assert first.credentials()
    from agent.service.components import build_agent
    build_agent(first.root, first.credentials.scope(), first.transport, first.credentials,
                first.pipe, first.identity, first.signing_key, first.domains)
    lan.parent.send("/parent/devices/"+old["device_id"]+"/revoke", expected=303,
                    form={"csrf": lan.headers["X-CSRF-Token"], "confirmation": "revoke"})
    return old


def serve(core, monkeypatch, stop):
    def pipe(stop, ready):
        ready.set()
        stop.wait()

    def run(self, stop, ready):
        ready.set()
        self.credentials()
        stop.wait()
        return "stopped"

    monkeypatch.setattr(core.setup, "serve", pipe)
    monkeypatch.setattr(ServiceRuntime, "run", run)
    worker = threading.Thread(target=core.run, args=(stop, threading.Event()))
    worker.start()
    return worker


@pytest.mark.parametrize("lan", [True], indirect=True)
def test_revoked_repair_stops_old_session_before_new_consent(lan, monkeypatch):
    old = revoked(lan)
    core = provisioned_product(lan, initialize=False)
    stop = threading.Event()
    worker = serve(core, monkeypatch, stop)
    try:
        until(lambda: core.phase == "waiting" and core.credentials.scope() is None)
        model = core.status()
        assert valid_status(model) and not model["paired"] and model["device_id"] is None
        assert "ghép nối lại" in wizard_title(model).lower()
        assert core.runtime is None and core.credentials.vault.read() == old
        code = lan.parent.pair_code(lan.child, lan.headers, "Máy mới")
        assert not core.pair(code, False)["paired"]
        assert not core.pair(lan.code, True)["paired"]
        assert core.credentials.vault.read() == old
        core.credentials.retry = 0
        assert core.pair(code, True)["paired"]
        until(lambda: core.agent_ready.is_set() and core.phase == "running")
        assert core.credentials.record["device_id"] != old["device_id"]
        assert core.runtime.quota.activity.outbox.count() == 0
        assert not core.credentials.vault.runtime_name == "runtime"
        assert (lan.state/"runtime"/"outbox.db").exists()
        assert (lan.state/core.credentials.vault.runtime_name/"outbox.db").exists()
        current = core.credentials.scope()
    finally:
        stop.set()
        worker.join(8)
        assert not worker.is_alive()
    resumed = provisioned_product(lan, initialize=False)
    assert resumed.credentials.scope() == current and resumed.credentials()
    assert resumed.credentials.vault.policy_key(resumed.credentials.record)
    assert resumed.credentials.vault.runtime_name == core.credentials.vault.runtime_name
