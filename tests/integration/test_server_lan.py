"""T014/T025. Exercise private Lab configuration without opening a LAN listener."""
import asyncio
import http.client
import os
import socket
import ssl
import subprocess
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from websockets.exceptions import InvalidStatus
from websockets.sync.client import connect

from server.auth import provision_parent
from server.runtime import configuration
from shared.pinned_wss import PinnedContext
from test_parent_auth import LOGIN, PASSWORD
from test_server_runtime import command, initialize, onboard, paired, running, secrets_env
from tools.lab_tls import certificate_pin, generate

HOST = "192.168.37.8"
PEERS = ("192.168.37.21", "192.168.37.22")
AUTHORITY = HOST + ":8443"


def call(scope, app):
    replies = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        replies.append(message)

    asyncio.run(app(scope, receive, send))
    return replies


def scope(peer=PEERS[0], host=AUTHORITY, origin=None, *, ws=False):
    headers = [(b"host", host.encode())]
    if origin is not None:
        headers.append((b"origin", origin.encode()))
    return {"type": "websocket" if ws else "http", "scheme": "wss" if ws else "https",
            "headers": headers, "client": (peer, 45000), "server": (HOST, 8443),
            "path": "/commands" if ws else "/health", "method": "GET", "query_string": b"",
            "http_version": "1.1", "root_path": ""}


def initial(root, keys, *flags):
    return subprocess.run(command(root, "--init", *flags), env={**os.environ, **keys},
                          text=True, timeout=15, capture_output=True)


def test_https_rejects_other_authority_or_origin_on_real_loopback(tmp_path):
    generate(tmp_path/"certs")
    keys = secrets_env()
    assert initialize(tmp_path, keys).returncode == 0
    with running(tmp_path, keys) as (port, context):
        for host, origin, expected in (
            ("localhost", "localhost", 200), ("127.0.0.1", "127.0.0.1", 200),
            ("localhost", "127.0.0.1", 403), (HOST, HOST, 403),
            ("localhost", "other.test", 403),
        ):
            with closing(http.client.HTTPSConnection("localhost", port, context=context, timeout=5)) as client:
                client.request("GET", "/health", headers={"Host": f"{host}:{port}",
                               "Origin": f"https://{origin}:{port}"})
                response = client.getresponse()
                assert response.status == expected
                if expected == 403:
                    assert response.getheader("Cache-Control") == "no-store"
                    assert not response.read()


def test_wss_wrong_origin_denied_even_with_valid_token(tmp_path):
    generate(tmp_path/"certs")
    keys = secrets_env()
    assert initialize(tmp_path, keys).returncode == 0
    provision_parent(tmp_path/"family.db", bytes.fromhex(keys["OGK_PARENT_AUTH_KEY"]), LOGIN, PASSWORD)
    with running(tmp_path, keys) as endpoint:
        child, headers = onboard(endpoint)
        client = paired(endpoint, tmp_path, headers, child)
        with pytest.raises(InvalidStatus) as denied:
            with connect(f"wss://localhost:{endpoint[0]}/commands", ssl=endpoint[1], proxy=None,
                         origin="https://other.test", open_timeout=5,
                         additional_headers={"Authorization": "Bearer "+client()}):
                pytest.fail("cross-origin upgrade accepted", pytrace=False)
        assert denied.value.response.status_code == 403


def test_initialize_explicit_private_lab_without_listening(tmp_path):
    generate(tmp_path/"certs", lan_ip=HOST)
    keys = secrets_env()
    args = ("--lab-ip", HOST, "--allow-peer", PEERS[0], "--allow-peer", PEERS[1])
    initialized = initial(tmp_path, keys, *args)
    assert initialized.returncode == 0
    assert not initialized.stdout and not initialized.stderr
    config = configuration(tmp_path/"family.db", tmp_path/"certs", 8443, keys,
                           lab_ip=HOST, peers=PEERS)
    assert (config.host, config.port, config.workers) == (HOST, 8443, 1)
    assert config.is_ssl and not config.proxy_headers and not config.access_log
    assert config.ssl.minimum_version >= ssl.TLSVersion.TLSv1_2
    for peer in PEERS:
        response = call(scope(peer, origin="https://"+AUTHORITY), config.loaded_app)
        assert response[0]["status"] == 200 and response[-1]["body"] == b'{"status":"ok"}'
    assert call(scope(host="localhost:8443"), config.loaded_app)[0]["status"] == 403
    assert call(scope("192.168.37.23"), config.loaded_app)[0]["status"] == 403


@pytest.mark.parametrize("ip,peers", [
    ("0.0.0.0", PEERS), ("203.0.113.1", PEERS), ("127.0.0.1", PEERS),
    ("100.64.0.1", PEERS), ("169.254.2.3", PEERS), ("224.0.0.3", PEERS),
    ("172.32.1.2", PEERS), ("192.168.0.1/24", PEERS), ("::", PEERS),
    ("lab.test", PEERS), ("10.0.0.1\n", PEERS), ("192.168.37.008", PEERS),
    (HOST, ()), (HOST, ("*",)), (HOST, ("192.0.2.8",)), (HOST, (PEERS[0], "localhost")),
    (HOST, (PEERS[1], PEERS[1])), (None, PEERS),
])
def test_invalid_lan_settings_rejected_before_disk(tmp_path, ip, peers):
    db = tmp_path/"family.db"
    with pytest.raises(ValueError):
        configuration(db, tmp_path/"missing", 8443, secrets_env(), initialize=True,
                      lab_ip=ip, peers=peers)
    assert not db.exists()


