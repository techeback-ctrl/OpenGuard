"""Real Agent transports and Server on TLS loopback, simulated authorized LAN addresses."""
import socket
import threading
import uuid
from dataclasses import FrozenInstanceError
from types import SimpleNamespace

import pytest

from agent.service.product import ProductRuntime
from agent.service.runtime import ServiceRuntime
from agent.service.setup_ipc import valid_status
from agent.sync.child_web_source import ChildWebSource
from agent.sync.lab_server import scoped_key
from server.auth import provision_parent
from server.runtime import configuration, policy_key
from shared.child_web import UNAVAILABLE
from shared.pinned_https import PinnedHTTPS
from test_commands import payload
from test_dashboard_policy import path, draft
from test_heartbeat import payload as heartbeat
from test_parent_auth import LOGIN, PASSWORD
from test_server_lan import HOST, PEERS, AUTHORITY
from test_server_lan_flow import simulate_peer, onboard
from test_server_runtime import secrets_env
from tools.lab_tls import generate, certificate_pin


def loopback_only(monkeypatch, local):
    """Substitute the network hop, never the hostname used for TLS, pinning, Host or vault AAD."""
    def route(func):
        def scoped(sock, address):
            if address == (HOST, 8443):
                address = local
            if sock.family in (socket.AF_INET, socket.AF_INET6) and address[0] not in ("127.0.0.1", "::1"):
                raise AssertionError("fixture only permits loopback connections")
            return func(sock, address)
        return scoped
    for name in ("connect", "connect_ex"):
        monkeypatch.setattr(socket.socket, name, route(getattr(socket.socket, name)))

    resolver = socket.getaddrinfo

    def resolve(host, port, *args, **kwargs):
        if host == HOST and port in (8443, "8443"):
            host, port = local
        if host not in ("127.0.0.1", "::1", "localhost", None):
            raise AssertionError("fixture only permits loopback resolution")
        return resolver(host, port, *args, **kwargs)

    monkeypatch.setattr(socket, "getaddrinfo", resolve)


def test_lan_fixture_never_resolves_logical_address(monkeypatch):
    physical = ("127.0.0.1", 49321)
    calls = []

    def resolver(host, port, *args, **kwargs):
        calls.append((host, port))
        if host == HOST:
            raise AssertionError("logical Lab address reached the resolver")
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (host, port))]

    monkeypatch.setattr(socket, "getaddrinfo", resolver)
    loopback_only(monkeypatch, physical)
    result = socket.getaddrinfo(HOST, 8443, socket.AF_INET, socket.SOCK_STREAM)
    assert result[0][-1] == physical and calls == [physical]
    socket.getaddrinfo("localhost", 443)
    assert calls[-1] == ("localhost", 443)
    with pytest.raises(AssertionError):
        socket.getaddrinfo(HOST, 8444)
    with pytest.raises(AssertionError):
        socket.getaddrinfo("example.invalid", 443)
    assert calls == [physical, ("localhost", 443)]


@pytest.fixture
def lan(tmp_path, synthetic_agent_storage, monkeypatch, request):
    root, db = generate(tmp_path/"certs", lan_ip=HOST), tmp_path/"family.db"
    keys = secrets_env()
    app = configuration(db, root, 8443, keys, initialize=True, lab_ip=HOST, peers=PEERS,
                        provision_policy_keys=getattr(request, "param", False)).loaded_app
    provision_parent(db, bytes.fromhex(keys["OGK_PARENT_AUTH_KEY"]), LOGIN, PASSWORD)
    visits = []

    async def seen(scope, receive, send):
        visits.append((scope["type"], scope["path"]))
        await app(scope, receive, send)

    with simulate_peer(app, root, PEERS[0]) as parent, simulate_peer(seen, root, PEERS[1]) as peer:
        loopback_only(monkeypatch, peer.loopback)
        child, headers = onboard(parent)
        data = {"child_id": child, "consent_confirmation": True}
        code = parent.send("/enroll/code", data=data, headers=headers)["pairing_code"]
        yield SimpleNamespace(parent=parent, headers=headers, child=child, code=code, calls=[],
                              visits=visits, keys={}, root=root, state=tmp_path/"client",
                              db=db, server_root=bytes.fromhex(keys["OGK_POLICY_SIGNING_KEY"]))


