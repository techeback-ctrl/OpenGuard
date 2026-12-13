"""Authoritative F3 events for committed request/grant transitions, not Agent guesses."""
from server.retention import deletion_state
from shared.events import event_eligible,validate_event

TYPES=("unlock_request","override_granted")


def record_transition(events,db,request_id,child,device,kind,now,subject=None):
    if not db.in_transaction or kind not in TYPES:
        raise ValueError("transactional request event required")
    # Use the actual current scoped revision. A request before first policy
    # remains valid business data; do not invent a revision or backfill later.
    policy=db.execute("""SELECT p.policy_id FROM policy_version p JOIN device d
        ON d.device_id=p.device_id AND d.child_id=p.child_id AND d.policy_version=p.version
        WHERE p.device_id=? AND p.child_id=?""",(device,child)).fetchone()
    if policy is None:
        return False
    _,cutoff=deletion_state(db,child)
    if cutoff is not None and cutoff>now:
        raise ValueError("deletion clock regressed")
    value={"ts":now,"device_id":device,"child_id":child,"type":kind,
           "subject":subject,"duration_sec":None,"policy_id":policy[0]}
    value=validate_event(value,now,events.domains,device,child)
    if not event_eligible(value,now,now,cutoff):
        return False
    if not events.can_write_activity(db, device, child, now, cutoff):
        raise ValueError("activity storage unavailable")
    # Separate internal namespace cannot collide with UUIDv4 batch event keys.
    result=events._insert_event(db,"request:"+request_id+":"+kind,now,value)
    if result!=200:
        raise ValueError("request event conflict")
    return True
