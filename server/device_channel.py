"""Read-only device version notification; no remote execution."""
from fastapi import WebSocket

from server.device_api import bearer


def register_channel(app, lookup):
    @app.websocket("/commands")
    async def commands(ws: WebSocket):
        token = bearer(ws) if ws.url.scheme == "wss" and not ws.url.query else None
        identity = lookup(token) if lookup and token else None
        if identity is None:
            await ws.close(code=1008)
            return
        await ws.accept()
        await ws.send_json({"type": "policy_version", "version": identity[1]})
        await ws.close(code=1000)
