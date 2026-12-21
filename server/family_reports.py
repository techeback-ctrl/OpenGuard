"""Read-only parent trends. Rank once over authorized events, before applying the top-ten limit."""
from contextlib import closing
from zoneinfo import ZoneInfoNotFoundError

from server.commands import parent_identity
from server.dashboard import MAX_CHILDREN
from server.events import deletion_state
from server.report_details import records
from shared.events import RETENTION_US
from shared.policy import valid_id
from shared.reporting import PERIODS, aggregate, window


def eligible(db, events, children, device, first, now):
    for child, _ in children:
        _, cutoff = deletion_state(db, child)
        if cutoff is not None and cutoff > now:
            raise ValueError("inconsistent deletion cutoff")
        lower = max(now - RETENTION_US, cutoff if cutoff is not None else -1)
        yield from records(db, events, child, device, lower, first, now)


def trend_snapshot(db, events, children, device, period, now):
    if len(children) > MAX_CHILDREN:
        return 503, None
    zone_name = children[0][1] if children else "Asia/Ho_Chi_Minh"
    if any(zone != zone_name for _, zone in children):
        # Never combine differently defined calendar days in one chart.
        return 503, None
    try:
        first, days, zone = window(now, period, zone_name)
        rows = eligible(db, events, children, device, first, now)
        data = aggregate(rows, days, zone, include_usage=True)
    except (ValueError, ZoneInfoNotFoundError, OverflowError, TypeError, KeyError):
        return 503, None
    data.update(period=period, timezone=zone_name, server_time_utc=now)
    return 200, data


def parent_trends(events, session, period, child=None, device=None):
    if period not in PERIODS or any(v is not None and not valid_id(v) for v in (child, device)):
        return 400, None
    with closing(events._connect()) as db:
        db.execute("BEGIN")
        now = events.clock()
        parent = parent_identity(db, session, now)
        if parent is None:
            return 403, None
        children = db.execute("""SELECT id,timezone FROM child WHERE parent_id=?
            AND (? IS NULL OR id=?) ORDER BY id LIMIT ?""",
            (parent, child, child, MAX_CHILDREN + 1)).fetchall()
        if child is not None and not children:
            return 403, None
        if device is not None and not db.execute("SELECT 1 FROM device WHERE device_id=? AND child_id=?",
                                                  (device, child)).fetchone():
            return 403, None
        return trend_snapshot(db, events, children, device, period, now)
