"""Disposable Linux loopback TLS/WSS fixture; not product transport or native acceptance."""
import asyncio
import errno
import hashlib
import io
import json
import logging
import os
import socket
import ssl
import sys
from contextlib import ExitStack
from importlib import metadata
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server.privacy import create_private_app
from shared.transport_policy import client_context, verify_peer_pin

CANARY = "OGK_SYNTHETIC_TRANSPORT_42"
ATTEMPTS = []
PORT = None


def verify_namespace():
    assert os.geteuid() != 0
    assert {name for _, name in socket.if_nameindex()} == {"lo"}
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(2)
        code = probe.connect_ex(("192.0.2.1", 443))
    assert code in {errno.ENETUNREACH, errno.EHOSTUNREACH}
    return code


def egress_guard(event, args):
    allowed = True
    if event == "socket.connect":
        address = args[1]
        allowed = isinstance(address, tuple) and address[:2] == ("127.0.0.1", PORT)
    elif event == "socket.getaddrinfo":
        allowed = args[0] == "127.0.0.1" and args[1] == PORT
    elif event in {"socket.gethostbyname", "socket.gethostbyaddr", "socket.sendto", "socket.sendmsg",
                   "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"}:
        allowed = False
    if not allowed:
        ATTEMPTS.append(event)
        raise RuntimeError("synthetic lab egress denied")


def app_fixture():
    from fastapi import WebSocket
    app = create_private_app()
    accepted = []

    @app.get("/health")
    async def health():
        return {"ok": True}

    @app.websocket("/synthetic")
    async def synthetic(ws: WebSocket):
        if ws.headers.get("authorization") != "Bearer " + CANARY:
            await ws.close(code=1008)
            return
        accepted.append(True)
        await ws.accept()
        assert await ws.receive_text() == CANARY
        await ws.send_text("ok")
        await ws.close()

    return app, accepted


def context_factory(config, default_factory):
    context = default_factory()
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    return context


async def https_roundtrip(cafile, pin):
    context = client_context(cafile)
    context.maximum_version = ssl.TLSVersion.TLSv1_2
    reader, writer = await asyncio.open_connection("127.0.0.1", PORT, ssl=context,
                                                   server_hostname="localhost")
    try:
        peer = writer.get_extra_info("ssl_object")
        verify_peer_pin(peer.getpeercert(binary_form=True), pin)
        assert peer.version() == "TLSv1.2"
        writer.write(("GET /health?fixture=" + CANARY + " HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n").encode())
        await writer.drain()
        response = await asyncio.wait_for(reader.read(), 5)
        assert response.startswith(b"HTTP/1.1 200") and b'{"ok":true}' in response
        assert CANARY.encode() not in response
    finally:
        writer.close()
        await writer.wait_closed()
    return "TLSv1.2"


def connection_class(pin):
    from websockets.asyncio.client import ClientConnection

    class PinnedConnection(ClientConnection):
        async def handshake(self, *args, **kwargs):
            peer = self.transport.get_extra_info("ssl_object")
            verify_peer_pin(peer.getpeercert(binary_form=True) if peer else None, pin)
            return await super().handshake(*args, **kwargs)

    return PinnedConnection


def connect(context, pin, auth=True, hostname="localhost"):
    from websockets.asyncio.client import connect as websocket_connect
    return websocket_connect(f"wss://127.0.0.1:{PORT}/synthetic", ssl=context,
                             server_hostname=hostname, create_connection=connection_class(pin),
                             additional_headers={"Authorization": "Bearer " + CANARY} if auth else None,
                             proxy=None, compression=None, open_timeout=5, close_timeout=2,
                             max_size=4096, ping_interval=None, user_agent_header=None)


async def rejected(context, pin, exception, auth=True, hostname="localhost"):
    try:
        async with connect(context, pin, auth, hostname):
            raise AssertionError("unexpected handshake success")
    except exception as exc:
        return exc