@pytest.fixture(autouse=True)
def composition_only(monkeypatch):
    # Local to this module. The end-to-end scenario imports the LAN fixture and starts the workers.
    monkeypatch.setattr(ServiceRuntime, "run", lambda service, stop, ready: "composed")


def product(lan, **changes):
    def resolve(device, child):
        lan.calls.append((device, child))
        return lan.keys.get((device, child))
    config = dict(host=HOST, port=8443, pin=certificate_pin(lan.root).hex(), cafile=lan.root/"ca.pem",
                  service_name="OpenGuardKidsLab", identity=("synthetic-sid", 1), policy_key_for=resolve,
                  domains=("school.test", "game.test"), synthetic=True, initialize=True)
    return ProductRuntime.for_lan_lab(lan.state, **{**config, **changes})


def compose(lan, core, version):
    assert core._run_agent(threading.Event()) == "composed"
    service, token = core.runtime, core.credentials()
    scope = core.credentials.scope()
    assert service.command_client.uri == "wss://"+AUTHORITY+"/commands"
    assert service.command_client.pin == core.transport.pin
    lan.parent.send(path(scope), headers=lan.headers, data=draft(version-1), expected=201)
    cycle = service.quota.runtime.cycle
    assert cycle.tick(token, heartbeat(scope))["latest_policy_version"] == version
    assert cycle.policy.cache.current()["version"] == version
    return service, token


def round_trip(lan, core, service, token, kind):
    data = payload(core.credentials.scope(), kind)
    with service.command_client.session(token) as channel:
        lan.parent.send("/commands", headers=lan.headers, data=data, expected=202)
        result = channel.receive(eligible=True, timeout=5)
        assert result is not None, f"{kind} missing from authenticated WSS within five seconds"
        assert result["status"] == "applied" and result["command_id"] == data["command_id"]
        channel.ack(result)
        assert not service.command_client.journal.pending(), f"{kind} receipt still pending after ACK"
        status = lan.parent.send("/commands/"+data["command_id"])
        assert status["receipt"] == result
    assert service.command_client.journal.state()["manual_locked"] == (kind == "lock")


def test_product_pairs_once_and_reopens_pinned_vault_for_the_same_machine(lan):
    core = product(lan)
    assert not core.pair(lan.code, False)["paired"] and not lan.visits
    state = core.pair(lan.code, True)
    assert valid_status(state) and state["paired"] and not lan.calls
    identity = (state["device_id"], lan.child)
    # The test administrator injects only the device key in memory after the Server issues the ID.
    lan.keys[identity] = policy_key(lan.server_root, identity[0])
    service, token = compose(lan, core, 1)
    assert lan.calls == [identity]
    round_trip(lan, core, service, token, "lock")
    with pytest.raises(FrozenInstanceError):
        core.transport.host = PEERS[0]
    resumed = product(lan, initialize=False)
    service, rotated = compose(lan, resumed, 2)
    assert resumed.credentials.scope() == core.credentials.scope()
    assert rotated != token and lan.calls == [identity, identity]
    assert not service.command_client.journal.pending(), "confirmed LOCK resurfaced after vault restart"
    assert service.command_client.journal.state()["manual_locked"]
    round_trip(lan, resumed, service, rotated, "unlock")
    assert lan.visits.count(("http", "/enroll")) == 1
    assert lan.visits.count(("http", "/auth/device/refresh")) == 1
    assert lan.visits.count(("websocket", "/commands")) == 2
    for file in lan.state.rglob("*"):
        if file.is_file():
            raw = file.read_bytes()
            assert not any(item in raw for item in (lan.keys[identity], lan.server_root, token.encode(), rotated.encode()))


