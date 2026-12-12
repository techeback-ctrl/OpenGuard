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
