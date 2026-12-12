"""A surviving 72-hour cache cannot stand in for a post-disconnect confirmation."""
import threading
from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from agent.sync.commands import CommandConnection
from agent.sync.managed import RotatingCommandClient
from test_dashboard_policy import draft, path
from test_dns_service import wait_until
from test_product_journey import configure_workers, enroll, journey, observed_ack, sample
from test_product_lan import lan
from test_startup_commands import queue
from test_windows_quota_native import running


def publish(family, previous):
    policy = {**draft(previous), "schedule": "0"*336}
    route = path(family.core.credentials.scope())
    reply = family.parent.send(route, data=policy, headers=family.headers, expected=201)
    assert reply["version"] == previous + 1


@contextmanager
def disconnected(family, monkeypatch):
    configure_workers(monkeypatch, family.clock)
    core = enroll(family, None)
    lost, retry = threading.Event(), threading.Event()
    original = RotatingCommandClient._consume

    def drop_once(self, channel, *args):
        if lost.is_set():
            return original(self, channel, *args)
        channel.ws.close()
        lost.set()
        assert retry.wait(8)

    monkeypatch.setattr(RotatingCommandClient, "_consume", drop_once)
    with running(core):
        try:
            assert core.agent_ready.wait(5)
            assert sample(family, 0, active=False)["mode"] == "allowed"
            assert lost.wait(5)
            assert sample(family, .25, active=False)["mode"] == "allowed"
            publish(family, 1)
            yield core.runtime, retry
        finally:
            retry.set()


def record_authority(service, monkeypatch):
    seen = []
    engine = service.quota.runtime.engine
    apply = engine.journal.apply

    def inspect(*args, **kwargs):
        seen.append((engine.cache.current()["version"], engine.clock.read()[1],
                     service.quota.domain_state().mode))
        return apply(*args, **kwargs)

    monkeypatch.setattr(engine.journal, "apply", inspect)
    return seen


@pytest.mark.parametrize("edit_again", [False, True])
def test_reconnect_confirms_current_revision_before_new_effect(journey, monkeypatch, edit_again):
    with disconnected(journey, monkeypatch) as (service, retry):
        runtime = service.quota.runtime
        seen = record_authority(service, monkeypatch)
        request = runtime.cycle.policy.transport.request

        def fetch(route, *args):
            if route == "/policy" and edit_again:
                publish(journey, 2)
            return request(route, *args)

        monkeypatch.setattr(runtime.cycle.policy, "transport", SimpleNamespace(request=fetch))
        before = runtime.engine.store.snapshot()
        count = service.sync.sync.outbox.count()
        ident = queue(journey, "add15")
        retry.set()
        assert observed_ack(journey, ident, added=900)["status"] == "applied"
        version = 3 if edit_again else 2
        assert seen == [(version, version, "restricted")]
        assert runtime.engine.store.snapshot() == before and service.sync.sync.outbox.count() == count
        assert runtime.cycle.heartbeat.next_due == 60
        assert journey.visits.count(("http", "/heartbeat")) == 2 + int(edit_again)
        assert journey.visits.count(("websocket", "/commands")) == 2
        assert journey.visits[-1] == ("websocket", "/commands")
        assert sample(journey, 60, active=False)["reason"] == "schedule"
        assert journey.visits.count(("http", "/heartbeat")) == 3 + int(edit_again)


def watch_recheck(client, monkeypatch):
    done = threading.Event()
    check = client.confirm_reconnect

    def watched(*args):
        try:
            return check(*args)
        finally:
            done.set()

    monkeypatch.setattr(client, "confirm_reconnect", watched)
    return done


@pytest.mark.parametrize("fault", ["offline", "signature", "hidden", "rotation", "suspend", "stop"])
def test_no_offer_or_effect_on_interrupted_recheck(journey, monkeypatch, fault):
    with disconnected(journey, monkeypatch) as (service, retry):
        runtime = service.quota.runtime
        anchor = runtime.engine.clock.anchor
        request = runtime.cycle.heartbeat.transport.request
        seen = record_authority(service, monkeypatch)
        checked = threading.Event()
        done = watch_recheck(service.command_client, monkeypatch)

        def interrupt(route, *args):
            checked.set()
            if fault == "offline":
                raise TimeoutError()
            value = request(route, *args)
            if fault == "signature" and route == "/policy":
                value["integrity_marker"] = "0"*64
            elif fault == "hidden":
                service.quota.clear("session_inactive")
            elif fault == "rotation":
                service.credentials.reject(service.credentials())
            elif fault == "suspend":
                service.on_power_event(4)
            elif fault == "stop":
                service._stop.set()
            return value

        for owner in (runtime.cycle.heartbeat, runtime.cycle.policy):
            monkeypatch.setattr(owner, "transport", SimpleNamespace(request=interrupt))
        ident = queue(journey, "lock")
        retry.set()
        assert done.wait(5) and checked.is_set() and not seen
        if fault == "offline":
            assert runtime.engine.clock.anchor == anchor and service.quota.eligible()
        if fault in ("signature", "suspend"):
            assert runtime.engine.clock.anchor is None
        row = journey.parent.send("/commands/" + ident)
        assert row["status"] == "queued" and not row["delivery_uncertain"] and "receipt" not in row
        assert not runtime.engine.journal.state()["manual_locked"]
        assert journey.visits.count(("websocket", "/commands")) == 1


