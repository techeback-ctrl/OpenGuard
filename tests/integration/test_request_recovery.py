"""Child requests survive Core restart. Only HTTPS/WSS loopback crosses real sockets."""
import uuid
from contextlib import closing
from types import SimpleNamespace

import pytest

from agent.service.request_ipc import RequestPipeClient
from server.runtime import policy_key
from test_product_lan import compose, composition_only, lan, product


def request():
    return {"request_id": str(uuid.uuid4()), "kind": "extra_time", "subject_type": None, "subject": None}


def connect(family, version, *, sync=True):
    core = product(family, initialize=version == 1)
    if version == 1:
        device = core.pair(family.code, True)["device_id"]
        family.keys[device, family.child] = policy_key(family.server_root, device)
    service, token = compose(family, core, version)
    if sync:
        assert service.sync.sync.tick(token) == "empty"
    client = RequestPipeClient(core.pipe, 123)
    client.exchange = lambda msg: service.pipe.dispatch(msg, core.identity)
    return SimpleNamespace(client=client, source=service.pipe.requests, service=service,
                           token=token, box=service.sync.sync.outbox, core=core)


def intercept(current, sent, loss=None):
    wire = current.source.transport

    def exchange(route, token, data=None):
        if data is None:
            return wire.request(route, token)
        sent.append(data.copy())
        if loss == "before":
            raise ConnectionError("fixture interrupted before receipt")
        reply = wire.request(route, token, data)
        if loss == "after":
            raise TimeoutError("fixture lost receipt")
        return reply
    current.source.transport = SimpleNamespace(request=exchange)


@pytest.mark.parametrize("loss", ["before", "after"])
def test_restart_then_reconcile_before_explicit_retry(lan, loss):
    first, sent, form = connect(lan, 1), [], request()
    intercept(first, sent, loss)
    assert first.client.submit(form)["status"] == "uncertain"
    assert len(sent) == 1
    second = connect(lan, 2, sync=False)
    assert second.token != first.token
    intercept(second, sent)
    assert second.client.list()["status"] == "unavailable"
    assert second.service.sync.sync.tick(second.token) == "empty"
    view = second.client.list()
    again = second.client.list()
    assert view["requests"] == again["requests"] and view.get("retry") == again.get("retry")
    assert view["status"] == "online" and len(sent) == 1
    retry = {"request_id": form["request_id"]}
    if loss == "before":
        assert view["retry"] == form and view["requests"] == []
        assert second.client.submit(request())["status"] == "busy"
        assert second.client.submit(form)["status"] == "busy" and len(sent) == 1
        assert second.client.submit(retry)["status"] == "accepted"
        assert len(sent) == 2 and sent[0] == sent[1]
    else:
        assert view["retry"] is None and len(view["requests"]) == 1
    assert second.client.submit(retry)["status"] == "stale"
    assert len(sent) == (2 if loss == "before" else 1)
    assert second.client.list()["retry"] is None
    assert_grant(lan, second, form["request_id"])


def assert_grant(family, current, ident):
    route = "/parent/requests/" + ident + "/decision"
    decision = {"decision": "grant", "expected_version": None}
    commands = current.service.command_client
    with commands.session(current.token) as channel:
        family.parent.send(route, data=decision, headers=family.headers)
        receipt = channel.receive(eligible=True, timeout=5)
        assert receipt["status"] == "applied" and receipt["added_sec"] == 900
        channel.ack(receipt)
        family.parent.send(route, data=decision, headers=family.headers)
    row, = current.client.list()["requests"]
    assert row["request_id"] == ident and row["effect"]["status"] == "applied"
    assert commands.journal.state()["bonus_sec"] == 900
    audit = current.service.pipe.audit.read(1)["audit"]["entries"]
    assert sum(row["audit_id"] == "request:" + ident for row in audit) == 1


def test_old_window_cannot_replay_an_acknowledged_request_or_replace_a_new_one(lan):
    current, sent, first = connect(lan, 1), [], request()
    intercept(current, sent, "after")
    assert current.client.submit(first)["status"] == "uncertain"
    assert current.client.list().get("retry", "missing") is None
    second = {**request(), "kind": "mistaken_block", "subject_type": "app", "subject": "notes.exe"}
    current.source.transport = current.core.transport
    intercept(current, sent, "before")
    assert current.client.submit(second)["status"] == "uncertain"
    assert current.client.submit({"request_id": first["request_id"]})["status"] == "stale"
    assert current.client.submit({**second, "subject": "other.exe"})["status"] == "busy"
    assert current.client.list()["retry"] == second and len(sent) == 2


def test_after_commit_storage_failure_reconciles_by_read_without_another_post(lan):
    current, sent, form = connect(lan, 1), [], request()
    wire = current.source.transport

    def exchange(route, token, data=None):
        if data is not None:
            sent.append(data.copy())
            with closing(current.box._connect()) as db:
                db.execute("""CREATE TRIGGER fail_ack BEFORE UPDATE ON pending_request
                              BEGIN SELECT RAISE(ABORT, 'fixture failure'); END""")
        return wire.request(route, token, data)
    current.source.transport = SimpleNamespace(request=exchange)
    assert current.client.submit(form)["status"] == "uncertain"
    assert current.client.list()["status"] == "unavailable"
    with closing(current.box._connect()) as db:
        db.execute("DROP TRIGGER fail_ack")
    view = current.client.list()
    assert view["retry"] is None and view["requests"][0]["request_id"] == form["request_id"]
    assert len(sent) == 1