def test_wrong_pin_never_sends_code_and_never_requests_a_key(lan, tmp_path):
    from test_server_bundle_preflight import issue_public_leaf

    # A consistent local bundle must still fail against a different, CA-valid live leaf.
    ca = tmp_path/"ca.pem"
    ca.write_bytes((lan.root/"ca.pem").read_bytes())
    pin = issue_public_leaf(lan.root, tmp_path/"server.pem")
    core = product(lan, cafile=ca, pin=pin)
    assert core.pair(lan.code, True)["state"] == "untrusted"
    assert not lan.visits and not lan.calls and core.credentials.scope() is None


def test_only_paired_scope_can_resolve_a_nonempty_key(lan):
    core = product(lan)
    assert core.pair(lan.code, True)["paired"]
    scope = core.credentials.scope()
    for bad in ({**scope, "device_id": str(uuid.uuid4())}, {**scope, "child_id": "other"}, None):
        with pytest.raises(ValueError, match="paired"):
            scoped_key(core.transport, core.credentials, bad, core.signing_key)
    assert not lan.calls

    def unavailable(*_):
        raise RuntimeError("sensitive provider details")

    for provider in (unavailable, lambda *_: bytes(32), lambda *_: b"x"*31):
        with pytest.raises(ValueError, match="^device policy key unavailable$"):
            scoped_key(core.transport, core.credentials, scope, provider)
    assert not (lan.state/"runtime").exists()


def test_core_and_parent_agree_on_activity_grant_and_history(lan):
    core = product(lan)
    state = core.pair(lan.code, True)
    lan.keys[(state["device_id"], lan.child)] = policy_key(lan.server_root, state["device_id"])
    service, token = compose(lan, core, 1)
    assert service.sync.sync.tick(token) == "empty"
    current = service.quota.runtime.cycle.policy.cache.current()
    assert service.quota.activity.dns(current["policy_id"], "school.test", False)
    assert service.sync.sync.tick(token) == "accepted"
    own = service.pipe.read_report("day")
    parent = lan.parent.send(f"/children/{lan.child}/reports/day")
    assert own["status"] == "online" and own["local_pending"] == 0
    assert own["report"]["domain_query_count"] == parent["domain_query_count"] == 1
    ident = str(uuid.uuid4())
    data = {"request_id": ident, "kind": "extra_time", "subject_type": None, "subject": None}
    assert service.pipe.requests.submit(data)["status"] == "accepted"
    route = f"/parent/requests/{ident}/decision"
    decision = {"decision": "grant", "expected_version": None}
    with service.command_client.session(token) as channel:
        lan.parent.send(route, data=decision, headers=lan.headers)
        receipt = channel.receive(eligible=True, timeout=5)
        assert receipt["status"] == "applied" and receipt["added_sec"] == 900
        channel.ack(receipt)
        lan.parent.send(route, data=decision, headers=lan.headers)
    assert service.command_client.journal.state()["bonus_sec"] == 900
    row, = service.pipe.requests.read()["requests"]
    assert row["request_id"] == ident and row["effect"]["status"] == "applied"
    assert row["effect"]["command_id"] == receipt["command_id"]
    audit = service.pipe.audit.read(1)["audit"]["entries"]
    assert audit == lan.parent.send(f"/parent/{lan.child}/audit/1")["entries"]
    assert sum(row["audit_id"] == "request:"+ident for row in audit) == 1


def test_absent_device_key_leaves_paired_vault_but_no_runtime(lan):
    core = product(lan)
    assert core.pair(lan.code, True)["paired"]
    with pytest.raises(ValueError, match="policy key"):
        core._run_agent(threading.Event())
    assert not (lan.state/"runtime").exists() and core.runtime is None
    assert lan.visits == [("http", "/enroll")]
    assert len(lan.calls) == 1
    lan.keys[lan.calls[0]] = policy_key(lan.server_root, lan.calls[0][0])
    service, _ = compose(lan, product(lan, initialize=False), 1)
    assert service.quota.runtime.cycle.policy_state == "updated"


