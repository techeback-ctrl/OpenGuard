"""Opaque 12-hour parent sessions and same-owner revocation."""
import secrets
from contextlib import closing

from server.commands import parent_identity
from server.db import connect
from server.device_auth import digest,now_us

SESSION_SECONDS = 12*3600
SESSION_US = SESSION_SECONDS*1_000_000


def new_parent_session(db,parent,now,previous=None):
    if isinstance(previous,str) and 0<len(previous)<=256 and previous.isascii():
        db.execute("""UPDATE session SET revoked_at=? WHERE session_id_digest=?
                    AND parent_id=? AND revoked_at IS NULL""",(now,digest(previous),parent))
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
               (digest(token),parent,now+SESSION_US))
    return token


def revoke_parent_session(path,token,*,all_sessions=False,clock=now_us):
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        now = clock()
        parent = parent_identity(db,token,now)
        if parent is None:
            return False
        if all_sessions:
            db.execute("UPDATE session SET revoked_at=? WHERE parent_id=? AND revoked_at IS NULL",
                       (now,parent))
        else:
            db.execute("UPDATE session SET revoked_at=? WHERE session_id_digest=? AND parent_id=?",
                       (now,digest(token),parent))
        db.commit()
        return True
