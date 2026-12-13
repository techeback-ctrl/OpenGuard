"""One authenticated child request, detached from activity batches and their cutoffs."""
import uuid
from contextlib import closing
from types import SimpleNamespace

import pytest

from agent.sync.outbox import Outbox
from agent.sync.request_source import ChildRequestSource
from shared.events import ANCHOR_US, RETENTION_US
from shared.pinned_https import RemoteRejected
from shared.policy_crypto import open_json, seal_json
from test_event_outbox import BASE, DOMAINS, KEY, event, queue, state


def form():
    return {"request_id": str(uuid.uuid4()), "kind": "mistaken_block",
            "subject_type": "app", "subject": "fixture.exe"}


def reopened(box):
    return Outbox(box.path, "device", "child", KEY, DOMAINS, synthetic=True,
                  initialize=False, clock=box.clock)


def stored(box):
    with closing(box._connect()) as db:
        sealed, = db.execute("SELECT sealed FROM pending_request WHERE slot=1").fetchone()
    return open_json(sealed, box.key, box._aad("pending_request"))


class Wire:
    now = BASE
    authority = True
    reject = None
    receipt = None

    def __init__(self):
        self.writes = []
        self.rows = []

    def request(self, route, token, data=None):
        assert route == "/device/requests" and token == "test"
        if self.reject:
            raise RemoteRejected(self.reject)
        if data is not None:
            self.writes.append(data.copy())
            if self.receipt is not None:
                return self.receipt
            raise ConnectionError("interrupted")
        return {"device_id": "device", "child_id": "child", "server_time_utc": self.now,
                "requests": self.rows, "truncated": True}


class Identity:
    def __init__(self, wire):
        self.wire = wire

    def __call__(self):
        return "test"

    def current(self, token):
        return self.wire.authority and token == "test"

    def reject(self, token):
        self.wire.authority = False


def source(wire, box):
    return ChildRequestSource(wire, Identity(wire), box, durable=True)


def row(data):
    return {**data, "device_id": "device", "child_id": "child", "status": "pending",
            "response": None, "requested_at": BASE, "decided_at": None, "current_version": 1, "effect": None}


@pytest.fixture
def saved(queue):
    box, clock = queue
    box.reconcile(state())
    wire, data = Wire(), form()
    client = source(wire, box)
    assert client.submit(data)["status"] == "uncertain" and len(wire.writes) == 1
    return SimpleNamespace(box=box, clock=clock, wire=wire, data=data, client=client,
                           retry={"request_id": data["request_id"]})


def test_stage_before_first_network_write_and_preserve_activity_when_upgrading(queue):
    box, clock = queue
    box.reconcile(state())
    box.enqueue(str(uuid.uuid4()), event(), BASE)
    batch = box.prepare()
    with closing(box._connect()) as db:
        db.execute("DROP TABLE IF EXISTS pending_request")
        db.execute("PRAGMA user_version=0")
    upgraded = reopened(box)
    assert stored(upgraded) is None
    upgraded.reconcile(state())
    assert upgraded.prepare() == batch
    data, wire = form(), Wire()

    def stopped(route, token, value):
        assert value == {**data, "device_id": "device"}
        assert stored(upgraded) == [BASE, data]
        raise InterruptedError("before write")
    wire.request = stopped
    assert source(wire, upgraded).submit(data)["status"] == "uncertain"
    assert stored(reopened(upgraded)) == [BASE, data]


def test_retry_does_not_extend_retention_or_delete_an_unrelated_business_request(saved):
    box, wire = saved.box, saved.wire
    wire.now += 10
    box.reconcile(state(wire.now, 1, wire.now - 1))
    assert saved.client.read()["retry"] == saved.data
    assert saved.client.submit(saved.retry)["status"] == "uncertain"
    assert len(wire.writes) == 2 and stored(box) == [BASE, saved.data]
    wire.now = BASE + RETENTION_US - 1
    box.reconcile(state(wire.now, 1, BASE + 9))
    assert saved.client.read()["retry"] == saved.data
    saved.clock[0] = .000001
    assert box.retention_cleanup() == "ok"
    assert stored(box) is None
    wire.now += 1
    assert saved.client.submit(saved.retry)["status"] == "stale" and len(wire.writes) == 2


@pytest.mark.parametrize("case", ["restart", "expired", "backward", "unauthorized", "forbidden", "lost", "rollback"])
def test_unverified_views_never_reveal_or_submit_the_saved_subject(saved, case):
    wire, client = saved.wire, saved.client
    if case == "restart":
        client = source(wire, reopened(saved.box))
    elif case == "expired":
        saved.clock[0] = ANCHOR_US / 1_000_000 + 1
    elif case == "backward":
        saved.clock[0] = -1
    elif case == "lost":
        wire.authority = False
    elif case == "rollback":
        wire.now -= 1
    else:
        wire.reject = 401 if case == "unauthorized" else 403
    result = client.read()
    assert result["status"] == "unavailable" and "retry" not in result and not result["requests"]
    assert client.submit(saved.retry)["status"] != "accepted"
    assert len(wire.writes) == 1 and stored(saved.box) == [BASE, saved.data]