def test_lost_runtime_is_not_a_new_device_waiting_for_its_key(lan):
    core = product(lan)
    device = core.pair(lan.code, True)["device_id"]
    with pytest.raises(ValueError, match="policy key"):
        core._run_agent(threading.Event())
    lan.keys[(device, lan.child)] = policy_key(lan.server_root, device)
    first = product(lan, initialize=False)
    service, token = compose(lan, first, 1)
    round_trip(lan, first, service, token, "lock")
    directory = lan.state/"runtime"
    held = directory.rename(lan.state/"held-runtime")
    before = list(lan.visits), list(lan.calls)
    for initialize in (True, False):
        with pytest.raises(ValueError, match="runtime"):
            product(lan, initialize=initialize)
        assert not directory.exists() and before == (lan.visits, lan.calls)
    held.rename(directory)
    resumed = product(lan, initialize=False)
    service, token = compose(lan, resumed, 2)
    assert service.command_client.journal.state()["manual_locked"]
    round_trip(lan, resumed, service, token, "unlock")
    assert lan.visits.count(("http", "/enroll")) == 1


def test_wrong_device_key_never_activates_the_policy(lan):
    core = product(lan, policy_key_for=lambda *_: b"x"*32)
    assert core.pair(lan.code, True)["paired"]
    assert core._run_agent(threading.Event()) == "composed"
    scope = core.credentials.scope()
    lan.parent.send(path(scope), headers=lan.headers, data=draft(), expected=201)
    cycle = core.runtime.quota.runtime.cycle
    cycle.tick(core.credentials(), heartbeat(scope))
    assert cycle.policy_state == "rejected" and cycle.policy.cache.current() is None


def test_existing_vault_rejects_redirect_before_refresh(lan):
    from cryptography.exceptions import InvalidTag
    core = product(lan)
    assert core.pair(lan.code, True)["paired"]
    for change in ({"host": PEERS[0]}, {"port": 8444}, {"pin": "0"*64}):
        with pytest.raises((ValueError, InvalidTag)):
            product(lan, initialize=False, **change)
    assert lan.visits == [("http", "/enroll")] and not lan.calls


def test_wrong_key_on_restart_stops_before_workers_and_keeps_pending_data(lan):
    core = product(lan)
    state = core.pair(lan.code, True)
    lan.keys[(state["device_id"], lan.child)] = policy_key(lan.server_root, state["device_id"])
    service, token = compose(lan, core, 1)
    assert service.sync.sync.tick(token) == "empty"
    current = service.quota.runtime.cycle.policy.cache.current()
    assert service.quota.activity.dns(current["policy_id"], "school.test", False)
    assert service.sync.sync.outbox.count() == 1
    before = list(lan.visits)
    bad = product(lan, initialize=False, policy_key_for=lambda *_: b"x"*32)
    with pytest.raises(ValueError):
        bad._run_agent(threading.Event())
    assert bad.runtime is None and lan.visits == before
    good = product(lan, initialize=False)
    assert good._run_agent(threading.Event()) == "composed"
    assert good.runtime.sync.sync.outbox.count() == 1
    assert good.runtime.sync.sync.tick(good.credentials()) == "accepted"
    assert good.runtime.sync.sync.outbox.count() == 0


def test_no_unusable_web_ticket_is_issued_for_a_nonlocal_handoff():
    observations = []
    transport = SimpleNamespace(host=HOST, port=8443,
                                request=lambda *_: observations.append("request"))
    view = ChildWebSource(transport, lambda: observations.append("credentials"))
    assert view.issue(True) == UNAVAILABLE
    assert observations == []


def test_ordinary_transport_and_shared_fixture_key_still_rejected(tmp_path):
    transport = PinnedHTTPS("https://"+AUTHORITY, tmp_path/"ca.pem", "0"*64)
    with pytest.raises(ValueError):
        ProductRuntime(tmp_path, transport, "ogk-report-lan", ("fixture", 1), b"p"*32,
                       ("school.test",), initialize=True, synthetic=True)
    assert not list(tmp_path.iterdir())


