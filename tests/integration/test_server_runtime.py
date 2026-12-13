"""T014/T025, T060/T068: a separate Server process and two synthetic clients."""
import http.client
import json
import os
import secrets
import socket
import ssl
import subprocess
import sys
import time
from contextlib import contextmanager

import pytest

from agent.sync.credentials import Credentials
from server.app import create_app
from server.auth import provision_parent
from server.consent_crypto import ConsentCipher
from shared.policy import verify_policy
from test_agent_credentials import MemoryVault, wire
from test_commands import make_client
from test_dashboard_policy import draft, path
from test_enrollment import post
from test_ownership import inventory, submit
from test_offline_sync import event, batch
from test_parent_auth import LOGIN, PASSWORD, field, login, request
from test_requests import payload
from tools.lab_tls import generate

NAMES = ("ENROLLMENT", "CONSENT", "PARENT_AUTH", "POLICY_STORAGE",
         "POLICY_SIGNING", "COMMAND_STORAGE", "EVENT_STORAGE")


def secrets_env():
    return {f"OGK_{name}_KEY": secrets.token_hex(32) for name in NAMES}


def command(root, *options):
    return [sys.executable, "-B", "-m", "server.runtime", "--db", str(root/"family.db"),
            "--tls-dir", str(root/"certs"), *options]


def initialize(root, keys):
    return subprocess.run(command(root, "--init"), capture_output=True, timeout=20,
                          env={**os.environ, **keys}, text=True)


@pytest.mark.parametrize("key", [b"s"*32, b"k"*32, b"x", bytearray(32)],
                         ids=["policy-reuse", "enrollment-reuse", "short", "mutable"])
def test_key_failure_before_sqlite_is_created(tmp_path, key):
    db = tmp_path/"bad.db"
    with pytest.raises(ValueError):
        create_app(db_path=db, enrollment_key=b"k"*32, consent_cipher=ConsentCipher(b"c"*32),
                   policy_keys=lambda _: b"p"*32, policy_storage_key=b"s"*32, command_storage_key=key)
    assert not db.exists()


def test_reject_incomplete_or_reused_secrets_and_wrong_certificate(tmp_path):
    root = generate(tmp_path/"certs")
    keys = secrets_env()
    first = initialize(tmp_path, {**keys, "OGK_PARENT_AUTH_KEY": ""})
    assert first.returncode != 0 and "configuration rejected" in first.stderr
    second = initialize(tmp_path, {**keys, "OGK_CONSENT_KEY": keys["OGK_POLICY_SIGNING_KEY"]})
    assert second.returncode != 0 and "configuration rejected" in second.stderr
    other = generate(tmp_path/"untrusted")
    (root/"ca.pem").write_bytes((other/"ca.pem").read_bytes())
    third = initialize(tmp_path, keys)
    assert third.returncode != 0 and "configuration rejected" in third.stderr
    for result in (first, second, third):
        assert all(key not in result.stderr+result.stdout for key in keys.values())
    assert not (tmp_path/"family.db").exists()


def test_refuse_uninitialized_serve_or_existing_initialization(tmp_path):
    generate(tmp_path/"certs")
    keys = secrets_env()
    result = subprocess.run(command(tmp_path, "--serve"), env={**os.environ, **keys},
                            capture_output=True, timeout=10, text=True)
    assert result.returncode != 0 and "configuration rejected" in result.stderr
    db = tmp_path/"family.db"
    assert not db.exists()
    db.write_bytes(b"unrelated data")
    result = initialize(tmp_path, keys)
    assert result.returncode != 0 and db.read_bytes() == b"unrelated data"


def test_only_configured_loopback_and_tls(tmp_path):
    generate(tmp_path/"certs")
    keys = secrets_env()
    result = initialize(tmp_path, keys)
    assert result.returncode == 0
    from server.runtime import configuration
    config = configuration(tmp_path/"family.db", tmp_path/"certs", 9443, keys)
    assert config.host == "127.0.0.1" and config.port == 9443
    assert config.is_ssl and not config.access_log and not config.proxy_headers
    assert config.lifespan == "on" and not config.reload and config.workers == 1
    assert config.ws == "websockets-sansio" and config.ws_protocol_class is not None
    assert config.ssl.minimum_version >= ssl.TLSVersion.TLSv1_2
    with pytest.raises(ValueError):
        configuration(tmp_path/"family.db", tmp_path/"certs", 0, keys)


