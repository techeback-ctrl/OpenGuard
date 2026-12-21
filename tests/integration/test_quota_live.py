"""Pinned live heartbeat/policy, WSS command ACK and deletion against quota."""
import time
from dataclasses import replace

import pytest

from agent.policy.verify import PolicyCache
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync,SyncCycle
from agent.time.quota import QuotaEngine
from agent.time.runtime import QuotaRuntime
from agent.time.usage import Sample
from server.app import create_app
from server.policy import Policies
from shared.commands import local_day
from test_enrollment import lab as base_lab,endpoint,enrolled
from test_commands import make_client,payload,submit,status,KEY
from test_propagation import candidate,transport
from test_deletion import submit as erase

SIGN,SERVER_STORAGE,AGENT_STORAGE = b"p"*32,b"s"*32,b"a"*32
ACTIVE = Sample(True,True,False,False,True,0)


@pytest.fixture
def lab(base_lab):
    path,svc,_ = base_lab
    app = create_app(db_path=path,enrollment_key=svc.key,consent_cipher=svc.cipher,
                     policy_keys=lambda _:SIGN,policy_storage_key=SERVER_STORAGE,
                     command_storage_key=KEY,event_storage_key=b"v"*32,event_domains=("school.test",))
    return path,svc,app


def compose(lab,endpoint,tmp_path):
    tokens = enrolled(lab,endpoint)
    policy = candidate(tokens,1)
    policy["quota"] = {"weekday_sec":180,"weekend_sec":180}
    Policies(lab[0],lambda _:SIGN,SERVER_STORAGE).publish(policy)
    wire = transport(endpoint,tmp_path)
    client,journal = make_client(tokens,endpoint,tmp_path)
    cache = PolicyCache(tmp_path/"quota-policy.db",journal.device,journal.child,SIGN,AGENT_STORAGE)
    engine = QuotaEngine(journal,cache,synthetic=True,initialize=True)
    runtime = QuotaRuntime(engine,SyncCycle(Heartbeat(wire),PolicySync(wire,cache)))
    return tokens,client,engine,runtime


def settled(engine,sample):
    deadline = time.monotonic()+3
    while time.monotonic()<deadline:
        value = engine.tick(sample)
        if value["mode"]!="safe_stop":
            return value
        time.sleep(0.02)
    pytest.fail("authenticated command time not reconciled",pytrace=False)


def execute(lab,endpoint,tokens,channel,engine,kind):
    data = payload(tokens,kind)
    assert submit(lab,endpoint,data)[0]==202
    ack = channel.receive(eligible=engine.command_eligible(ACTIVE),timeout=5)
    assert ack and ack["status"]=="applied"
    channel.ack(ack)
    assert status(endpoint,data["command_id"])[1]["receipt"]==ack
    return settled(engine,replace(ACTIVE,idle_sec=300))


def test_quota_live_policy_commands_and_delete(lab,endpoint,tmp_path):
    tokens,client,engine,runtime = compose(lab,endpoint,tmp_path)
    token = tokens["access_token"]
    view = runtime.step(token,ACTIVE,local_day(lab[1].clock()))
    assert view["used_sec"]==1 and view["remaining_sec"]==179
    with client.session(token) as channel:
        assert execute(lab,endpoint,tokens,channel,engine,"lock")["reason"]=="manual"
        assert execute(lab,endpoint,tokens,channel,engine,"add15")["remaining_sec"]==1079
        assert execute(lab,endpoint,tokens,channel,engine,"unlock")["mode"]=="allowed"
    code,_ = erase(lab,endpoint,tokens["child_id"])
    assert code==200
    assert engine.store.snapshot()["used_sec"]==1
    assert runtime.heartbeat_payload(ACTIVE,view["quota_period"])["quota_used_sec"]==1
    restored = QuotaEngine(engine.journal,engine.cache,synthetic=True)
    assert restored.tick(ACTIVE)["mode"]=="safe_stop"
    assert restored.store.snapshot()["used_sec"]==1
    assert restored.journal.state()["bonus_sec"]==900


def test_parent_revises_policy_between_heartbeat_and_download(lab, endpoint, tmp_path, monkeypatch):
    from test_dashboard_policy import draft, publish

    device, _, engine, runtime = compose(lab, endpoint, tmp_path)
    token = device["access_token"]
    day = local_day(lab[1].clock())
    heartbeat = runtime.cycle.heartbeat
    now = [0]
    heartbeat.clock = lambda: now[0]
    assert runtime.step(token, ACTIVE, day)["used_sec"] == 1
    assert publish(lab, endpoint, device, draft(1))[0] == 201
    now[0] = 60
    request = heartbeat.transport.request
    seen = []

    def interleave(route, access, data=None):
        seen.append((route, data and data["policy_version"]))
        if route == "/policy":
            revised = {**draft(2), "quota": {"weekday_sec": 0, "weekend_sec": 0}}
            assert publish(lab, endpoint, device, revised)[0] == 201
        return request(route, access, data)

    monkeypatch.setattr(heartbeat.transport, "request", interleave)
    view = runtime.step(token, ACTIVE, day)
    assert engine.cache.current()["version"] == 3
    assert view["mode"] == "restricted" and view["reason"] == "quota_exhausted"
    assert runtime.latest_version == 3 and view["used_sec"] == 1
    assert engine.journal.state()["bonus_sec"] == 0
    assert seen == [("/heartbeat", 1), ("/policy", None), ("/heartbeat", 3)]
    assert heartbeat.next_due == 120 and runtime.cycle.policy_state == "updated"


def test_parent_sees_only_confirmed_device_balance(lab, endpoint, tmp_path):
    from test_enrollment import SESSION
    from test_report_ui import read_page
    from test_heartbeat import heartbeat, payload as packet

    tokens, client, engine, runtime = compose(lab, endpoint, tmp_path)
    today = local_day(lab[1].clock())
    view = runtime.step(tokens["access_token"], ACTIVE, today)
    data = runtime.heartbeat_payload(ACTIVE, today)
    assert data.pop("balance_version") == 1
    assert data["remaining_sec"] == view["remaining_sec"] == 179

    def page():
        code, _, body = read_page(endpoint, "/ui/parent", SESSION)
        assert code == 200
        return body.decode() if isinstance(body, bytes) else body

    assert "00:02:59" not in page()
    runtime.cycle.heartbeat.next_due = None
    assert runtime.synchronize(tokens["access_token"], ACTIVE, today)
    assert "Còn lại" in page() and "00:02:59" in page()
    assert heartbeat(endpoint, tokens, packet(tokens, **dict(data, remaining_sec=True), policy_version=1))[0] == 400
    assert heartbeat(endpoint, tokens, packet(tokens, **dict(data, remaining_sec=0), policy_version=1))[0] == 200
    assert "00:00:00" in page()
    Policies(lab[0], lambda _: SIGN, SERVER_STORAGE).publish(candidate(tokens, 2))
    assert "00:00:00" not in page()
    assert heartbeat(endpoint, tokens, packet(tokens, **dict(data, quota_period="2001-01-01"), policy_version=1))[0] == 200
    assert "00:02:59" not in page()
    runtime.invalidate("test")
    assert "remaining_sec" not in runtime.heartbeat_payload(ACTIVE, today)
