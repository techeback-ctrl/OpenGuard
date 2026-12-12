"""Business events are server-authoritative, atomic and never replayed from history."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

from server.db import connect
from server.events import Events
from shared.policy_crypto import open_json
from server.events import subject_aad
from test_enrollment import lab as base_lab,endpoint,post,SESSION
from test_requests import lab,device,payload,create,decide,DOMAINS
from test_dashboard_policy import view
from test_offline_sync import batch,event,wire


def events(lab):
    service=Events(lab[0],b"v"*32,DOMAINS)
    fields=("ts","device_id","child_id","type","subject","duration_sec","policy_id")
    with closing(connect(lab[0])) as db:
        rows=[dict(zip(fields,r)) for r in db.execute("SELECT * FROM activity_event ORDER BY ts,type")]
    for row in rows:
        if row["subject"] is not None:
            row["subject"]=open_json(row["subject"],service.key,subject_aad(row))
    return rows


def test_request_grant_and_retry_exactly_once(lab,endpoint,device,tmp_path):
    data=payload(device)
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert all(x[0]==200 for x in pool.map(lambda _:create(lab,endpoint,data),range(2)))
        assert all(x[0]==200 for x in pool.map(lambda _:decide(lab,endpoint,data["request_id"]),range(2)))
    rows=events(lab)
    assert [row["type"] for row in rows]==["unlock_request","override_granted"]
    assert all(row["subject"] is None and row["duration_sec"] is None and len(row)==7 for row in rows)
    assert all(row["policy_id"]==view(endpoint,device)[1]["policy"]["policy_id"] for row in rows)
    denied=payload(device)
    assert create(lab,endpoint,denied)[0]==200
    assert decide(lab,endpoint,denied["request_id"],"deny")[0]==200
    assert [row["type"] for row in events(lab)]==["unlock_request","override_granted","unlock_request"]
    # A device may report observations but cannot assert a parent decision.
    forged=event({**device,"policy_id":rows[0]["policy_id"]},lab[1].clock(),"override_granted",None)
    service = Events(lab[0], b"v"*32, DOMAINS, consent=lab[1].has_consent)
    assert service.ingest(device["access_token"],batch([forged]))[0]==403


def test_mistaken_block_grant_binds_new_policy_and_no_resurrection(lab,endpoint,device):
    data=payload(device,"mistaken_block","domain","game.test")
    assert create(lab,endpoint,data)[0]==200
    before=events(lab)[0]
    assert before["type"]=="unlock_request" and before["subject"] is None
    with closing(connect(lab[0])) as db:
        db.execute("CREATE TRIGGER fail_grant_event BEFORE INSERT ON activity_event WHEN NEW.type='override_granted' BEGIN SELECT RAISE(ABORT,'fixture'); END")
    assert decide(lab,endpoint,data["request_id"],version=1)[0]==503
    assert view(endpoint,device)[1]["version"]==1
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT status FROM child_request").fetchone()==("pending",)
        db.execute("DROP TRIGGER fail_grant_event")
    assert decide(lab,endpoint,data["request_id"],version=1)[0]==200
    granted=events(lab)[1]
    assert granted["type"]=="override_granted" and granted["subject"]=="game.test"
    assert granted["policy_id"]!=before["policy_id"]
    Events(lab[0],b"v"*32,DOMAINS).advance_deletion(device["child_id"])
    assert create(lab,endpoint,data)[0]==200
    assert decide(lab,endpoint,data["request_id"],version=1)[0]==200
    assert events(lab)==[]


def test_request_uploads_require_current_consent(lab, endpoint, device, tmp_path):
    import pytest
    from shared.pinned_https import RemoteRejected

    data = payload(device)
    transport = wire(endpoint, tmp_path)
    with closing(connect(lab[0])) as db:
        db.execute("DELETE FROM enrollment_binding")
    with pytest.raises(RemoteRejected) as error:
        transport.request("/device/requests", device["access_token"], data)
    assert error.value.status == 401
    assert create(lab, endpoint, data)[0] == 403
    assert events(lab) == []
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_request").fetchone() == (0,)


def test_pending_grant_rechecks_consent_before_new_activity(lab, endpoint, device):
    data = payload(device)
    assert create(lab, endpoint, data)[0] == 200
    with closing(connect(lab[0])) as db:
        db.execute("DELETE FROM enrollment_binding")
    status, _ = decide(lab, endpoint, data["request_id"])
    assert status == 409
    assert [item["type"] for item in events(lab)] == ["unlock_request"]
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT status FROM child_request").fetchone() == ("pending",)
        assert db.execute("SELECT count(*) FROM remote_command").fetchone() == (0,)