async def wire_checks(cert, pin, accepted):
    from websockets.exceptions import InvalidStatus
    tls12 = await https_roundtrip(cert, pin)
    context = client_context(cert)
    context.minimum_version = ssl.TLSVersion.TLSv1_3
    async with connect(context, pin) as ws:
        tls13 = ws.transport.get_extra_info("ssl_object").version()
        assert tls13 == "TLSv1.3"
        await ws.send(CANARY)
        assert await asyncio.wait_for(ws.recv(), 5) == "ok"
    assert len(accepted) == 1
    await rejected(client_context(cert), "0" * 64, ssl.SSLCertVerificationError)
    await rejected(ssl.create_default_context(), pin, ssl.SSLCertVerificationError)
    await rejected(client_context(cert), pin, ssl.SSLCertVerificationError, hostname="wrong.invalid")
    exc = await rejected(client_context(cert), pin, InvalidStatus, auth=False)
    assert exc.response.status_code == 403 and len(accepted) == 1
    return {"https": tls12, "wss": tls13, "wrong_pin": "REJECTED_BEFORE_UPGRADE",
            "untrusted_certificate": "REJECTED", "wrong_hostname": "REJECTED",
            "unauthorized_upgrade": 403, "accepted_ws_sessions": len(accepted)}


async def serve(cert, key, listener, pin):
    import uvicorn
    from fastapi.telemetry import _asgi
    app, accepted = app_fixture()
    config = uvicorn.Config(app, host="127.0.0.1", port=PORT, ssl_certfile=cert, ssl_keyfile=key,
                            ssl_context_factory=context_factory, ws="websockets-sansio",
                            ws_max_size=4096, ws_per_message_deflate=False, access_log=False,
                            log_config=None, log_level="warning", timeout_graceful_shutdown=3)
    with ExitStack() as stack:
        spies = [stack.enter_context(patch.object(obj, name, side_effect=RuntimeError("provider touched")))
                 for obj, name in [(_asgi.trace, "get_tracer_provider"),
                                   (_asgi.metrics, "get_meter_provider"), (_asgi, "get_logger_provider")]]
        server = uvicorn.Server(config)
        task = asyncio.create_task(server.serve(sockets=[listener]))
        try:
            for _ in range(100):
                if server.started or task.done():
                    break
                await asyncio.sleep(0.05)
            assert server.started and config.ssl.minimum_version == ssl.TLSVersion.TLSv1_2
            result = await wire_checks(cert, pin, accepted)
            assert all(spy.call_count == 0 for spy in spies)
            result["telemetry_provider_calls"] = 0
        finally:
            server.should_exit = True
            await asyncio.wait_for(task, 8)
    return result


def main():
    global PORT
    cert, key = sys.argv[1:]
    assert metadata.version("websockets") == "17.4"
    assert metadata.version("fastapi") == "0.166.0"
    assert metadata.version("uvicorn") == "0.56.0"
    os.environ.update(FASTAPI_OTEL_AUTO_CONFIGURE="true", OTEL_EXPORTER_OTLP_ENDPOINT="https://forbidden.invalid",
                      WSS_PROXY="http://forbidden.invalid:3128", HTTPS_PROXY="http://forbidden.invalid:3128", NO_PROXY="")
    namespace_code = verify_namespace()
    pin = hashlib.sha256(ssl.PEM_cert_to_DER_cert(Path(cert).read_text())).hexdigest()
    capture = io.StringIO()
    handler = logging.StreamHandler(capture)
    logging.getLogger().addHandler(handler)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        PORT = listener.getsockname()[1]
        sys.addaudithook(egress_guard)
        try:
            socket.getaddrinfo("forbidden.invalid", 443)
        except RuntimeError as exc:
            assert str(exc) == "synthetic lab egress denied"
        assert ATTEMPTS == ["socket.getaddrinfo"]
        ATTEMPTS.clear()
        result = asyncio.run(serve(cert, key, listener, pin))
    assert not ATTEMPTS and CANARY not in capture.getvalue()
    result.update(status="PASS_SYNTHETIC_WIRE", interfaces=["lo"], namespace_egress_exit=namespace_code,
                  monitored_egress_attempts=ATTEMPTS, log_canary_leaks=0, backend="websockets-sansio",
                  versions={n: metadata.version(n) for n in ("fastapi", "uvicorn", "websockets")})
    print("OGK_TRANSPORT_WIRE " + json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