def test_matching_ca_wrong_ip_or_wrong_mode_rejected_before_db(tmp_path):
    root = generate(tmp_path/"certs")
    keys = secrets_env()
    flags = ("--lab-ip", HOST, "--allow-peer", PEERS[0])
    result = initial(tmp_path, keys, *flags)
    assert result.returncode != 0 and "configuration rejected" in result.stderr
    assert not (tmp_path/"family.db").exists()
    assert all(value not in result.stderr+result.stdout for value in keys.values())
    assert (root/"ca.pem").exists()
    other = tmp_path/"other"
    other.mkdir(mode=0o700)
    generate(other/"certs", lan_ip=PEERS[1])
    for extra in [(), flags]:
        result = initial(other, keys, *extra)
        assert result.returncode != 0 and "configuration rejected" in result.stderr
        assert not (other/"family.db").exists()


def exchange(context, sock):
    with sock, context.wrap_socket(sock, server_side=True) as peer:
        assert peer.recv(4) == b"ping"
        peer.sendall(b"pong")


@pytest.mark.parametrize("ip", ["10.1.2.3", "172.16.1.1", "172.31.1.1", HOST])
def test_tls_ip_identity_and_pin_on_socket_pair(tmp_path, ip):
    root = generate(tmp_path/"certs", lan_ip=ip)
    config = configuration(tmp_path/"family.db", root, 8443, secrets_env(), initialize=True,
                           lab_ip=ip, peers=PEERS)
    context = PinnedContext(root/"ca.pem", certificate_pin(root).hex())
    left, right = socket.socketpair()
    left.settimeout(5)
    right.settimeout(5)
    with ThreadPoolExecutor(max_workers=1) as pool:
        task = pool.submit(exchange, config.ssl, left)
        with right, context.wrap_socket(right, server_hostname=ip) as peer:
            peer.sendall(b"ping")
            assert peer.recv(4) == b"pong"
        task.result(timeout=5)


@pytest.mark.parametrize("ws", [True, False])
@pytest.mark.parametrize("failure", [
    "duplicate-host", "missing-host", "wrong-port", "duplicate-origin", "other-origin",
    "null-origin", "insecure", "no-client", "forwarded", "wrong-host",
])
def test_no_dispatch_to_routes_for_invalid_scopes(ws, failure):
    from server.lab_endpoint import LabEndpoint
    policy = LabEndpoint.parse(8443, HOST, PEERS)
    request = scope(ws=ws, origin="https://"+AUTHORITY)
    headers = request["headers"]
    if failure == "duplicate-host":
        headers.append((b"Host", AUTHORITY.encode()))
    elif failure == "missing-host":
        headers.pop(0)
    elif failure == "duplicate-origin":
        headers.append(headers[1])
    elif failure == "other-origin":
        headers[1] = (b"origin", b"https://other.test")
    elif failure == "null-origin":
        headers[1] = (b"origin", b"null")
    elif failure == "insecure":
        request["scheme"] = "ws" if ws else "http"
    elif failure == "no-client":
        request.pop("client")
    elif failure == "forwarded":
        request["client"] = ("192.168.37.23", 8000)
        headers.append((b"x-forwarded-for", PEERS[0].encode()))
    else:
        fake = HOST + ":8444" if failure == "wrong-port" else "localhost:8443"
        request = scope(host=fake, origin="https://"+fake, ws=ws)

    async def fail(*_):
        pytest.fail("rejected request reached an application route")

    replies = call(request, policy.protect(fail))
    if ws:
        assert replies == [{"type": "websocket.close", "code": 1008}]
    else:
        assert replies[0]["status"] == 403 and replies[1]["body"] == b""


def test_no_ambiguous_or_implicit_lan_mode(tmp_path):
    keys = secrets_env()
    generate(tmp_path/"certs", lan_ip=HOST)
    for args in [("--lab-ip", HOST), ("--allow-peer", PEERS[0]),
                 ("--lab-ip", PEERS[0], "--lab-ip", HOST, "--allow-peer", PEERS[1])]:
        result = initial(tmp_path, keys, *args)
        assert result.returncode != 0 and "configuration rejected" in result.stderr
        assert not (tmp_path/"family.db").exists()
    with pytest.raises(ValueError):
        generate(tmp_path/"invalid", lan_ip=HOST+"\nDNS:other.test")
    assert not (tmp_path/"invalid").exists()


def fallback():
    request = scope(origin="null")
    request.update(path="/ui/parent/p1-child/reports/day/delete", method="POST")
    request["headers"].extend([(b"sec-fetch-site", b"same-origin"), (b"sec-fetch-mode", b"navigate"),
                               (b"sec-fetch-dest", b"document"),
                               (b"content-type", b"application/x-www-form-urlencoded")])
    return request


def test_no_referrer_exception_is_only_for_native_same_origin_report_deletion():
    from server.lab_endpoint import LabEndpoint
    policy = LabEndpoint.parse(8443, HOST, PEERS)
    valid = fallback()
    for change in ({"path": "/enroll"}, {"path": "/ui/parent/c/reports/month/delete"},
                   {"path": "/parent/children"}, {"method": "GET"}, {"query_string": b"x"},
                   {"type": "websocket", "scheme": "wss"}, {"client": ("192.168.37.77", 4000)}):
        assert not policy.allows({**valid, **change})
    for index in range(2, len(valid["headers"])):
        missing = fallback()
        missing["headers"].pop(index)
        assert not policy.allows(missing)
        duplicate = fallback()
        duplicate["headers"].append(duplicate["headers"][index])
        assert not policy.allows(duplicate)
    for index, value in [(1, b"https://other.test"), (2, b"cross-site"), (2, b"same-site"),
                         (3, b"cors"), (4, b"iframe"), (5, b"application/json")]:
        wrong = fallback()
        wrong["headers"][index] = (wrong["headers"][index][0], value)
        assert not policy.allows(wrong)
    assert policy.allows(valid)
