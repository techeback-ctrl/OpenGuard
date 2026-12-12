"""The original enrollment must still authorize each live control operation."""
import json
from contextlib import closing

import pytest
from websockets.exceptions import ConnectionClosed, InvalidStatus
from websockets.sync.client import connect as websocket_connect

from server.commands import Commands
from server.db import connect
from server.device_auth import DeviceAuth
from server.devices import Devices
from server.policy import Policies
from shared.deletion import deletion_ack
from test_child_consent import lose_consent, observe_decryption
from test_commands import make_client, payload, status, submit
from test_dashboard_policy import draft, publish, view
from test_deletion import submit as erase
from test_enrollment import lab as base_lab, endpoint, enrolled, post, wss
from test_heartbeat import heartbeat, payload as beat
from test_parent_auth import request
from test_requests import lab, device


def policy(endpoint, device):
    headers = {"Authorization": "Bearer " + device["access_token"]}
    code, _, body, _ = request(endpoint, "/policy", headers=headers)
    return code, json.loads(body)


def snapshot(lab):
    with closing(connect(lab[0])) as db:
        return tuple(db.execute(query).fetchall() for query in (
            "SELECT last_seen,policy_version FROM device ORDER BY device_id",
            "SELECT command_id,status,ack FROM remote_command",
            "SELECT command_id FROM command_offer",
            "SELECT count(*) FROM audit_entry", "SELECT count(*) FROM policy_version"))


@pytest.mark.parametrize("cause", ["missing", "tamper", "owner"])
def test_heartbeat_cannot_advance_presence_or_expose_queue(lab, endpoint, device, cause):
    assert submit(lab, endpoint, payload(device))[0] == 202
    assert len(heartbeat(endpoint, device)[1]["pending_commands"]) == 1
    before = snapshot(lab)
    lose_consent(lab, device, cause)
    assert heartbeat(endpoint, device) == (401, {"error": "request rejected"})
    assert snapshot(lab) == before


@pytest.mark.parametrize("cause", ["missing", "tamper", "owner"])
def test_device_policy_rechecks_before_decryption(lab, endpoint, device, cause, monkeypatch):
    from server import policy as stored

    opened = []
    observe_decryption(stored, opened, monkeypatch)
    assert policy(endpoint, device)[0] == 200 and opened
    opened.clear()
    lose_consent(lab, device, cause)
    assert policy(endpoint, device) == (401, {"error": "request rejected"})
    assert not opened


@pytest.mark.parametrize("action", ["read", "publish", "issue"])
def test_no_parent_control_or_new_audit_on_invalid_receipt(lab, endpoint, device, action, monkeypatch):
    from server import policy as stored

    opened = []
    observe_decryption(stored, opened, monkeypatch)
    lose_consent(lab, device, "tamper")
    before = snapshot(lab)
    operations = {"read": lambda: view(endpoint, device),
                  "publish": lambda: publish(lab, endpoint, device, draft(1)),
                  "issue": lambda: submit(lab, endpoint, payload(device))}
    assert operations[action]() == (403, {"error": "request rejected"})
    assert snapshot(lab) == before and not opened


def test_unrelated_device_is_still_authorized(lab, endpoint, device):
    other = enrolled(lab, endpoint)
    lose_consent(lab, device, "missing")
    assert publish(lab, endpoint, other, draft())[0] == 201
    assert policy(endpoint, other)[0] == 200
    assert submit(lab, endpoint, payload(other))[0] == 202
    assert len(heartbeat(endpoint, other)[1]["pending_commands"]) == 1


def test_wss_denied_before_upgrade(lab, endpoint, device):
    lose_consent(lab, device, "missing")
    wss(endpoint, device["access_token"], False)


def connect_channel(endpoint, device, *, suffix="", copies=1):
    headers = [("Authorization", "Bearer " + device["access_token"])] * copies
    return websocket_connect(f"wss://localhost:{endpoint[0]}/commands{suffix}", ssl=endpoint[1],
                             additional_headers=headers, proxy=None, open_timeout=5)


def test_resume_without_receipts_rechecks_after_hello(lab, endpoint, device):
    with connect_channel(endpoint, device) as ws:
        assert json.loads(ws.recv(timeout=3))["type"] == "command_session"
        lose_consent(lab, device, "missing")
        ws.send(json.dumps({"type": "resume", "receipts": []}))
        with pytest.raises(ConnectionClosed):
            ws.recv(timeout=3)
        assert ws.close_code == 1008


def test_idle_connection_closes_on_next_poll(lab, endpoint, device, tmp_path):
    client, journal = make_client(device, endpoint, tmp_path)
    with client.session(device["access_token"]) as channel:
        lose_consent(lab, device, "tamper")
        with pytest.raises(ConnectionClosed):
            channel.receive(eligible=True, timeout=2)
        assert channel.ws.close_code == 1008
    assert not journal.pending() and journal.state()["bonus_sec"] == 0


def test_offer_cannot_mark_queued_command_delivered(lab, endpoint, device):
    assert submit(lab, endpoint, payload(device))[0] == 202
    before = snapshot(lab)
    lose_consent(lab, device, "missing")
    queue = Commands(lab[0], lab[1], b"m"*32)
    assert queue.offer(device["access_token"]) == (401, None)
    assert snapshot(lab) == before


