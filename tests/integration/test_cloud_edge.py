"""Real pinned HTTPS/WSS, synthetic Railway ingress and local DNS routing."""
import socket
import ssl
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

from agent.service.product import ProductRuntime
from agent.service.runtime import ServiceRuntime
from server.auth import provision_parent
from server.cloud import configuration
from shared.pinned_https import PinnedHTTPS
from shared.pinned_wss import open_pinned_wss
from test_dashboard_policy import draft, path
from test_heartbeat import payload
from test_parent_auth import LOGIN, PASSWORD
from test_product_lan import round_trip
import test_server_lan_flow as flow
from test_server_runtime import secrets_env
from tls_fixture import tls_endpoint
from tools.cloud_setup.admin import HOST
from tools.lab_tls import certificate_pin, generate

ALIAS = "demo.up.railway.app"


@pytest.fixture
def cloud(tmp_path, monkeypatch, synthetic_agent_storage, request):
    target = getattr(request, "param", HOST)
    env = dict(secrets_env(), PORT="8080", OGK_CLOUD_HOST=HOST, OGK_EDGE_CIDRS="127.0.0.1/32",
               RAILWAY_VOLUME_MOUNT_PATH=str(tmp_path))
    if target != HOST:
        env["OGK_CLOUD_ALIAS"] = target
    monkeypatch.setattr(Path, "is_mount", lambda p: p == tmp_path)
    configuration(env, initialize=True)
    provision_parent(tmp_path/"ogk"/"family.db", bytes.fromhex(env["OGK_PARENT_AUTH_KEY"]), LOGIN, PASSWORD)
    app = configuration(env).app
    visits = []
    async def proxy(scope, receive, send):
        if scope["type"] != "lifespan":
            visits.append(scope["path"])
            headers = scope["headers"] + [(b"x-real-ip", b"192.0.2.5"), (b"x-forwarded-proto", b"https")]
            scope = dict(scope, scheme=scope["scheme"][:-1], headers=headers)
        await app(scope, receive, send)
    root = generate(tmp_path/"tls", cloud_dns=target)
    with tls_endpoint(proxy, root) as endpoint:
        monkeypatch.setattr(flow, "AUTHORITY", target)
        monkeypatch.setattr(flow, "HOST", target)
        original = socket.getaddrinfo
        def resolve(host, port, *args, **kwargs):
            if host == target and int(port) == 443:
                host, port = "127.0.0.1", endpoint[0]
            assert host in ("localhost", "127.0.0.1", "::1")
            return original(host, port, *args, **kwargs)
        monkeypatch.setattr(socket, "getaddrinfo", resolve)
        yield SimpleNamespace(parent=flow.LabClient(endpoint[0], root), root=root, visits=visits)


@pytest.mark.parametrize("cloud", [HOST, ALIAS], indirect=True)
def test_cloud_home_and_parent_login(cloud):
    parent = cloud.parent
    parent.send("/", expected=303)
    parent.send("/?next=https://unrelated.example.org", expected=403)
    parent.send("/ui/parent", expected=303)
    assert parent.send("/health") == {"status": "ok"}
    parent.send("/ui/login", headers={"Origin": "https://unrelated.example.org"}, expected=403)
    child, headers = flow.onboard(parent)
    assert child and headers["Origin"] == "https://" + flow.AUTHORITY
    assert "workspace-rail" in parent.send("/ui/parent")


def test_cloud_pinning_before_credentials(cloud):
    ca = cloud.root/"ca.pem"
    with pytest.raises(ssl.SSLCertVerificationError):
        PinnedHTTPS("https://"+HOST, ca, "a"*64).request("/policy", "synthetic")
    with pytest.raises(ssl.SSLCertVerificationError):
        open_pinned_wss("wss://"+HOST+"/commands", ca, "a"*64, "synthetic")
    assert not cloud.visits


@pytest.mark.parametrize("cloud", [HOST, ALIAS], indirect=True)
def test_cloud_consent_policy_and_commands(cloud, tmp_path, monkeypatch):
    monkeypatch.setattr(ServiceRuntime, "run", lambda *_: "composed")
    child, cloud.headers = flow.onboard(cloud.parent)
    code = cloud.parent.send("/enroll/code", headers=cloud.headers,
                             data={"child_id":child, "consent_confirmation":True})["pairing_code"]
    core = ProductRuntime.for_lan_lab(tmp_path/"client", cloud=True, host=flow.AUTHORITY, port=443,
        cafile=cloud.root/"ca.pem", pin=certificate_pin(cloud.root).hex(), domains=("school.test","game.test"),
        identity=("synthetic-sid",1), service_name="OpenGuardKidsLab", synthetic=True, initialize=True,
        provision_policy_key=True)
    assert not core.pair(code, False)["paired"] and "/enroll" not in cloud.visits
    assert core.pair(code, True)["paired"]
    assert core._run_agent(threading.Event()) == "composed"
    scope, token = core.credentials.scope(), core.credentials()
    cloud.parent.send(path(scope), headers=cloud.headers, data=draft(), expected=201)
    cycle = core.runtime.quota.runtime.cycle
    assert cycle.tick(token, payload(scope))["latest_policy_version"] == 1
    assert cycle.policy.cache.current()["version"] == 1
    for kind in ("lock", "unlock", "add15"):
        round_trip(cloud, core, core.runtime, token, kind)


def test_cloud_name_mismatch_and_pin_overlap(cloud):
    from agent.sync.lab_server import LabServer
    from agent.sync.server_bundle import check_core_bundle

    ca = cloud.root/"ca.pem"
    pin = certificate_pin(cloud.root).hex()
    with pytest.raises(ValueError, match="bundle"):
        check_core_bundle(LabServer("other.up.railway.app", 443, ca, pin, cloud=True))
    for pins in ((pin, "b"*64), ("b"*64, pin)):
        client = PinnedHTTPS("https://"+HOST, ca, pins)
        from shared.pinned_https import RemoteRejected
        with pytest.raises(RemoteRejected) as error:
            client.request("/policy", "synthetic")
        assert error.value.status == 401
