"""One-time Agent-authorized handoff to a child-only browser session."""
import hmac
import secrets
import sqlite3
from contextlib import closing

from server.child_web_state import active_scope, child_identity, session_scope, valid_token
from server.commands import parent_identity
from server.device_auth import digest, now_us
from server.login_limits import LoginLimiter
from server.session import SESSION_US

from shared.child_web import TICKET_SECONDS,valid_ticket


class ChildWeb:
    def __init__(self,events,enrollment,clock=now_us):
        self.events,self.enrollment,self.clock=events,enrollment,clock
        self.key=hmac.digest(events.mac,b"OGK-CHILD-WEB-CHALLENGE-V1","sha256")
        self.limiter=LoginLimiter(self.key)

    def issue(self,token,data):
        if not isinstance(data,dict) or set(data)!={"consent"} or data["consent"] is not True:
            return 400,None
        try:
            with closing(self.events._connect()) as db:
                db.execute("BEGIN IMMEDIATE")
                now=self.clock()
                identity = self.events.device_identity(db, token, now)
                if identity is None:
                    return 401,None
                scope=active_scope(db,identity[0],now)
                if scope is None or scope[:2]!=identity[:2]:
                    return 403,None
                ticket=secrets.token_urlsafe(32)
                db.execute("DELETE FROM child_web_ticket WHERE device_id=? OR expires_at<=?",(scope[0],now))
                db.execute("INSERT INTO child_web_ticket VALUES (?,?,?,?,?)",
                           (digest(ticket),*scope,now+TICKET_SECONDS*1_000_000))
                db.commit()
                return 200,{"ticket":ticket,"expires_in":TICKET_SECONDS}
        except (sqlite3.Error,ValueError,TypeError):
            return 503,None

    def redeem(self,ticket,previous,source):
        if not self.limiter.allow(source):
            return 429,None
        if not valid_ticket(ticket):
            return 403,None
        try:
            with closing(self.events._connect()) as db:
                db.execute("BEGIN IMMEDIATE")
                now=self.clock()
                row=db.execute("""SELECT device_id,child_id,parent_id FROM child_web_ticket
                    WHERE ticket_digest=? AND expires_at>?""",(digest(ticket),now)).fetchone()
                if row is None or active_scope(db,row[0],now)!=row:
                    return 403,None
                if self.events.consent is None or not self.events.consent(db, row[0], row[1], now):
                    return 403, None
                if previous and existing_other_scope(db,previous,row[1],now):
                    return 409,None
                token=issue_session(db,row,previous,now)
                db.execute("DELETE FROM child_web_ticket WHERE ticket_digest=?",(digest(ticket),))
                db.commit()
                return 200,token
        except (sqlite3.Error,ValueError,TypeError):
            return 503,None

    def child(self,session):
        with closing(self.events._connect()) as db:
            db.execute("BEGIN")
            return child_identity(db, session, self.clock(), self.events.consent)

    def logout(self,session):
        with closing(self.events._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            now=self.clock()
            if session_scope(db, session, now) is None:
                return False
            db.execute("UPDATE session SET revoked_at=? WHERE session_id_digest=?",(now,digest(session)))
            db.commit()
            return True

    def owner(self,session,child,*,revoke=False):
        with closing(self.events._connect()) as db:
            db.execute("BEGIN IMMEDIATE" if revoke else "BEGIN")
            now=self.clock()
            parent=parent_identity(db,session,now)
            if parent is None or not db.execute("SELECT 1 FROM child WHERE id=? AND parent_id=?",(child,parent)).fetchone():
                return False
            if revoke:
                db.execute("UPDATE session SET revoked_at=? WHERE child_id=? AND revoked_at IS NULL",(now,child))
                db.execute("DELETE FROM child_web_ticket WHERE child_id=?",(child,))
                db.commit()
            return True


def existing_other_scope(db,previous,child,now):
    if not valid_token(previous):
        return False
    row=db.execute("""SELECT parent_id,child_id FROM session WHERE session_id_digest=?
        AND revoked_at IS NULL AND expires_at>?""",(digest(previous),now)).fetchone()
    return row is not None and row!=(None,child)


def issue_session(db,scope,previous,now):
    device,child,parent=scope
    db.execute("""UPDATE session SET revoked_at=? WHERE session_id_digest IN
        (SELECT session_digest FROM child_web_binding WHERE device_id=?)
        AND revoked_at IS NULL""",(now,device))
    if valid_token(previous):
        db.execute("""UPDATE session SET revoked_at=? WHERE session_id_digest=?
            AND child_id=? AND revoked_at IS NULL""",(now,digest(previous),child))
    token=secrets.token_urlsafe(32)
    hashed=digest(token)
    db.execute("INSERT INTO session VALUES (?,NULL,?,?,NULL)",(hashed,child,now+SESSION_US))
    db.execute("INSERT INTO child_web_binding VALUES (?,?,?,?)",(hashed,device,child,parent))
    return token
