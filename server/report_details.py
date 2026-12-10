"""One transaction-scoped report engine for parent, child and paired device."""
from contextlib import closing
from zoneinfo import ZoneInfoNotFoundError

from server.commands import parent_identity
from server.deletion import owns_child, receipt_view
from server.device_auth import digest, lookup_device
from server.events import deletion_state, subject_aad
from shared.events import RETENTION_US, valid_subject
from shared.policy import valid_id
from shared.policy_crypto import open_json
from shared.reporting import PERIODS, aggregate, window

MAX_ROWS = 100000


def child_identity(db, session, now):
    if not isinstance(session, str) or not session or len(session)>256 or not session.isascii():
        return None
    row = db.execute("""SELECT child_id FROM session WHERE session_id_digest=? AND parent_id IS NULL
                       AND child_id IS NOT NULL AND expires_at>? AND revoked_at IS NULL""",
                     (digest(session), now)).fetchone()
    return None if row is None else row[0]


def records(db, service, child, device, lower, first, now):
    rows = db.execute("""SELECT ts,device_id,child_id,type,subject,duration_sec,policy_id
        FROM activity_event WHERE child_id=? AND (? IS NULL OR device_id=?)
        AND ts>? AND ts>=? AND ts<=? ORDER BY ts LIMIT ?""",
                      (child, device, device, lower, first, now, MAX_ROWS+1))
    for index, row in enumerate(rows):
        if index >= MAX_ROWS:
            raise ValueError("report capacity exceeded")
        event = dict(zip(("ts","device_id","child_id","type","subject","duration_sec","policy_id"),row))
        if event["subject"] is not None:
            event["subject"] = open_json(event["subject"], service.key, subject_aad(event))
        if not valid_subject(event["type"], event["subject"], service.domains):
            raise ValueError("invalid stored subject")
        yield event


def latest_deletion(db, child, generation):
    if not db.execute("SELECT 1 FROM deletion_receipt WHERE child_id=? AND generation=?",
                      (child,generation)).fetchone():
        return None
    view = receipt_view(db, None, child, generation)
    return {k:v for k,v in view.items() if k!="receipt_id"}


def detail(db, service, child, device, period, now, parent=False):
    gen, cutoff = deletion_state(db, child)
    if cutoff is not None and cutoff > now:
        return 503, None
    row = db.execute("SELECT timezone FROM child WHERE id=?", (child,)).fetchone()
    if row is None:
        return 403, None
    lower = max(now-RETENTION_US, cutoff if cutoff is not None else -1)
    try:
        first, days, zone = window(now, period, row[0])
        data = aggregate(records(db,service,child,device,lower,first,now), days, zone)
    except (ValueError, ZoneInfoNotFoundError, OverflowError, TypeError, KeyError):
        return 503, None
    earliest = db.execute("""SELECT min(ts) FROM activity_event WHERE child_id=?
         AND (? IS NULL OR device_id=?) AND ts>? AND ts<=?""",
                          (child,device,device,lower,now)).fetchone()[0]
    expires = None if earliest is None else earliest+RETENTION_US
    data.update(child_id=child, device_id=device, period=period, timezone=row[0], generation=gen,
                deleted_through=cutoff, server_time_utc=now, next_expiry_utc=expires,
                remaining_seconds=None if expires is None else (expires-now+999999)//1000000)
    if parent:
        data["deletion"] = latest_deletion(db,child,gen)
    return 200,data


class ReportDetails:
    def __init__(self, events):
        self.events = events

    def children(self, session):
        with closing(self.events._connect()) as db:
            db.execute("BEGIN")
            parent = parent_identity(db,session,self.events.clock())
            if parent is None:
                return 403,None
            rows = db.execute("SELECT id FROM child WHERE parent_id=? ORDER BY id",(parent,)).fetchall()
            return 200,[row[0] for row in rows]

    def parent(self, session, child, period, device=None):
        if period not in PERIODS or not valid_id(child) or (device is not None and not valid_id(device)):
            return 400,None
        with closing(self.events._connect()) as db:
            db.execute("BEGIN")
            now = self.events.clock()
            if not owns_child(db,parent_identity(db,session,now),child):
                return 403,None
            if device is not None and not db.execute("SELECT 1 FROM device WHERE device_id=? AND child_id=?",
                                                     (device,child)).fetchone():
                return 403,None
            return detail(db,self.events,child,device,period,now,parent=True)

    def child(self, session, period):
        if period not in PERIODS:
            return 400,None
        with closing(self.events._connect()) as db:
            db.execute("BEGIN")
            now = self.events.clock()
            child = child_identity(db,session,now)
            return (403,None) if child is None else detail(db,self.events,child,None,period,now)

    def device(self, token, period):
        if period not in PERIODS:
            return 400,None
        with closing(self.events._connect()) as db:
            db.execute("BEGIN")
            now = self.events.clock()
            identity = lookup_device(db,token,now)
            return (401,None) if identity is None else detail(db,self.events,identity[1],identity[0],period,now)
