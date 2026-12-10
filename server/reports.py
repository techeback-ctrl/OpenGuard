"""Fresh scoped aggregate views; never cache activity-derived reports."""
from contextlib import closing

from server.commands import parent_identity
from server.deletion import owns_child
from server.device_auth import lookup_device
from server.events import deletion_state
from shared.events import RETENTION_US
from shared.policy import valid_id


def summary(db, child, now, device=None):
    generation, cutoff = deletion_state(db, child)
    if cutoff is not None and cutoff > now:
        return 503, None
    lower = max(now-RETENTION_US, cutoff if cutoff is not None else -1)
    count, duration, dns, earliest = db.execute("""SELECT count(*),
        coalesce(sum(CASE WHEN type='app_stop' THEN duration_sec ELSE 0 END),0),
        coalesce(sum(CASE WHEN type='domain_query' THEN 1 ELSE 0 END),0), min(ts)
        FROM activity_event WHERE child_id=? AND ts>? AND ts<=?
        AND (? IS NULL OR device_id=?)""", (child, lower, now, device, device)).fetchone()
    expires = None if earliest is None else earliest+RETENTION_US
    return 200, {"child_id": child, "generation": generation, "deleted_through": cutoff,
                 "event_count": count, "app_duration_sec": duration, "domain_query_count": dns,
                 "next_expiry_utc": expires,
                 "remaining_seconds": None if expires is None else (expires-now+999999)//1000000}


class Reports:
    def __init__(self, events):
        self.events = events

    def parent(self, session, child):
        if not valid_id(child):
            return 400, None
        with closing(self.events._connect()) as db:
            db.execute("BEGIN")
            now = self.events.clock()
            if not owns_child(db, parent_identity(db, session, now), child):
                return 403, None
            return summary(db, child, now)

    def device(self, token):
        with closing(self.events._connect()) as db:
            db.execute("BEGIN")
            now = self.events.clock()
            identity = lookup_device(db, token, now)
            if identity is None:
                return 401, None
            return summary(db, identity[1], now, identity[0])
