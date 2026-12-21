"""Real SQLite enrollment and HTTPS/WSS integration, synthetic lab only."""
import http.client
import json
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from websockets.exceptions import ConnectionClosedOK, InvalidStatus
from websockets.sync.client import connect as websocket_connect

from server.app import create_app
from server.consent_crypto import ConsentCipher
from server.db import connect
from server.device_auth import DeviceAuth, digest
from server.auth_schema import ACCESS_MIGRATION
from server.command_schema import COMMAND_MIGRATION
from server.db import migrate
from server.enrollment import BINDING_MIGRATION
from server.event_schema import EVENT_MIGRATION
from server.schema import MIGRATIONS
from server.enrollment import Enrollment, CODE_US, REFRESH_US, ACCESS_US
from tools.lab_tls import generate
from tls_fixture import tls_endpoint

SESSION = "synthetic-parent-session"
FINGERPRINT = "a" * 64


@pytest.fixture
def lab(tmp_path):
    path = tmp_path / "enrollment.db"
    key = b"k" * 32
    cipher = ConsentCipher(b"c" * 32)
    with closing(connect(path)) as db:
        chain = MIGRATIONS + (ACCESS_MIGRATION,BINDING_MIGRATION,COMMAND_MIGRATION,EVENT_MIGRATION)
        migrate(db,chain)
        # Historical account/session fixture: never provisioned by the current app.
        db.execute("INSERT INTO parent VALUES (?,?,?,?,NULL)",
                   ("admin",digest("admin"),"$argon2id$fixture","admin"))
    app = create_app(db_path=path, enrollment_key=key, consent_cipher=cipher)
    service = Enrollment(path, key, cipher)
    with closing(connect(path)) as db:
        for parent in ("p1","p2","admin"):
            if parent != "admin":
                db.execute("INSERT INTO parent VALUES (?,?,?,?,NULL)",
                           (parent, digest(parent), "$argon2id$fixture", "parent"))
            db.execute("INSERT INTO child VALUES (?,?,?,?,?)",
                       (parent + "-child", parent, bytes(29),
                        service.fields.seal_band(parent + "-child", "lab"), "UTC"))
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest(SESSION), "p1", service.clock() + REFRESH_US))
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("admin-session"), "admin", service.clock() + REFRESH_US))
    return path, service, app


@pytest.fixture
def endpoint(lab, tmp_path):
    root = generate(tmp_path / "certs")
    with tls_endpoint(lab[2],root) as endpoint_value:
        yield endpoint_value


@pytest.fixture
def guarded_endpoint(lab, tmp_path):
    root = generate(tmp_path / "certs")
    with tls_endpoint(lab[2], root, check_origin=True) as value:
        yield value


def post(endpoint, route, payload, headers=None):
    port, ctx = endpoint
    conn = http.client.HTTPSConnection("localhost", port, context=ctx, timeout=5)
    try:
        conn.request("POST", route, json.dumps(payload),
                     {"Content-Type": "application/json", **(headers or {})})
        response = conn.getresponse()
        assert response.getheader("Cache-Control") == "no-store"
        return response.status, json.loads(response.read())
    finally:
        conn.close()


def issue(lab, endpoint, child="p1-child", consent=True, session=SESSION, csrf=None):
    headers = {"Cookie": "session=" + session,
               "X-CSRF-Token": lab[1].csrf(session) if csrf is None else csrf}
    return issue_named(endpoint, child, headers, consent)


def issue_named(endpoint, child, headers, consent=True):
    from uuid import uuid4
    data = {"child_id": child, "name": "Máy " + uuid4().hex[:10]}
    status, pending = post(endpoint, "/parent/devices", data, headers)
    if status != 201:
        assert status == 403
    return post(endpoint, "/enroll/code", {"child_id": child, "consent_confirmation": consent,
                 "registration_id": pending.get("registration_id", "unowned")}, headers)


def enroll(endpoint, code):
    return post(endpoint, "/enroll",
                {"pairing_code": code, "device_fingerprint": FINGERPRINT})