def test_occupied_port_reports_bounded_startup_error(tmp_path):
    generate(tmp_path/"certs")
    keys = secrets_env()
    initialized = initialize(tmp_path, keys)
    assert initialized.returncode == 0
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen()
        port = sock.getsockname()[1]
        result = subprocess.run(command(tmp_path, "--serve", "--port", str(port)),
                                capture_output=True, timeout=15, env={**os.environ, **keys}, text=True)
    assert result.returncode != 0 and result.stderr.strip() == "Server startup failed. Check the local port and dependencies."
    assert not result.stdout


def wait_ready(process, endpoint):
    deadline = time.monotonic()+15
    while time.monotonic() < deadline and process.poll() is None:
        conn = http.client.HTTPSConnection("localhost", endpoint[0], context=endpoint[1], timeout=2)
        try:
            conn.request("GET", "/health")
            response = conn.getresponse()
            assert response.status == 200 and json.loads(response.read()) == {"status": "ok"}
            return
        except ConnectionRefusedError:
            time.sleep(.05)
        finally:
            conn.close()
    pytest.fail("Server did not become ready")


@contextmanager
def running(root, keys):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    ctx = ssl.create_default_context(cafile=str(root/"certs"/"ca.pem"))
    process = subprocess.Popen(command(root, "--serve", "--port", str(port)), env={**os.environ, **keys},
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        wait_ready(process, (port, ctx))
        yield port, ctx
    finally:
        if process.poll() is None:
            process.terminate()
        try:
            out, err = process.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            pytest.fail("Server did not stop")
        assert not err and not out, "unexpected Server CLI output"


def onboard(endpoint):
    cookies = {"session": login(endpoint).value}
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    form = {"csrf": field(page, "csrf"), "creation_id": field(page, "creation_id"),
            "alias": "Mây Xanh", "age_band": "6-11"}
    assert submit(endpoint, cookies, form)[0] == 303
    child, = inventory(endpoint, cookies)
    headers = {"Cookie": "session="+cookies["session"], "X-CSRF-Token": form["csrf"]}
    return child["child_id"], headers


def paired(endpoint, root, headers, child):
    status, value = post(endpoint, "/enroll/code", {"child_id": child, "consent_confirmation": True}, headers)
    assert status == 200
    vault = MemoryVault()
    vault.fingerprint = secrets.token_hex(32)
    credentials = Credentials(wire(endpoint, root), vault)
    assert credentials.pair(value["pairing_code"], True)["state"] == "connected"
    assert credentials.scope()["child_id"] == child
    assert post(endpoint, path(credentials.scope()), draft(), headers)[0] == 201
    return credentials


def grant(endpoint, root, headers, first, second):
    data = payload(first.scope())
    def read(client):
        return client.transport.request("/device/requests", client())["requests"]
    assert first.transport.request("/device/requests", first(), data)["status"] == "pending"
    assert read(second) == []
    client, journal = make_client(first.scope(), endpoint, root)
    route = "/parent/requests/"+data["request_id"]+"/decision"
    with client.session(first()) as channel:
        decision = {"decision": "grant", "expected_version": None}
        assert post(endpoint, route, decision, headers)[0] == 200
        receipt = channel.receive(eligible=True, timeout=5)
        assert receipt["status"] == "applied" and receipt["added_sec"] == 900
        channel.ack(receipt)
        assert post(endpoint, route, decision, headers)[0] == 200
    assert journal.state()["bonus_sec"] == 900 and read(second) == []
    assert read(first)[0]["effect"]["status"] == "applied"


def reports(endpoint, first, second, policy, headers):
    scope = dict(first.scope(), policy_id=policy["policy_id"])
    state = first.transport.request("/events/state", first())
    record = event(scope, state["server_time_utc"], "domain_query", "school.test")
    assert first.transport.request("/events", first(), batch([record]))["accepted_count"] == 1
    route = "/children/"+scope["child_id"]+"/reports/week"
    parent = json.loads(request(endpoint, route, headers={"Cookie": headers["Cookie"]})[2])
    own = first.transport.request("/events/report/week", first())
    other = second.transport.request("/events/report/week", second())
    assert parent["domain_query_count"] == own["domain_query_count"] == 1
    assert other["domain_query_count"] == 0


def test_separate_server_same_family_two_devices_and_restart(tmp_path):
    generate(tmp_path/"certs")
    keys = secrets_env()
    result = initialize(tmp_path, keys)
    assert result.returncode == 0
    from server.runtime import policy_key
    signing = bytes.fromhex(keys["OGK_POLICY_SIGNING_KEY"])
    provision_parent(tmp_path/"family.db", bytes.fromhex(keys["OGK_PARENT_AUTH_KEY"]), LOGIN, PASSWORD)
    result = initialize(tmp_path, keys)
    assert result.returncode != 0
    with running(tmp_path, keys) as endpoint:
        child, headers = onboard(endpoint)
        first, second = (paired(endpoint, tmp_path, headers, child) for _ in range(2))
        first_id, second_id = first.scope()["device_id"], second.scope()["device_id"]
        one, two = policy_key(signing, first_id), policy_key(signing, second_id)
        assert one != two
        policy = first.transport.request("/policy", first())
        assert verify_policy(policy, one, first_id, child)["version"] == 1
        with pytest.raises(ValueError, match="integrity"):
            verify_policy(policy, two, first_id, child)
        grant(endpoint, tmp_path, headers, first, second)
        reports(endpoint, first, second, policy, headers)
    with running(tmp_path, keys) as endpoint:
        cookies = {"session": login(endpoint).value}
        profile, = inventory(endpoint, cookies)
        assert {d["device_id"] for d in profile["devices"]} == {first_id, second_id}
        retained = wire(endpoint, tmp_path).request("/policy", first())
        assert verify_policy(retained, one, first_id, child) == verify_policy(policy, one, first_id, child)
        rows = json.loads(request(endpoint, f"/parent/{child}/audit/1", cookies=cookies)[2])["entries"]
        assert sorted(r["kind"] for r in rows) == ["command", "policy", "policy", "profile", "request"]


@pytest.mark.parametrize("key,route,expected", [
    ("ENROLLMENT", "/device/audit/1", 503),
    ("CONSENT", "/policy", 401),
    ("PARENT_AUTH", "/auth/login", 401),
    ("POLICY_STORAGE", "/policy", 503),
    ("POLICY_SIGNING", "/policy", 503),
    ("COMMAND_STORAGE", "/device/audit/1", 503),
])
def test_reopening_with_wrong_key_rejects_dependent_read_then_recovers(tmp_path, key, route, expected):
    """Scoped probes only. Startup alone does not validate the keys against the DB."""
    from shared.pinned_https import RemoteRejected
    from test_commands import payload as command_payload
    from test_parent_auth import attempt

    generate(tmp_path / "certs")
    keys = secrets_env()
    assert initialize(tmp_path, keys).returncode == 0
    provision_parent(tmp_path / "family.db", bytes.fromhex(keys["OGK_PARENT_AUTH_KEY"]), LOGIN, PASSWORD)
    with running(tmp_path, keys) as endpoint:
        child, headers = onboard(endpoint)
        client = paired(endpoint, tmp_path, headers, child)
        assert post(endpoint, "/commands", command_payload(client.scope()), headers)[0] == 202
        token = client()
        original = client.transport.request("/policy", token)
        entries = client.transport.request("/device/audit/1", token)["entries"]
        assert {row["kind"] for row in entries} == {"policy", "command", "profile"}
    changed = {**keys, f"OGK_{key}_KEY": secrets.token_hex(32)}
    with running(tmp_path, changed) as endpoint:
        if key == "PARENT_AUTH":
            status, _, _, cookies = attempt(endpoint)
            assert status == expected and "session" not in cookies
        else:
            with pytest.raises(RemoteRejected) as rejected:
                wire(endpoint, tmp_path).request(route, token)
            assert rejected.value.status == expected
    with running(tmp_path, keys) as endpoint:
        assert attempt(endpoint)[0] == 303
        restored = wire(endpoint, tmp_path)
        assert restored.request("/policy", token) == original
        assert restored.request("/device/audit/1", token)["entries"] == entries
