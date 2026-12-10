"""Real HTTPS heartbeat integration with the existing enrollment lab."""
from contextlib import closing
from datetime import date

import pytest

from test_enrollment import lab, endpoint, enrolled, post
from server.db import connect


def payload(tokens, **changes):
    return {"device_id": tokens["device_id"], "status": "online",
            "policy_version": 0, "quota_period": date.today().isoformat(),
            "quota_used_sec": 30, **changes}


def heartbeat(endpoint, tokens, data=None, token=None):
    headers = {"Authorization": "Bearer " + (token or tokens["access_token"])}
    return post(endpoint, "/heartbeat", data or payload(tokens), headers)


def test_authenticated_heartbeat_current_state(lab, endpoint):
    tokens = enrolled(lab, endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET policy_version=2 WHERE device_id=?",
                   (tokens["device_id"],))
    status, result = heartbeat(endpoint, tokens)
    assert status == 200
    assert result["latest_policy_version"] == 2
    assert type(result["server_time_utc"]) is int
    with closing(connect(lab[0])) as db:
        state = db.execute("SELECT last_seen,policy_version FROM device WHERE device_id=?",
                           (tokens["device_id"],)).fetchone()
        assert state == (result["server_time_utc"], 2)
    status, again = heartbeat(endpoint, tokens)
    assert status == 200 and again["server_time_utc"] >= result["server_time_utc"]
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM device").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM activity_event").fetchone()[0] == 0
        assert db.execute("SELECT last_seen FROM device").fetchone()[0] == again["server_time_utc"]


@pytest.mark.parametrize("change,expected", [
    ({"device_id": "wrong"}, 403), ({"policy_version": -1}, 400),
    ({"policy_version": True}, 400), ({"policy_version": 1}, 409),
    ({"quota_used_sec": -1}, 400), ({"quota_used_sec": 86401}, 400),
    ({"quota_period": "2026-02-30"}, 400), ({"status": "unexpected"}, 400),
    ({"extra": "not-allowed"}, 400)])
def test_invalid_heartbeat_does_not_write(lab, endpoint, change, expected):
    tokens = enrolled(lab, endpoint)
    assert heartbeat(endpoint, tokens, payload(tokens, **change))[0] == expected
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT last_seen FROM device").fetchone()[0] is None


@pytest.mark.parametrize("reason", ["wrong", "expired", "revoked", "device", "refresh"])
def test_heartbeat_credentials_fail_closed(lab, endpoint, reason):
    tokens = enrolled(lab, endpoint)
    access = tokens["access_token"]
    with closing(connect(lab[0])) as db:
        if reason == "wrong":
            access = "wrong"
        elif reason == "expired":
            db.execute("UPDATE device_access SET expiry=0")
        elif reason == "revoked":
            db.execute("UPDATE device_credential SET revoked_at=0")
        elif reason == "device":
            db.execute("UPDATE device SET status='revoked'")
        else:
            db.execute("UPDATE device_credential SET expiry=0")
    assert heartbeat(endpoint, tokens, token=access)[0] == 401
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT last_seen FROM device").fetchone()[0] is None


def test_no_credential_no_heartbeat(lab, endpoint):
    tokens = enrolled(lab, endpoint)
    assert post(endpoint, "/heartbeat", payload(tokens))[0] == 401

def test_real_pinned_heartbeat(lab, endpoint, tmp_path):
    from agent.sync.heartbeat import Heartbeat
    from shared.pinned_https import PinnedHTTPS
    from tools.lab_tls import certificate_pin

    tokens = enrolled(lab, endpoint)
    root = tmp_path / "certs"
    transport = PinnedHTTPS(f"https://localhost:{endpoint[0]}", root / "ca.pem",
                            certificate_pin(root).hex())
    client = Heartbeat(transport)
    value = client.tick(tokens["access_token"], payload(tokens))
    assert value and client.state == "online"
    assert client.estimated_server_time() >= value["server_time_utc"]
    assert client.tick(tokens["access_token"], payload(tokens)) is None


def test_wrong_pin_never_updates_presence(lab, endpoint, tmp_path):
    from agent.sync.heartbeat import Heartbeat
    from shared.pinned_https import PinnedHTTPS

    tokens = enrolled(lab, endpoint)
    transport = PinnedHTTPS(f"https://localhost:{endpoint[0]}",
                            tmp_path / "certs" / "ca.pem", "0"*64)
    client = Heartbeat(transport)
    assert client.tick(tokens["access_token"], payload(tokens)) is None
    assert client.state == "untrusted"
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT last_seen FROM device").fetchone()[0] is None