def enrolled(lab, endpoint):
    status, code = issue(lab, endpoint)
    assert status == 200
    status, tokens = enroll(endpoint, code["pairing_code"])
    assert status == 200
    return tokens


def wss(endpoint, token, accepted):
    port, ctx = endpoint
    options = {"ssl": ctx, "additional_headers": {"Authorization": "Bearer " + token},
               "proxy": None, "open_timeout": 5}
    if accepted:
        with websocket_connect(f"wss://localhost:{port}/commands", **options) as ws:
            assert json.loads(ws.recv(timeout=5)) == {"type": "policy_version", "version": 0}
            with pytest.raises(ConnectionClosedOK):
                ws.recv(timeout=5)
            assert ws.close_code == 1000
    else:
        with pytest.raises(InvalidStatus) as error:
            with websocket_connect(f"wss://localhost:{port}/commands", **options):
                pytest.fail("unauthorized WSS")
        assert error.value.response.status_code == 403


def test_enrollment_wire_and_encrypted_receipt(lab, endpoint):
    status, issued = issue(lab, endpoint)
    assert status == 200 and len(issued["pairing_code"]) == 8
    assert 0 < issued["expires_at"] - lab[1].clock() <= CODE_US
    status, tokens = enroll(endpoint, issued["pairing_code"])
    assert status == 200 and tokens["child_id"] == "p1-child"
    assert tokens["expires_in"] == 900
    assert enroll(endpoint, issued["pairing_code"])[0] == 403
    with closing(connect(lab[0])) as db:
        hashed, receipt, consumed = db.execute(
            "SELECT code_digest,consent_receipt,consumed_at FROM enrollment").fetchone()
        context = lab[1].cipher.open(receipt, hashed)
        assert context["actor"] == "p1" and context["target"] == "p1-child"
        assert context["scope"] == "device_enrollment" and context["timestamp"] <= consumed
        assert db.execute("SELECT digest FROM device_access").fetchone()[0] == digest(tokens["access_token"])
        assert db.execute("SELECT refresh_digest FROM device_credential").fetchone()[0] == digest(tokens["refresh_token"])
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    raw = lab[0].read_bytes()
    for secret in [issued["pairing_code"], tokens["access_token"], tokens["refresh_token"], FINGERPRINT]:
        assert secret.encode() not in raw
    wss(endpoint, tokens["access_token"], True)


@pytest.mark.parametrize("child,consent,session,csrf", [
    ("p2-child", True, SESSION, None),
    ("p1-child", False, SESSION, None),
    ("p1-child", True, "unknown", None),
    ("p1-child", True, SESSION, "wrong"),
    ("admin-child", True, "admin-session", None),
])
def test_issue_denied(lab, endpoint, child, consent, session, csrf):
    assert issue(lab, endpoint, child, consent, session, csrf)[0] == 403


def test_wrong_expired_and_scope_input(lab, endpoint):
    assert enroll(endpoint, "!!!!!!!!")[0] == 403
    _, issued = issue(lab, endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE enrollment SET expires_at=0")
    assert enroll(endpoint, issued["pairing_code"])[0] == 403
    assert post(endpoint, "/enroll", {"pairing_code": "ABCDEFGH",
                "device_fingerprint": FINGERPRINT, "child_id": "p2-child"})[0] == 400


def test_revoked_and_expired_parent_session(lab, endpoint):
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET revoked_at=0 WHERE session_id_digest=?", (digest(SESSION),))
    assert issue(lab, endpoint)[0] == 403
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET revoked_at=NULL, expires_at=0 WHERE session_id_digest=?", (digest(SESSION),))
    assert issue(lab, endpoint)[0] == 403


def test_single_consumer_concurrent(lab):
    _, svc, _ = lab
    code = svc.issue(SESSION, svc.csrf(SESSION), "p1-child", True)["pairing_code"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: svc.enroll(code, FINGERPRINT), range(4)))
    assert sum(value is not None for value in results) == 1
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM device").fetchone()[0] == 1