def test_visible_again_rechecks_signed_but_unconfirmed_download_before_next_due(journey, monkeypatch):
    with disconnected(journey, monkeypatch) as (service, retry):
        runtime = service.quota.runtime
        request = runtime.cycle.policy.transport.request
        done = watch_recheck(service.command_client, monkeypatch)
        seen = record_authority(service, monkeypatch)

        def hide(*args):
            value = request(*args)
            service.quota.clear("session_inactive")
            return value

        monkeypatch.setattr(runtime.cycle.policy, "transport", SimpleNamespace(request=hide))
        ident = queue(journey, "lock")
        retry.set()
        assert done.wait(5) and not seen
        assert runtime.engine.cache.current()["version"] == 2 and not service.quota.eligible()
        assert sample(journey, .5, active=False)["mode"] == "safe_stop"
        assert observed_ack(journey, ident)["manual_locked"]
        assert seen == [(2, 2, "restricted")] and runtime.cycle.heartbeat.next_due == 60


def track_resume(service, monkeypatch):
    pending = []
    heartbeat = service.quota.runtime.cycle.heartbeat
    request = heartbeat.transport.request

    def check(*args):
        pending.append(service.command_client.journal.needs_resume())
        return request(*args)

    monkeypatch.setattr(heartbeat, "transport", SimpleNamespace(request=check))
    return pending


def test_lost_ack_reconciles_before_rechecking_for_next_offer(journey, monkeypatch):
    configure_workers(monkeypatch, journey.clock)
    core = enroll(journey, None)
    first = queue(journey, "add15")
    committed, release = threading.Event(), threading.Event()
    ack = CommandConnection.ack

    def lose_once(channel, receipt):
        if committed.is_set():
            return ack(channel, receipt)
        channel.ws.close()
        committed.set()
        assert release.wait(8)
        raise OSError("interrupted after commit")

    monkeypatch.setattr(CommandConnection, "ack", lose_once)
    with running(core):
        try:
            assert core.agent_ready.wait(5)
            assert sample(journey, 0, active=False)["mode"] == "allowed"
            assert committed.wait(5)
            service = core.runtime
            seen = record_authority(service, monkeypatch)
            pending = track_resume(service, monkeypatch)
            assert sample(journey, .25, active=False)["mode"] == "allowed"
            publish(journey, 1)
            second = queue(journey, "lock")
            release.set()
            observed_ack(journey, first, added=900)
            wait_until(lambda: not service.command_client.journal.needs_resume())
            assert observed_ack(journey, second)["manual_locked"]
            assert pending == [False] and seen == [(2, 2, "restricted")]
            assert service.command_client.journal.state()["bonus_sec"] == 900
        finally:
            release.set()


def test_failed_initial_upgrade_also_requires_fresh_policy(journey, monkeypatch):
    configure_workers(monkeypatch, journey.clock)
    core = enroll(journey, None)
    failed, retry = threading.Event(), threading.Event()
    session = RotatingCommandClient.session

    @contextmanager
    def fail_first(self, token):
        if not failed.is_set():
            failed.set()
            assert retry.wait(8)
            raise OSError("upgrade unavailable")
        with session(self, token) as channel:
            yield channel

    monkeypatch.setattr(RotatingCommandClient, "session", fail_first)
    with running(core):
        try:
            assert core.agent_ready.wait(5)
            assert sample(journey, 0, active=False)["mode"] == "allowed"
            assert failed.wait(5)
            assert sample(journey, .25, active=False)["mode"] == "allowed"
            publish(journey, 1)
            seen = record_authority(core.runtime, monkeypatch)
            ident = queue(journey, "unlock")
            retry.set()
            assert not observed_ack(journey, ident)["manual_locked"]
            assert journey.visits.count(("websocket", "/commands")) == 1
            assert seen == [(2, 2, "restricted")]
        finally:
            retry.set()
