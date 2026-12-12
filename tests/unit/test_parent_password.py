"""Password requirements and actual Argon2id verification."""
from contextlib import closing

import pytest

from server.db import connect
from server.app import create_app
from server.consent_crypto import ConsentCipher


def test_password_hash_salt_and_no_plaintext(tmp_path):
    from server.auth import provision_parent,identifier_digest
    from argon2 import PasswordHasher

    db_path = tmp_path/"auth.db"
    key = b"h"*32
    create_app(db_path=db_path,enrollment_key=b"k"*32,consent_cipher=ConsentCipher(b"c"*32),
               parent_auth_key=key)
    with pytest.raises(ValueError):
        provision_parent(db_path,key,"short-user","short")
    password="fixture password 2026"
    first=provision_parent(db_path,key,"fixture-one",password)
    second=provision_parent(db_path,key,"fixture-two",password)
    with closing(connect(db_path)) as db:
        rows=db.execute("SELECT id,login_identifier,password_hash FROM parent ORDER BY id").fetchall()
        assert {r[0] for r in rows}=={first,second}
        assert {r[1] for r in rows}=={identifier_digest(key,"fixture-one"),identifier_digest(key,"fixture-two")}
        assert rows[0][2]!=rows[1][2]
        for _,_,hashed in rows:
            assert hashed.startswith("$argon2id$") and PasswordHasher().verify(hashed,password)
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    assert password.encode() not in db_path.read_bytes()
    assert b"fixture-one" not in db_path.read_bytes()


def test_ip_limiter_window_and_global_capacity():
    from server.login_limits import LoginLimiter
    now=[100.0]
    limiter=LoginLimiter(b"h"*32,lambda:now[0])
    for _ in range(20):
        assert limiter.allow("127.0.0.1")
    assert not limiter.allow("::ffff:127.0.0.1")
    for index in range(40):
        assert limiter.allow(f"192.0.2.{index+1}")
    assert not limiter.allow("192.0.2.100")
    now[0]+=59.999
    assert not limiter.allow("127.0.0.1")
    now[0]=160.0
    assert limiter.allow("127.0.0.1")
    assert len(limiter.counts)==1 and "127.0.0.1" not in limiter.counts


def test_auth_key_required_and_distinct(tmp_path):
    for key in (b"k"*32,b"short"):
        with pytest.raises(ValueError,match="authentication key"):
            create_app(db_path=tmp_path/"auth.db",enrollment_key=b"k"*32,
                       consent_cipher=ConsentCipher(b"c"*32),parent_auth_key=key)
    with pytest.raises(ValueError,match="authentication key"):
        create_app(parent_auth_key=b"h"*32)