def test_transaction_rolls_back_on_insert_failure(lab):
    path, svc, _ = lab
    code = svc.issue(SESSION, svc.csrf(SESSION), "p1-child", True)["pairing_code"]
    with closing(connect(path)) as db:
        db.execute("""CREATE TRIGGER test_abort BEFORE INSERT ON device_access
                       BEGIN SELECT RAISE(ABORT,'synthetic fault'); END""")
    import sqlite3
    with pytest.raises(sqlite3.IntegrityError):
        svc.enroll(code, FINGERPRINT)
    with closing(connect(path)) as db:
        assert db.execute("SELECT count(*) FROM device").fetchone()[0] == 0
        assert db.execute("SELECT consumed_at FROM enrollment").fetchone()[0] is None
        db.execute("DROP TRIGGER test_abort")
    assert svc.enroll(code, FINGERPRINT) is not None


def test_refresh_rotation_and_wss_revocation(lab, endpoint):
    tokens = enrolled(lab, endpoint)
    route = "/auth/device/refresh"
    payload = {"refresh_token": tokens["refresh_token"], "device_id": "wrong"}
    assert post(endpoint, route, payload)[0] == 401
    payload["device_id"] = tokens["device_id"]
    status, second = post(endpoint, route, payload)
    assert status == 200 and second["expires_in"] == 900
    assert post(endpoint, route, payload)[0] == 401
    wss(endpoint, tokens["access_token"], False)
    wss(endpoint, second["access_token"], True)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_credential SET revoked_at=0")
    wss(endpoint, second["access_token"], False)
    assert post(endpoint, route, {"refresh_token": second["refresh_token"]})[0] == 401


def test_access_and_refresh_exact_expiry(lab):
    path, svc, _ = lab
    now = [svc.clock()]
    svc.clock = lambda: now[0]
    auth = DeviceAuth(path, lambda: now[0], consent=svc.has_consent)
    issued = svc.issue(SESSION, svc.csrf(SESSION), "p1-child", True)
    tokens = svc.enroll(issued["pairing_code"], FINGERPRINT)
    now[0] += ACCESS_US - 1
    assert auth.lookup(tokens["access_token"]) is not None
    now[0] += 1
    assert auth.lookup(tokens["access_token"]) is None
    now[0] += REFRESH_US - ACCESS_US
    assert auth.refresh(tokens["refresh_token"]) is None


def test_pairing_exact_expiry(lab):
    _, svc, _ = lab
    now = [svc.clock()]
    svc.clock = lambda: now[0]
    issued = svc.issue(SESSION, svc.csrf(SESSION), "p1-child", True)
    now[0] += CODE_US
    assert svc.enroll(issued["pairing_code"], FINGERPRINT) is None


def test_cipher_wrong_binding_and_tamper(lab):
    cipher = lab[1].cipher
    sealed = cipher.seal({"scope": "synthetic"}, b"binding")
    from cryptography.exceptions import InvalidTag
    with pytest.raises((InvalidTag, ValueError)):
        cipher.open(sealed, b"wrong")
    with pytest.raises((InvalidTag, ValueError)):
        cipher.open(sealed[:-1] + bytes([sealed[-1] ^ 1]), b"binding")

def test_non_ascii_csrf_fails_closed(lab):
    _, svc, _ = lab
    assert svc.issue(SESSION, "\u2603", "p1-child", True) is None


def test_corrupt_pending_consent_fails_closed(lab, endpoint):
    status, issued = issue(lab, endpoint)
    assert status == 200
    with closing(connect(lab[0])) as db:
        receipt = db.execute("SELECT pending_consent FROM enrollment_binding").fetchone()[0]
        db.execute("UPDATE enrollment_binding SET pending_consent=?",
                   (receipt[:-1] + bytes([receipt[-1] ^ 1]),))
    assert enroll(endpoint, issued["pairing_code"])[0] == 403
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM device").fetchone()[0] == 0
        assert db.execute("SELECT consumed_at FROM enrollment").fetchone()[0] is None


