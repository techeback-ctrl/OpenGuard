"""Actual candidate FastAPI ASGI canary, with process-level egress denial."""
import asyncio
import json
import os
import socket
import sys
from contextlib import ExitStack
from importlib import metadata
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

CANARY = "OGK_SYNTHETIC_SECRET_42"
ATTEMPTS = []


def deny_egress(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname",
                 "socket.gethostbyaddr", "socket.sendto", "socket.sendmsg",
                 "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"}:
        ATTEMPTS.append(event)
        raise RuntimeError("egress denied by synthetic lab")


async def request(app, scope, incoming):
    sent = []
    messages = iter(incoming)

    async def receive():
        return next(messages, {"type": "http.disconnect"})

    async def send(message):
        sent.append(message)

    try:
        await app(scope, receive, send)
    except ValueError as exc:
        if str(exc) != CANARY:
            raise
    return sent


def scope_for(kind, path):
    return {"type": kind, "asgi": {"version": "3.0", "spec_version": "2.4"},
            "http_version": "1.1", "scheme": "wss" if kind == "websocket" else "https",
            "method": "POST", "path": path, "raw_path": path.encode(), "root_path": "",
            "query_string": ("synthetic=" + CANARY).encode(), "server": ("lab.invalid", 443),
            "client": ("127.0.0.1", 12345), "subprotocols": [],
            "headers": [(b"content-type", b"application/json"), (b"baggage", CANARY.encode())]}


def setup_routes(app):
    from fastapi import WebSocket

    @app.post("/synthetic")
    async def synthetic(payload: dict):
        assert payload == {"fixture": CANARY}
        return {"ok": True}

    @app.post("/failure")
    async def failure():
        raise ValueError(CANARY)

    @app.websocket("/synthetic-ws")
    async def websocket(ws: WebSocket):
        await ws.accept()
        assert await ws.receive_text() == CANARY
        await ws.send_text("ok")
        await ws.close()


async def exercise(app):
    startup = await request(app, {"type": "lifespan", "asgi": {"version": "3.0"}},
                            [{"type": "lifespan.startup"}, {"type": "lifespan.shutdown"}])
    assert [m["type"] for m in startup] == ["lifespan.startup.complete", "lifespan.shutdown.complete"]
    body = {"type": "http.request", "body": json.dumps({"fixture": CANARY}).encode(), "more_body": False}
    http = await request(app, scope_for("http", "/synthetic"), [body])
    assert http[0]["status"] == 200 and b'"ok":true' in http[-1]["body"]
    bad = await request(app, scope_for("http", "/synthetic"),
                        [{"type": "http.request", "body": b"null", "more_body": False}])
    assert bad[0]["status"] == 422
    error = await request(app, scope_for("http", "/failure"), [body])
    assert error[0]["status"] == 500
    ws = await request(app, scope_for("websocket", "/synthetic-ws"),
                       [{"type": "websocket.connect"}, {"type": "websocket.receive", "text": CANARY}])
    assert [m["type"] for m in ws] == ["websocket.accept", "websocket.send", "websocket.close"]
    assert ws[1]["text"] == "ok"
    assert CANARY not in repr(http + error + ws)
    return ["lifespan", "http_200", "validation_422", "exception_500", "wss_asgi"]


async def run():
    from fastapi import FastAPI
    from fastapi.telemetry import _asgi
    from server.privacy import create_private_app

    os.environ["FASTAPI_OTEL_AUTO_CONFIGURE"] = "true"
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "https://forbidden.invalid"
    with ExitStack() as stack:
        targets = [( _asgi.trace, "get_tracer_provider"), (_asgi.metrics, "get_meter_provider"),
                   (_asgi, "get_logger_provider")]
        spies = [stack.enter_context(patch.object(obj, name, side_effect=RuntimeError("provider touched")))
                 for obj, name in targets]
        try:
            FastAPI()._native_telemetry.enabled()
        except RuntimeError as exc:
            assert str(exc) == "provider touched"
        else:
            raise AssertionError("negative control did not detect default telemetry")
        assert sum(s.call_count for s in spies) > 0
        for spy in spies:
            spy.reset_mock()
        app = create_private_app()
        setup_routes(app)
        results = await exercise(app)
        assert all(spy.call_count == 0 for spy in spies)
        assert not ATTEMPTS
    return results


async def main():
    sys.addaudithook(deny_egress)
    try:
        socket.getaddrinfo("forbidden.invalid", 443)
    except RuntimeError as exc:
        assert str(exc) == "egress denied by synthetic lab"
    assert ATTEMPTS == ["socket.getaddrinfo"]
    ATTEMPTS.clear()
    assert metadata.version("fastapi") == "0.166.0"
    results = await run()
    print("OGK_PRIVACY " + json.dumps({"fastapi": metadata.version("fastapi"),
        "opentelemetry_api": metadata.version("opentelemetry-api"), "checks": results,
        "default_negative_control": "PASS", "egress_negative_control": "PASS",
        "provider_calls": 0, "egress_attempts": ATTEMPTS, "status": "PASS_ASGI_ONLY",
        "scope": "synthetic ASGI; no TLS wire, OS-level egress, or native acceptance"}), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
