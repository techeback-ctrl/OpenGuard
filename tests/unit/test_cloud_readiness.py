"""Cloud is explicit on both sides. Never contact a public host."""
import asyncio
from pathlib import Path

import pytest

from agent.service import core_host, ipc
from test_core_installer import config

HOST = "ogk-demo.up.railway.app"
ENV = {"OGK_CLOUD_HOST": HOST, "OGK_EDGE_CIDRS": "10.1.2.0/24", "PORT": "8080"}


def test_explicit_cloud_core(tmp_path, monkeypatch):
    monkeypatch.setattr(ipc, "safe_sid", lambda sid: sid)
    value = dict(config(), version=2, host=HOST, port=443)
    assert core_host.options(tmp_path, value)["cloud"] is True
    for change in (dict(version=1), dict(port=8443), dict(host="127.0.0.1"), dict(host="EXAMPLE.COM"),
                   dict(host="a.railway.internal"), dict(host="a.b:443"), dict(host="a.b/path"),
                   dict(host="a.b@c.d"), dict(host="a..org"), dict(host="localhost")):
        with pytest.raises(ValueError):
            core_host.options(tmp_path, dict(value, **change))


def edge_scope():
    return dict(type="http", scheme="http", client=("10.1.2.3", 1234), headers=[
        (b"host", HOST.encode()), (b"x-forwarded-proto", b"https"), (b"x-real-ip", b"192.0.2.3"),
        (b"origin", b"https://" + HOST.encode()), (b"x-forwarded-for", b"spoof")])


def test_trusted_edge_only():
    from server.cloud import Edge
    edge = Edge.parse(ENV)
    scope = edge_scope()
    valid = edge.normalize(scope)
    assert valid["scheme"] == "https" and valid["client"][0] == "192.0.2.3"
    assert b"x-forwarded-for" not in dict(valid["headers"])
    assert edge.normalize(dict(scope, client=("10.1.3.1", 443))) is None
    assert edge.normalize(dict(scope, type="websocket", scheme="ws"))["scheme"] == "wss"
    for key, value in [(b"host", b"wrong.test"), (b"origin", b"https://wrong.test"),
                       (b"x-real-ip", b"invalid"), (b"x-forwarded-proto", b"http")]:
        headers = [(k,v) for k,v in scope["headers"] if k != key]
        for modified in (headers+[(key,value)], scope["headers"]+[(key,value)]):
            assert edge.normalize(dict(scope, headers=modified)) is None
    for item in ("", "0.0.0.0/0", "::/0", "*"):
        with pytest.raises(ValueError):
            Edge.parse(dict(ENV, OGK_EDGE_CIDRS=item))


def test_cloud_alias_keeps_host_and_origin_paired():
    from server.cloud import Edge
    alias = "family.example.org"
    edge = Edge.parse(dict(ENV, OGK_CLOUD_ALIAS=alias))
    scope = edge_scope()
    base = [(k, v) for k, v in scope["headers"] if k not in (b"host", b"origin")]
    for host, other in ((HOST, alias), (alias, HOST)):
        headers = base + [(b"host", (host + ":443").encode())]
        matching = headers + [(b"origin", ("https://" + host).encode())]
        cross = headers + [(b"origin", ("https://" + other).encode())]
        for protocol, scheme in (("http", "http"), ("websocket", "ws")):
            request = dict(scope, type=protocol, scheme=scheme)
            normalized = edge.normalize(dict(request, headers=matching))
            assert normalized["server"] == (host, 443)
            assert dict(normalized["headers"])[b"host"] == host.encode()
            assert edge.normalize(dict(request, headers=cross)) is None
            assert edge.normalize(dict(request, headers=headers + [(b"host", other.encode())])) is None
    assert Edge.parse(ENV).normalize(dict(scope, headers=base + [(b"host", alias.encode())])) is None
    for bad in ("other.example.org", alias + ".evil.org", alias + ":8080", alias + "."):
        assert edge.normalize(dict(scope, headers=base + [(b"host", bad.encode())])) is None
    for bad in ("", "*.example.org", "https://" + alias, alias + ",other.example.org"):
        with pytest.raises(ValueError):
            Edge.parse(dict(ENV, OGK_CLOUD_ALIAS=bad))


def test_cloud_volume_reopen_and_refusal(tmp_path, monkeypatch):
    from server.cloud import configuration
    from server.runtime import NAMES
    import secrets
    env = {**ENV, **{f"OGK_{k}_KEY": secrets.token_hex(32) for k in NAMES},
           "RAILWAY_VOLUME_MOUNT_PATH": str(tmp_path)}
    with pytest.raises(ValueError):
        configuration(env, initialize=True)
    monkeypatch.setattr(Path, "is_mount", lambda p: p == tmp_path)
    with pytest.raises(ValueError):
        configuration(env)
    configuration(env, initialize=True)
    cfg = configuration(env)
    assert cfg.port == 8080 and not cfg.proxy_headers and not cfg.access_log and cfg.workers == 1
    with pytest.raises(FileExistsError):
        configuration(env, initialize=True)
    async def refused():
        messages = []
        async def send(message):
            messages.append(message)
        await cfg.app(dict(edge_scope(), client=("192.0.2.1", 1)), None, send)
        assert messages[0]["status"] == 403
    asyncio.run(refused())
