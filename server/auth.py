"""Parent password verification with transactional lockout and session issuance."""
import secrets
import sqlite3
import uuid
from contextlib import closing
from threading import BoundedSemaphore

from server.db import connect
from server.device_auth import now_us
from server.login_limits import LoginLimiter
from server.passwords import hasher,identifier_digest,normalize_identifier,supported_hash,valid_password,verify_password
from server.session import new_parent_session

LOCK_US = 900_000_000
FAIL_LIMIT = 5


def provision_parent(path,key,identifier,password):
    """Local authorized operator only; no public registration or default password."""
    lookup = identifier_digest(key,identifier)
    if not valid_password(password,10):
        raise ValueError("password must contain 10 to 256 characters")
    hashed = hasher().hash(password)
    parent = str(uuid.uuid4())
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO parent VALUES (?,?,?,'parent',NULL)",(parent,lookup,hashed))
        db.commit()
    return parent


def lookup(db,identity):
    return db.execute("""SELECT id,password_hash,lock_until FROM parent
                       WHERE login_identifier=? AND role='parent'""",(identity,)).fetchone()


def locked(row,now):
    return row is not None and row[2] is not None and now<row[2]


def record_failure(db,parent,now):
    row = db.execute("SELECT failed_count FROM parent_login_state WHERE parent_id=?",(parent,)).fetchone()
    count = (row[0] if row else 0)+1
    if count>=FAIL_LIMIT:
        db.execute("UPDATE parent SET lock_until=? WHERE id=?",(now+LOCK_US,parent))
        db.execute("DELETE FROM parent_login_state WHERE parent_id=?",(parent,))
    else:
        db.execute("""INSERT INTO parent_login_state VALUES (?,?)
                    ON CONFLICT(parent_id) DO UPDATE SET failed_count=excluded.failed_count""",
                   (parent,count))


class ParentAuth:
    def __init__(self,path,key,clock=now_us):
        if not isinstance(key,bytes) or len(key)!=32:
            raise ValueError("explicit 32-byte parent authentication key required")
        self.path,self.key,self.clock = path,key,clock
        self.engine = hasher()
        self.dummy = self.engine.hash(secrets.token_urlsafe(32))
        self.limiter = LoginLimiter(key)
        self.workers = BoundedSemaphore(2)

    def authenticate(self,identifier,password,source,previous=None):
        if not self.limiter.allow(source):
            return 429,None
        if not valid_password(password):
            return 401,None
        if not self.workers.acquire(blocking=False):
            return 429,None
        try:
            return self._authenticate(identifier,password,previous)
        except (sqlite3.Error,ValueError,TypeError):
            return 503,None
        finally:
            self.workers.release()

    def _authenticate(self,identifier,password,previous):
        normalized = normalize_identifier(identifier)
        identity = identifier_digest(self.key,normalized) if normalized else None
        with closing(connect(self.path)) as db:
            row = lookup(db,identity) if identity else None
        candidate = row is not None and not locked(row,self.clock()) and supported_hash(row[1])
        verified = verify_password(self.engine,row[1] if candidate else self.dummy,password)
        if row is None:
            return 401,None
        return self._finish(identity,row,candidate and verified and valid_password(password,10),previous)

    def _finish(self,identity,original,verified,previous):
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            row = lookup(db,identity)
            if row is None or row[:2]!=original[:2] or locked(row,now):
                return 401,None
            parent = row[0]
            if row[2] is not None:
                db.execute("UPDATE parent SET lock_until=NULL WHERE id=?",(parent,))
                db.execute("DELETE FROM parent_login_state WHERE parent_id=?",(parent,))
            if not verified:
                record_failure(db,parent,now)
                db.commit()
                return 401,None
            db.execute("DELETE FROM parent_login_state WHERE parent_id=?",(parent,))
            token = new_parent_session(db,parent,now,previous)
            db.commit()
            return 200,token