def test_consent_actor_cannot_change(lab):
    path, svc, _ = lab
    issued = svc.issue(SESSION, svc.csrf(SESSION), "p1-child", True)
    with closing(connect(path)) as db:
        db.execute("UPDATE child SET parent_id='p2' WHERE id='p1-child'")
        db.execute("UPDATE enrollment SET parent_id='p2'")
    if svc.enroll(issued["pairing_code"], FINGERPRINT) is not None:
        pytest.fail("consent actor mismatch issued credentials", pytrace=False)

@pytest.fixture
def observed_upgrade(lab):
    """Record only presence of an auth header, never its value."""
    calls = []

    class Observe:
        def __init__(self, app):
            self.app = app

        async def __call__(self, scope, receive, send):
            if scope["type"] == "websocket":
                calls.append(any(k == b"authorization" for k, _ in scope["headers"]))
            await self.app(scope, receive, send)

    lab[2].add_middleware(Observe)
    return calls


def test_enrolled_device_pinned_wss(lab, endpoint, tmp_path):
    from shared.pinned_wss import open_pinned_wss
    from tools.lab_tls import certificate_pin

    tokens = enrolled(lab, endpoint)
    root = tmp_path / "certs"
    uri = f"wss://localhost:{endpoint[0]}/commands"
    with open_pinned_wss(uri, root / "ca.pem", certificate_pin(root).hex(),
                         tokens["access_token"]) as ws:
        assert json.loads(ws.recv(timeout=5)) == {"type": "policy_version", "version": 0}


@pytest.mark.parametrize("failure", ["pin", "ca", "hostname"])
def test_pinned_wss_no_upgrade_before_peer_verification(observed_upgrade, lab, endpoint,
                                                        tmp_path, monkeypatch, failure):
    from shared.pinned_wss import open_pinned_wss
    from tools.lab_tls import certificate_pin

    tokens = enrolled(lab, endpoint)
    root = tmp_path / "certs"
    pin, ca, host = certificate_pin(root).hex(), root / "ca.pem", "localhost"
    if failure == "pin":
        pin = "0" * 64
    elif failure == "ca":
        ca = generate(tmp_path / "untrusted") / "ca.pem"
    else:
        original = socket.getaddrinfo
        host = "mismatch.invalid"

        def resolve(name, *args, **kwargs):
            return original("127.0.0.1" if name == host else name, *args, **kwargs)

        monkeypatch.setattr(socket, "getaddrinfo", resolve)
    with pytest.raises(ssl.SSLCertVerificationError):
        with open_pinned_wss(f"wss://{host}:{endpoint[0]}/commands", ca, pin,
                             tokens["access_token"]):
            pytest.fail("unverified peer accepted", pytrace=False)
    assert observed_upgrade == []


def test_pinned_wss_valid_peer_rejects_invalid_credential(observed_upgrade, endpoint, tmp_path):
    from shared.pinned_wss import open_pinned_wss
    from tools.lab_tls import certificate_pin

    root = tmp_path / "certs"
    with pytest.raises(InvalidStatus) as error:
        with open_pinned_wss(f"wss://localhost:{endpoint[0]}/commands",
                             root / "ca.pem", certificate_pin(root).hex(), "wrong-token"):
            pytest.fail("unauthorized upgrade", pytrace=False)
    assert error.value.response.status_code == 403
    assert observed_upgrade == [True]


@pytest.mark.parametrize("uri", ["ws://localhost/commands", "wss://localhost/other",
                                 "wss://user@localhost/commands", "wss://localhost/commands?q=x"])
def test_pinned_wss_rejects_unapproved_endpoint(uri):
    from shared.pinned_wss import open_pinned_wss

    with pytest.raises(ValueError):
        open_pinned_wss(uri, "unused.pem", "0" * 64, "synthetic-token")

