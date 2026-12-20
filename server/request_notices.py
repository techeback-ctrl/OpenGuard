"""Parent-scoped request summaries and transient read state for the dashboard."""
import sqlite3
from contextlib import closing
from threading import Lock

from server.commands import parent_identity
from shared.commands import valid_command_id
from shared.events import RETENTION_US

NOTICE_LIMIT = 12
SCOPE = """FROM child_request r JOIN child c ON c.id = r.child_id
    WHERE c.parent_id = ? AND r.requested_at > ? AND r.requested_at <= ?"""


def valid_seen(value):
    return (isinstance(value, dict) and set(value) == {"request_ids"}
            and isinstance(value["request_ids"], list) and 0 < len(value["request_ids"]) <= NOTICE_LIMIT
            and all(valid_command_id(ident) for ident in value["request_ids"]))


class RequestNotices:
    def __init__(self, requests):
        self.requests = requests
        self._seen = {}
        self._lock = Lock()

    def snapshot(self, session, ids=()):
        try:
            with closing(self.requests.events._connect()) as db:
                db.execute("BEGIN")
                now = self.requests.clock()
                parent = parent_identity(db, session, now)
                if parent is None:
                    return 403, None
                return 200, self._view(db, parent, now, tuple(dict.fromkeys(ids)))
        except sqlite3.Error:
            return 503, None

    def _view(self, db, parent, now, ids):
        scope = (parent, now - RETENTION_US, now)
        unread_items, read_items, unread = [], [], 0
        with self._lock:
            self._seen = {key: expiry for key, expiry in self._seen.items() if expiry > now}
            if ids:
                self._mark(db, parent, scope, ids)
            rows = db.execute("SELECT r.id, r.child_id, r.kind, r.status, r.requested_at " + SCOPE
                              + " ORDER BY r.requested_at DESC, r.id", scope)
            for ident, child, kind, status, requested_at in rows:
                is_unread = (parent, ident, requested_at) not in self._seen
                unread += is_unread
                items = unread_items if is_unread else read_items
                if len(items) < NOTICE_LIMIT:
                    items.append(dict(request_id=ident, child_id=child, kind=kind, status=status,
                                      requested_at=requested_at, unread=is_unread))
        return {"items": (unread_items + read_items)[:NOTICE_LIMIT], "unread_count": unread}

    def _mark(self, db, parent, scope, ids):
        placeholders = ", ".join("?" for _ in ids)
        rows = db.execute("SELECT r.id, r.requested_at " + SCOPE
                          + f" AND r.id IN ({placeholders})", (*scope, *ids))
        for ident, requested_at in rows:
            self._seen[(parent, ident, requested_at)] = requested_at + RETENTION_US
