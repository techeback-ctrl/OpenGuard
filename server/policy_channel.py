"""Authenticated policy invalidation, independent of urgent command deadlines."""
import asyncio
from collections import defaultdict
from contextlib import contextmanager
from threading import Lock

from fastapi import Request, WebSocket
from starlette.concurrency import run_in_threadpool
from starlette.websockets import WebSocketDisconnect

from server.device_api import bearer
from server.enrollment_api import reply
from server.policy_delivery import PolicyDelivery
from server.report_ui import safe
from shared.commands import decode_message


class PolicySignals:
    def __init__(self):
        self.listeners = defaultdict(set)
        self.lock = Lock()

    @contextmanager
    def subscribe(self, device):
        changed = asyncio.Event()
        listener = (asyncio.get_running_loop(), changed)
        with self.lock:
            self.listeners[device].add(listener)
        try:
            yield changed
        finally:
            with self.lock:
                self.listeners[device].discard(listener)
                if not self.listeners[device]:
                    del self.listeners[device]

    def publish(self, device):
        with self.lock:
            targets = tuple(self.listeners.get(device, ()))
        for loop, changed in targets:
            try:
                loop.call_soon_threadsafe(changed.set)
            except RuntimeError:
                # Disconnect during publication. A new session reads the latest version.
                continue


async def exchange(ws, delivery, token, scope, version):
    await ws.send_json({"type": "policy_version", "device_id": scope[0],
                        "child_id": scope[1], "version": version})
    message = decode_message(await asyncio.wait_for(ws.receive_text(), 20))
    if (set(message) != {"type", "version", "result"} or message["type"] != "policy_ack"
            or type(message["version"]) is not int or message["version"] != version
            or message["result"] not in ("pending", "failed", "applied")):
        raise ValueError("invalid policy reply")
    result = message["result"]
    outcome = await run_in_threadpool(delivery.record, token, scope, version, result)
    if outcome == "denied":
        raise ValueError("expired policy session")
    await ws.send_json({"type": "policy_receipt", "version": version, "outcome": outcome})
    return result if outcome == "confirmed" else "superseded"


async def wait_for_change(ws, changed, delay):
    incoming = asyncio.create_task(ws.receive())
    signal = asyncio.create_task(changed.wait())
    try:
        await asyncio.wait((incoming, signal), timeout=delay, return_when=asyncio.FIRST_COMPLETED)
        if incoming.done():
            if incoming.result()["type"] == "websocket.disconnect":
                raise WebSocketDisconnect()
            raise ValueError("unsolicited policy frame")
    finally:
        incoming.cancel()
        signal.cancel()
        await asyncio.gather(incoming, signal, return_exceptions=True)


async def watch(ws, delivery, token, scope, changed):
    confirmed = 0
    while True:
        changed.clear()
        identity = await run_in_threadpool(delivery.identity, token)
        if not identity or identity[:2] != scope:
            raise ValueError("invalid policy scope")
        version = identity[2]
        delay = 2
        if version and version != confirmed:
            result = await exchange(ws, delivery, token, scope, version)
            if result == "applied":
                confirmed = version
            elif result == "superseded":
                continue
            else:
                delay = 5 if result == "failed" else 1
        # Also recheck revocation and revisions committed on a different worker.
        await wait_for_change(ws, changed, delay)


def register_policy_channel(app, editor):
    delivery = editor.delivery = PolicyDelivery(editor)
    signals = PolicySignals()

    @app.get("/parent/devices/{device_id}/policy/sync")
    async def status(request: Request, device_id: str):
        if not safe(request):
            return reply(status=403)
        code, model = await run_in_threadpool(delivery.status, request.cookies.get("session"), device_id)
        return reply(model, code)

    @app.websocket("/policy-updates")
    async def updates(ws: WebSocket):
        token = bearer(ws)
        if not token or ws.url.scheme != "wss" or ws.url.query:
            return await ws.close(code=1008)
        identity = await run_in_threadpool(delivery.identity, token)
        if not identity:
            return await ws.close(code=1008)
        await ws.accept()
        try:
            with signals.subscribe(identity[0]) as changed:
                await watch(ws, delivery, token, identity[:2], changed)
        except WebSocketDisconnect:
            return
        except (ValueError, KeyError, asyncio.TimeoutError):
            await ws.close(code=1008)

    return signals