@pytest.fixture(scope="module")
def lab_ca(tmp_path_factory):
    return generate(tmp_path_factory.mktemp("client-ca")/"certs", lan_ip=HOST)/"ca.pem"


@pytest.mark.parametrize("change", [
    {"host": "localhost"}, {"host": "0.0.0.0"}, {"host": "203.0.113.9"},
    {"host": "192.168.37.8\n"}, {"host": "https://192.168.37.8"},
    {"host": HOST+":8443"}, {"port": True}, {"port": 0}, {"port": 1023}, {"port": 65536},
    {"policy_key_for": b"p"*32}, {"synthetic": False}, {"identity": ("synthetic-sid", 0)},
    {"cafile": None}, {"cafile": "ca.pem"}, {"pin": "xyz"}, {"pin": ("0"*64, "0"*64)},
    {"identity": None}, {"identity": ("synthetic-sid",)},
])
def test_explicit_lan_configuration_required_before_vault(tmp_path, lab_ca, change, synthetic_agent_storage):
    params = dict(host=HOST, port=8443, pin="0"*64, cafile=lab_ca,
                  service_name="OpenGuardKidsLab", identity=("synthetic-sid", 1), policy_key_for=lambda *_: None,
                  domains=("school.test",), synthetic=True, initialize=True)
    with pytest.raises(ValueError):
        ProductRuntime.for_lan_lab(tmp_path, **{**params, **change})
    assert not list(tmp_path.iterdir())


def test_missing_or_linked_ca_rejected_before_pairing(tmp_path, lab_ca, monkeypatch):
    from agent.sync.lab_server import LabServer
    with pytest.raises(ValueError, match="CA file"):
        LabServer(HOST, 8443, tmp_path/"missing.pem", "0"*64)
    monkeypatch.setattr(type(lab_ca), "is_symlink", lambda path: path == lab_ca)
    with pytest.raises(ValueError, match="CA file"):
        LabServer(HOST, 8443, lab_ca, "0"*64)


@pytest.mark.parametrize("change", [
    {"synthetic": False}, {"identity": ()}, {"policy_key_for": b"p"*32},
    {"cafile": "//lab.invalid/ca/cert.pem"}, {"cafile": r"\\?\C:\lab\ca.pem"},
    {"state": r"\\lab.invalid\profile\core"},
])
def test_no_path_probes_before_lab_opt_in_and_local_path_check(
        tmp_path, lab_ca, monkeypatch, change, synthetic_agent_storage):
    def unexpected_io(*_):
        pytest.fail("unexpected path probe")

    params = dict(state=tmp_path, host=HOST, port=8443, pin="0"*64, cafile=lab_ca,
                  service_name="OpenGuardKidsLab", identity=("synthetic-sid", 1), policy_key_for=lambda *_: None,
                  domains=("school.test",), synthetic=True, initialize=True)
    with monkeypatch.context() as patch:
        patch.setattr(type(lab_ca), "is_symlink", unexpected_io)
        patch.setattr(type(lab_ca), "is_file", unexpected_io)
        with pytest.raises(ValueError):
            ProductRuntime.for_lan_lab(**{**params, **change})


def provisioned_product(lan, **changes):
    return product(lan, **{"policy_key_for": None, "provision_policy_key": True, **changes})


def test_provisioning_route_is_disabled_by_default(lan):
    from shared.pinned_https import RemoteRejected

    core = provisioned_product(lan)
    assert core.pair(lan.code, True)["paired"]
    with pytest.raises(RemoteRejected) as rejected:
        core.transport.request("/device/policy-key", core.credentials())
    assert rejected.value.status == 404
    with pytest.raises(ValueError, match="policy key"):
        core._run_agent(threading.Event())
    assert not (lan.state/"runtime").exists()


