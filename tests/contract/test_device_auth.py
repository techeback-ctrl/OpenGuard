from contextlib import closing

from server.db import connect, migrate
from server.schema import MIGRATIONS
from server.auth_schema import ACCESS_MIGRATION
from server.device_auth import DeviceAuth, digest


def test_refresh_rotation_expiry_revocation(tmp_path):
    path = tmp_path / "auth.db"
    now = [1000000]
    with closing(connect(path)) as db:
        migrate(db, MIGRATIONS + (ACCESS_MIGRATION,))
        db.execute("INSERT INTO parent VALUES (?,?,?,?,?)",
                   ("p", bytes(32), "$argon2id$fixture", "parent", None))
        db.execute("INSERT INTO child VALUES (?,?,?,?,?)",
                   ("c", "p", bytes(29), "lab", "UTC"))
        db.execute("INSERT INTO device VALUES (?,?,?,?,?,?)",
                   ("d", "c", bytes(32), "active", None, 0))
        db.execute("INSERT INTO device_credential VALUES (?,?,?,?)",
                   ("d", digest("synthetic-refresh"), 9999999999, None))
        # Schema v3 has no enrollment binding. Model the approved fixture scope explicitly.
        def consent(connection, device, child, at):
            return connection.in_transaction and (device, child, at) == ("d", "c", now[0])

        auth = DeviceAuth(path, lambda: now[0], consent=consent)
        first = auth.refresh("synthetic-refresh")
        assert first["device_id"] == "d"
        assert auth.refresh("synthetic-refresh") is None
        assert auth.lookup(first["access_token"]) == ("d", 0)
        second = auth.refresh(first["refresh_token"])
        assert auth.lookup(first["access_token"]) is None
        assert auth.lookup(second["access_token"]) == ("d", 0)
        now[0] += 900000000
        assert auth.lookup(second["access_token"]) is None
        third = auth.refresh(second["refresh_token"])
        db.execute("UPDATE device SET status='revoked' WHERE device_id='d'")
        assert auth.lookup(third["access_token"]) is None
        assert auth.refresh(third["refresh_token"]) is None
