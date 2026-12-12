"""Independent pending and completion-based receipt TTL; stale retries never delete new data."""
import uuid
from contextlib import closing

from server.db import connect
from shared.events import RETENTION_US,DAY_US
from shared.deletion import deletion_ack
from test_enrollment import lab as base_lab,endpoint,SESSION
from test_offline_sync import lab,device,event,batch
from test_deletion import service


def test_pending_after_audit_expiry_and_completed_ttl(lab,device):
    now=[lab[1].clock()]
    svc=service(lab,lambda:now[0])
    child=device["child_id"]
    rid=str(uuid.uuid4())
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET expires_at=?",(now[0]+400*DAY_US,))
        db.execute("UPDATE device_credential SET expiry=?",(now[0]+400*DAY_US,))
        db.execute("UPDATE device_access SET expiry=?",(now[0]+400*DAY_US,))
    data={"confirmation":True,"idempotency_key":rid,"expected_generation":0}
    args=(SESSION,lab[1].csrf(SESSION),child,data,"127.0.0.1")
    code,first=svc.issue(*args)
    assert code==200 and first["server_status"]=="agent_pending"
    now[0]+=RETENTION_US
    svc.events.cleanup()
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone()==(0,)
    assert svc.status(SESSION,rid)==(200,first)
    assert svc.issue(*args)==(200,first)
    assert svc.acknowledge(device["access_token"],deletion_ack(svc.events.state(device["access_token"])[1]))[0]==200
    final=svc.status(SESSION,rid)[1]
    assert final["server_status"]=="confirmed"
    now[0]+=RETENTION_US-1
    svc.events.cleanup()
    assert svc.status(SESSION,rid)==(200,final)
    now[0]+=1
    assert svc.status(SESSION,rid)[0]==403 # no reliance on scheduler
    svc.events.cleanup()
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM deletion_receipt").fetchone()==(0,)
        assert db.execute("SELECT count(*) FROM deletion_ack").fetchone()==(0,)
        assert db.execute("SELECT current_generation,deleted_through FROM deletion_state").fetchone()==(1,first["deleted_through"])
    assert svc.events.ingest(device["access_token"],batch([event(device,now[0])],generation=1))[0]==200
    assert svc.issue(*args)[0]==409
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM activity_event").fetchone()==(1,)


def test_legacy_reference_migration_and_restart(lab,device):
    from server.app import create_app
    from server.device_auth import digest
    from test_offline_sync import DOMAINS,SERVER_KEY

    svc=service(lab)
    child=device["child_id"]
    rid=str(uuid.uuid4())
    args=(SESSION,lab[1].csrf(SESSION),child,
          {"confirmation":True,"idempotency_key":rid,"expected_generation":0},"127.0.0.1")
    code,receipt=svc.issue(*args)
    assert code==200
    with closing(connect(lab[0])) as db:
        # Protected auth-only v10 snapshot, with audit-backed lookup and no ref table.
        db.execute("DROP TABLE child_web_binding")
        db.execute("DROP TABLE child_web_ticket")
        db.execute("DROP TABLE deletion_receipt_ref")
        db.execute("PRAGMA user_version=10")
        db.execute("INSERT INTO session VALUES (?,NULL,?,?,NULL)",(digest("legacy-child"),child,svc.clock()+10**9))
    create_app(db_path=lab[0],enrollment_key=lab[1].key,consent_cipher=lab[1].cipher,
               event_storage_key=SERVER_KEY,event_domains=DOMAINS)
    with closing(connect(lab[0])) as db:
        assert db.execute("PRAGMA user_version").fetchone()==(11,)
        assert db.execute("SELECT count(*) FROM deletion_receipt_ref").fetchone()==(1,)
        assert db.execute("SELECT 1 FROM session WHERE session_id_digest=?",(digest("legacy-child"),)).fetchone() is None
        assert db.execute("PRAGMA foreign_key_check").fetchall()==[]
        db.execute("DELETE FROM audit_entry") # retention removes F4 independently
    reopened=service(lab)
    assert reopened.status(SESSION,rid)==(200,receipt)
    assert reopened.issue(*args)==(200,receipt)


def test_stale_confirmation_cannot_delete_new_generation(lab,device):
    svc=service(lab)
    child=device["child_id"]
    rid=str(uuid.uuid4())
    def issue(ident,generation):
        return svc.issue(SESSION,lab[1].csrf(SESSION),child,
            {"confirmation":True,"idempotency_key":ident,"expected_generation":generation},"127.0.0.1")
    assert issue(rid,0)[0]==200
    assert issue(rid,1)[0]==409
    assert issue(str(uuid.uuid4()),0)[0]==409
    assert issue(str(uuid.uuid4()),1)[0]==200
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT current_generation FROM deletion_state").fetchone()==(2,)
        assert db.execute("SELECT count(*) FROM deletion_receipt_ref").fetchone()==(2,)