def test_ack_requires_current_consent_and_durable_retry_is_idempotent(lab, endpoint, device, tmp_path):
    client, journal = make_client(device, endpoint, tmp_path)
    token = device["access_token"]
    data = payload(device)
    with client.session(token) as channel:
        assert submit(lab, endpoint, data)[0] == 202
        receipt = channel.receive(eligible=True, timeout=3)
        assert receipt["added_sec"] == 900
        with closing(connect(lab[0])) as db:
            binding = db.execute("SELECT * FROM enrollment_binding WHERE device_id=?",
                                 (device["device_id"],)).fetchone()
        lose_consent(lab, device, "missing")
        with pytest.raises(ConnectionClosed):
            channel.ack(receipt)
        assert channel.ws.close_code == 1008
    assert journal.pending() == [receipt]
    assert snapshot(lab)[1] == [(data["command_id"], "queued", None)]
    assert status(endpoint, data["command_id"])[1]["delivery_uncertain"]
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO enrollment_binding VALUES (?,?,?,?)", binding)
    with client.session(token) as channel:
        assert not journal.pending()
        assert channel.receive(eligible=True, timeout=0.4) is None
    assert journal.state()["bonus_sec"] == 900
    assert status(endpoint, data["command_id"])[1]["receipt"] == receipt


def test_already_committed_deletion_ack_can_still_reconcile(lab, endpoint, device):
    headers = {"Authorization": "Bearer " + device["access_token"]}
    assert erase(lab, endpoint, device["child_id"])[0] == 200
    state = request(endpoint, "/events/state", headers=headers)
    ack = deletion_ack(json.loads(state[2]))
    lose_consent(lab, device, "missing")
    code, confirmation = post(endpoint, "/deletion/ack", ack, headers)
    assert code == 200 and confirmation["ack_status"] == "confirmed"


def test_no_verifier_no_device_control(lab, endpoint, device):
    token = device["access_token"]
    version = DeviceAuth(lab[0]).lookup(token)
    presence = Devices(lab[0]).heartbeat(token, beat(device))
    revision = Policies(lab[0], lambda _: b"p"*32, b"s"*32).latest(token)
    assert version is None and presence == revision == (401, None)


def test_invalid_token_never_opens_a_consent_receipt(lab, monkeypatch):
    def forbidden(*args):
        pytest.fail("denied token opened a receipt")

    monkeypatch.setattr(lab[1], "has_consent", forbidden)
    queue = Commands(lab[0], lab[1], b"m"*32)
    assert queue.identity("wrong") is None and queue.offer("wrong") == (401, None)
    assert DeviceAuth(lab[0], consent=forbidden).lookup("wrong") is None


class TestVersionOnly:
    @pytest.fixture
    def lab(self, base_lab):
        return base_lab

    def test_version_requires_valid_enrollment(self, lab, endpoint):
        value = enrolled(lab, endpoint)
        wss(endpoint, value["access_token"], True)
        lose_consent(lab, value, "tamper")
        wss(endpoint, value["access_token"], False)

    @pytest.mark.parametrize("options", [{"suffix": "?unexpected=1"}, {"copies": 2}])
    def test_ambiguous_handshake_denied(self, lab, endpoint, options):
        value = enrolled(lab, endpoint)
        with pytest.raises(InvalidStatus) as error:
            with connect_channel(endpoint, value, **options):
                pytest.fail("ambiguous WSS upgrade accepted")
        assert error.value.response.status_code == 403


@pytest.mark.parametrize("during", ["resume", "ack"])
@pytest.mark.parametrize("lost,expected", [(True, 1008), (False, 1013)])
def test_timeout_reports_authorization_loss_only_if_verified(lab, endpoint, device, during, lost, expected):
    with connect_channel(endpoint, device) as ws:
        assert json.loads(ws.recv(timeout=3))["type"] == "command_session"
        if during == "ack":
            ws.send(json.dumps({"type": "resume", "receipts": []}))
            assert json.loads(ws.recv(timeout=3))["type"] == "resumed"
            assert submit(lab, endpoint, payload(device))[0] == 202
            assert json.loads(ws.recv(timeout=3))["type"] == "command"
        if lost:
            lose_consent(lab, device, "missing")
        with pytest.raises(ConnectionClosed):
            ws.recv(timeout=8)
        assert ws.close_code == expected
    with closing(connect(lab[0])) as db:
        assert not db.execute("SELECT 1 FROM remote_command WHERE ack IS NOT NULL").fetchall()


@pytest.mark.parametrize("cause", ["expired", "revoked"])
def test_no_new_commands_for_a_device_with_invalid_credentials(lab, endpoint, device, cause):
    data = payload(device)
    assert submit(lab, endpoint, data)[0] == 202
    before = snapshot(lab)
    with closing(connect(lab[0])) as db:
        if cause == "expired":
            db.execute("UPDATE device_credential SET expiry=1")
        else:
            db.execute("UPDATE device_credential SET revoked_at=1")
    assert publish(lab, endpoint, device, draft(1))[0] == 403
    assert submit(lab, endpoint, payload(device))[0] == 403
    assert status(endpoint, data["command_id"])[0] == 200
    assert snapshot(lab) == before