@pytest.mark.parametrize("change", [{"child_id": "other"}, {"device_id": "another"},
                                    {"subject": "other.exe"}, {"kind": "extra_time"},
                                    {"subject_type": "domain"}, {"token": "forbidden"}])
def test_conflicting_post_and_list_receipts_do_not_clear_or_replace_the_original(saved, change):
    saved.wire.receipt = {**row(saved.data), **change}
    assert saved.client.submit(saved.retry)["status"] == "uncertain"
    saved.wire.rows = [saved.wire.receipt]
    assert saved.client.read()["status"] == "unavailable"
    assert stored(saved.box) == [BASE, saved.data]


def test_receipt_rechecked_at_retry_and_authority_rechecked_after_io(saved):
    saved.wire.rows = [row(saved.data)]
    assert saved.client.submit(saved.retry)["status"] == "accepted"
    assert len(saved.wire.writes) == 1 and stored(saved.box) is None
    wire = saved.wire
    original = wire.request

    def switched(*args):
        wire.authority = False
        return original(*args)
    wire.request = switched
    assert saved.client.read()["status"] == "unavailable"


@pytest.mark.parametrize("change", ["drop", "delete", "downgrade", "future", "wrong_aad", "type", "extra", "invalid"])
def test_restart_rejects_corrupted_retry_storage_without_silent_repair(saved, change):
    box = saved.box
    with closing(box._connect()) as db:
        sql = {"drop": "DROP TABLE pending_request", "delete": "DELETE FROM pending_request",
               "downgrade": "PRAGMA user_version=0", "future": "PRAGMA user_version=2"}
        if change in sql:
            db.execute(sql[change])
        else:
            values = {"wrong_aad": [BASE, saved.data], "type": [False, saved.data],
                      "extra": [BASE, {**saved.data, "notes": "x"}],
                      "invalid": [BASE, {**saved.data, "subject": "private/file.exe"}]}
            purpose = "state" if change == "wrong_aad" else "pending_request"
            db.execute("UPDATE pending_request SET sealed=?",
                       (seal_json(values[change], KEY, box._aad(purpose)),))
    with pytest.raises(ValueError):
        reopened(box)


def test_local_write_failure_stops_before_network(queue):
    box, _ = queue
    box.reconcile(state())
    wire = Wire()
    with closing(box._connect()) as db:
        db.execute("""CREATE TRIGGER fail_write BEFORE UPDATE ON pending_request
                   BEGIN SELECT RAISE(ABORT, 'fixture'); END""")
    assert source(wire, box).submit(form())["status"] == "uncertain"
    assert not wire.writes and stored(box) is None


def test_an_old_button_does_not_clear_someone_elses_matching_request(saved):
    saved.wire.rows = [row(saved.data)]
    assert saved.client.submit({"request_id": str(uuid.uuid4())})["status"] == "stale"
    assert stored(saved.box) == [BASE, saved.data] and len(saved.wire.writes) == 1
    assert saved.client.read()["retry"] is None and stored(saved.box) is None


@pytest.mark.parametrize("status", [400, 401, 403, 409, 429, 503])
def test_rejection_is_not_an_ack_and_transient_failures_retain_the_original(saved, status):
    original = saved.wire.request

    def refusal(route, token, data=None):
        if data is None:
            return original(route, token)
        raise RemoteRejected(status)
    saved.wire.request = refusal
    assert saved.client.submit(saved.retry)["status"] == ("uncertain" if status == 503 else "rejected")
    assert stored(saved.box) == (None if status in (400, 409) else [BASE, saved.data])
    assert saved.wire.authority == (status not in (401, 403))


def test_stale_post_receipt_is_not_used_as_confirmation(saved):
    saved.wire.receipt = {**row(saved.data), "requested_at": BASE - RETENTION_US}
    assert saved.client.submit(saved.retry)["status"] == "uncertain"
    assert stored(saved.box) == [BASE, saved.data]


def test_expiring_while_waiting_for_the_list_cannot_restart_an_old_request(saved):
    saved.box.reconcile(state(BASE + RETENTION_US - 1))
    saved.wire.now = BASE + RETENTION_US
    assert saved.client.submit(saved.retry)["status"] == "stale"
    assert len(saved.wire.writes) == 1 and stored(saved.box) is None