@pytest.mark.parametrize("lan", [True], indirect=True)
def test_scoped_provisioning_once_then_offline_reopen(lan):
    core = provisioned_product(lan)
    assert not core.pair(lan.code, False)["paired"] and not lan.visits
    assert core.pair(lan.code, True)["paired"]
    scope = core.credentials.scope()
    service, token = compose(lan, core, 1)
    expected = policy_key(lan.server_root, scope["device_id"])
    assert core.credentials.vault.policy_key(core.credentials.record) == expected
    assert lan.visits.count(("http", "/device/policy-key")) == 1
    assert not lan.calls
    round_trip(lan, core, service, token, "lock")
    before = list(lan.visits)
    resumed = provisioned_product(lan, initialize=False)
    assert resumed._run_agent(threading.Event()) == "composed"
    assert lan.visits == before
    assert resumed.runtime.command_client.journal.state()["manual_locked"]
    assert resumed.credentials.vault.policy_key(resumed.credentials.record) == expected
    for file in lan.state.rglob("*"):
        if file.is_file():
            raw = file.read_bytes()
            assert all(value not in raw for value in (expected, expected.hex().encode(), lan.server_root))
    with pytest.raises(ValueError, match="replacement"):
        resumed.credentials.vault.save_policy_key(resumed.credentials.record, b"x"*32)


@pytest.mark.parametrize("lan", [True], indirect=True)
def test_key_route_only_returns_authenticated_scope_and_rejects_revoked_device(lan):
    from shared.pinned_https import RemoteRejected

    first = provisioned_product(lan)
    assert first.pair(lan.code, True)["paired"]
    own = first.credentials.scope()
    token = first.credentials()
    other_code = lan.parent.send("/enroll/code", data={"child_id": lan.child, "consent_confirmation": True},
                                 headers=lan.headers)["pairing_code"]
    second = first.transport.enrollment("/enroll", {"pairing_code": other_code, "device_fingerprint": "a"*64})
    value = first.transport.request("/device/policy-key", token)
    another = first.transport.request("/device/policy-key", second["access_token"])
    assert {k: value[k] for k in own} == own
    assert value["policy_key"] == policy_key(lan.server_root, own["device_id"]).hex()
    assert another["device_id"] == second["device_id"] and another["policy_key"] != value["policy_key"]
    with pytest.raises(ValueError):
        first.transport.request("/device/policy-key", token, {"device_id": second["device_id"]})
    lan.parent.send("/device/policy-key", expected=400)
    with pytest.raises(RemoteRejected) as rejected:
        first.transport.request("/device/policy-key", "invalid")
    assert rejected.value.status == 401
    first.credentials.due = 0
    rotated = first.credentials()
    assert rotated and rotated != token
    with pytest.raises(RemoteRejected) as rejected:
        first.transport.request("/device/policy-key", token)
    assert rejected.value.status == 401
    token = rotated
    lan.parent.send("/parent/devices/"+own["device_id"]+"/revoke", expected=303,
                    form={"csrf": lan.headers["X-CSRF-Token"], "confirmation": "revoke"})
    with pytest.raises(RemoteRejected) as rejected:
        first.transport.request("/device/policy-key", token)
    assert rejected.value.status == 401
    assert first.transport.request("/device/policy-key", second["access_token"]) == another
    assert not (lan.state/"runtime").exists()


@pytest.mark.parametrize("lan", [True], indirect=True)
@pytest.mark.parametrize("fault", ["device", "child", "zero", "extra"])
def test_bad_provisioning_response_cannot_claim_runtime(lan, monkeypatch, fault):
    core = provisioned_product(lan)
    assert core.pair(lan.code, True)["paired"]
    scope = core.credentials.scope()
    result = {**scope, "policy_key": "a"*64}
    changes = {"device": {"device_id": str(uuid.uuid4())}, "child": {"child_id": "other"},
               "zero": {"policy_key": "0"*64}, "extra": {"secret": "not allowed"}}
    monkeypatch.setattr(type(core.transport), "request", lambda *_: {**result, **changes[fault]})
    with pytest.raises(ValueError, match="policy key"):
        core._run_agent(threading.Event())
    assert core.credentials.vault.policy_key(core.credentials.record) is None
    assert not (lan.state/"runtime").exists()
