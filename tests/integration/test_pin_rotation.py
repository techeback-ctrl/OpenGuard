"""T014/T025. Change the TLS leaf on one real loopback listener between connections."""
import ssl
from datetime import datetime, timedelta, timezone

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from agent.service.components import build_agent
from agent.sync.credentials import Credentials
from agent.sync.managed import RotatingCommandClient
from shared.pinned_https import PinnedHTTPS
from shared.pinned_wss import open_pinned_wss
from test_agent_credentials import MemoryVault
from test_commands import payload, status, submit, make_client
from test_requests import lab
from test_dashboard_policy import draft, publish
from test_enrollment import lab as base_lab, issue
from test_heartbeat import payload as heartbeat
from tls_fixture import tls_endpoint
from tools.lab_tls import certificate_pin, generate, server_context


def new_leaf(root, name, *, expired=False, host="localhost"):
    pem = serialization.Encoding.PEM
    ca = x509.load_pem_x509_certificate((root/"ca.pem").read_bytes())
    key = serialization.load_pem_private_key((root/"ca.key").read_bytes(), password=None)
    leaf_key = ec.generate_private_key(ec.SECP256R1())
    start = datetime.now(timezone.utc) - timedelta(days=2 if expired else 0, minutes=5)
    builder = (x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, host)]))
               .issuer_name(ca.subject).serial_number(x509.random_serial_number()).public_key(leaf_key.public_key())
               .not_valid_before(start).not_valid_after(start + timedelta(hours=6))
               .add_extension(x509.SubjectAlternativeName([x509.DNSName(host)]), critical=False)
               .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
               .add_extension(x509.ExtendedKeyUsage([x509.ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
               .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(key.public_key()), critical=False))
    leaf = builder.sign(key, hashes.SHA256())
    directory = root/name
    directory.mkdir(mode=0o700)
    (directory/"server.pem").write_bytes(leaf.public_bytes(pem))
    (directory/"server.key").write_bytes(leaf_key.private_bytes(
        pem, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    return directory


@pytest.fixture
def listener(lab, tmp_path):
    root = generate(tmp_path/"certs")
    selected = [server_context(root)]
    requests = []

    async def observed(scope, receive, send):
        requests.append((scope["type"], scope["path"]))
        await lab[2](scope, receive, send)

    def choose(peer, _name, _initial):
        peer.context = selected[0]

    with tls_endpoint(observed, root, select_certificate=choose) as endpoint:
        yield root, endpoint, selected, requests


def round_trip(lab, endpoint, client, credentials, kind):
    token = credentials()
    assert credentials.transport.request("/heartbeat", token, heartbeat(credentials.scope()))["server_time_utc"] > 0
    data = payload(credentials.scope(), kind)
    with client.session(token) as channel:
        assert submit(lab, endpoint, data)[0] == 202
        receipt = channel.receive(eligible=True, timeout=5)
        assert receipt["command_id"] == data["command_id"] and receipt["status"] == "applied"
        channel.ack(receipt)
        assert status(endpoint, data["command_id"])[1]["receipt"] == receipt
    assert client.journal.state()["manual_locked"] == (kind == "lock")


def test_same_endpoint_rollover_keeps_pairing_and_reconnects_both_protocols(lab, listener, tmp_path):
    root, endpoint, selected, observed = listener
    backup = new_leaf(root, "backup")
    pins = (certificate_pin(root).hex(), certificate_pin(backup).hex())
    wire = PinnedHTTPS(f"https://localhost:{endpoint[0]}", root/"ca.pem", pins)
    vault = MemoryVault()
    manager = Credentials(wire, vault)
    _, code = issue(lab, endpoint)
    assert manager.pair(code["pairing_code"], True)["state"] == "connected"
    original = vault.read()
    _, journal = make_client(manager.scope(), endpoint, tmp_path)
    client = RotatingCommandClient(f"wss://localhost:{endpoint[0]}/commands", wire.cafile, wire.pin, journal)
    round_trip(lab, endpoint, client, manager, "lock")
    selected[0] = server_context(backup)
    restarted = Credentials(wire, vault)
    assert restarted() and restarted.scope() == manager.scope()
    assert vault.read()["refresh_token"] != original["refresh_token"]
    round_trip(lab, endpoint, client, restarted, "unlock")
    assert observed.count(("http", "/enroll")) == 1
    assert observed.count(("http", "/auth/device/refresh")) == 1
    assert observed.count(("http", "/heartbeat")) == observed.count(("websocket", "/commands")) == 2


@pytest.mark.parametrize("fault", ["unlisted", "ca", "hostname", "expired"])
def test_neither_http_nor_upgrade_reaches_untrusted_peer(lab, listener, fault, tmp_path):
    root, endpoint, selected, observed = listener
    valid_backup = new_leaf(root, "backup")
    peer = (generate(tmp_path/"other-ca") if fault == "ca" else
            new_leaf(root, "other", expired=fault=="expired", host="different.test" if fault=="hostname" else "localhost"))
    second = valid_backup if fault == "unlisted" else peer
    pins = (certificate_pin(root).hex(), certificate_pin(second).hex())
    wire = PinnedHTTPS(f"https://localhost:{endpoint[0]}", root/"ca.pem", pins)
    _, code = issue(lab, endpoint)
    observed.clear()
    selected[0] = server_context(peer)
    vault = MemoryVault()
    assert Credentials(wire, vault).pair(code["pairing_code"], True)["state"] == "untrusted"
    assert vault.read() is None
    with pytest.raises(ssl.SSLCertVerificationError):
        wire.request("/policy", "synthetic")
    with pytest.raises(ssl.SSLCertVerificationError):
        with open_pinned_wss(f"wss://localhost:{endpoint[0]}/commands", wire.cafile, wire.pin, "synthetic"):
            pytest.fail("untrusted upgrade")
    assert observed == []
    selected[0] = server_context(root)
    assert Credentials(wire, vault).pair(code["pairing_code"], True)["state"] == "connected"
    assert observed == [("http", "/enroll")]


def compose(host, root, tmp_path, config, lab, endpoint):
    core = host.product_runtime(root, tmp_path/"state", config)
    if not config["require_existing"]:
        _, code = issue(lab, endpoint)
        assert core.pair(code["pairing_code"], True)["paired"]
    token = core.credentials()
    assert token
    scope = core.credentials.scope()
    service = build_agent(core.root, scope, core.transport, core.credentials,
                          core.pipe, core.identity, core.signing_key, core.domains)
    version = 2 if config["require_existing"] else 1
    assert publish(lab, endpoint, scope, draft(version-1))[0] == 201
    cycle = service.quota.runtime.cycle
    assert cycle.tick(token, heartbeat(scope))["latest_policy_version"] == version
    assert cycle.policy.cache.current()["version"] == version
    return core.credentials, service


def test_product_config_to_vault_policy_and_commands_across_restart(
        lab, listener, tmp_path, monkeypatch, synthetic_agent_storage):
    from tools.scm_lab import product_runtime as host

    root, endpoint, selected, observed = listener
    backup = new_leaf(root, "reserve")
    pins = [certificate_pin(root).hex(), certificate_pin(backup).hex()]
    config = {"network":{"port":endpoint[0], "pin":pins}, "sid":"test", "session":1, "owner":"test",
              "name":"OpenGuardKidsLab-"+"1"*32, "require_existing":False}
    checked = []
    monkeypatch.setattr(host, "verify_private", lambda path, owner:checked.append((path, owner)))

    first, service = compose(host, root, tmp_path, config, lab, endpoint)
    round_trip(lab, endpoint, service.command_client, first, "lock")
    selected[0] = server_context(backup)
    config["require_existing"] = True
    pins.reverse()
    second, resumed = compose(host, root, tmp_path, config, lab, endpoint)
    assert second.scope() == first.scope() and second() != first()
    assert resumed.quota.runtime.engine.journal.state()["manual_locked"]
    round_trip(lab, endpoint, resumed.command_client, second, "unlock")
    assert checked == [(root/"ca.pem", "test")]*2
    assert observed.count(("http", "/enroll")) == 1


def test_unlisted_leaf_cannot_receive_refresh_or_extend_offline_trust(lab, listener):
    root, endpoint, selected, observed = listener
    reserve = new_leaf(root, "reserved")
    pins = (certificate_pin(root).hex(), certificate_pin(reserve).hex())
    wire = PinnedHTTPS(f"https://localhost:{endpoint[0]}", root/"ca.pem", pins)
    now = [0]
    vault = MemoryVault()
    manager = Credentials(wire, vault, clock=lambda:now[0])
    _, code = issue(lab, endpoint)
    assert manager.pair(code["pairing_code"], True)["state"] == "connected"
    before = vault.read()
    observed.clear()
    losses = []
    with manager.watch_trust(lambda:losses.append(True)):
        selected[0] = server_context(new_leaf(root, "unexpected"))
        now[0] = 780
        assert manager.policy_access(before["device_id"], before["child_id"]) == (None, False)
        assert manager.status()["state"] == "untrusted"
        assert losses == [True] and not observed and vault.read() == before
        selected[0] = server_context(reserve)
        now[0] += 60
        assert manager() is None and not observed
    assert Credentials(wire, vault)()
    assert observed == [("http", "/auth/device/refresh")]
    assert vault.read()["refresh_token"] != before["refresh_token"]
