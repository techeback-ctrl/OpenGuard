"""Read-only device version notification; no remote execution."""
from fastapi import WebSocket


def register_channel(app, lookup):
    @app.websocket("/commands")
    async def commands(ws: WebSocket):
        scheme, _, token = ws.headers.get("authorization", "").partition(" ")
        identity = lookup(token) if lookup and scheme.lower() == "bearer" and token else None
        if identity is None:
            await ws.close(code=1008)
            return
        await ws.accept()
        await ws.send_json({"type": "policy_version", "version": identity[1]})
        await ws.close(code=1000)
