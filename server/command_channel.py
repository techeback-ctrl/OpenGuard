"""Persistent, authenticated WSS delivery with resume-before-delivery."""
import asyncio

from starlette.concurrency import run_in_threadpool

from fastapi import WebSocket
from starlette.websockets import WebSocketDisconnect

from server.device_api import bearer
from shared.commands import decode_message

POLL_SECONDS = 0.25
ACK_SECONDS = 5
MAX_RESUME = 32


async def receive(ws, timeout=ACK_SECONDS):
    return decode_message(await asyncio.wait_for(ws.receive_text(), timeout))


async def resume(ws, commands, token):
    message = await receive(ws)
    if set(message) != {"type", "receipts"} or message["type"] != "resume":
        raise ValueError("resume required")
    receipts = message["receipts"]
    if not isinstance(receipts, list) or len(receipts) > MAX_RESUME:
        raise ValueError("invalid receipt batch")
    if not receipts and await run_in_threadpool(commands.identity, token) is None:
        raise ValueError("session no longer authorized")
    confirmed = []
    for receipt in receipts:
        if await run_in_threadpool(commands.acknowledge, token, receipt) != 200:
            raise ValueError("receipt reconciliation rejected")
        confirmed.append(receipt["command_id"])
    await ws.send_json({"type": "resumed", "confirmed": confirmed})


async def deliver(ws, commands, token, offer):
    await ws.send_json({"type": "command", **offer})
    message = await receive(ws)
    if set(message) != {"type", "receipt"} or message["type"] != "ack":
        raise ValueError("ACK required")
    receipt = message["receipt"]
    if not isinstance(receipt, dict) or receipt.get("command_id") != offer["command"]["command_id"]:
        raise ValueError("ACK command mismatch")
    if await run_in_threadpool(commands.acknowledge, token, receipt) != 200:
        raise ValueError("ACK rejected")
    await ws.send_json({"type": "confirmed", "command_id": receipt["command_id"]})


async def serve(ws, commands, token):
    await resume(ws, commands, token)
    while True:
        status, offer = await run_in_threadpool(commands.offer, token)
        if status != 200:
            await ws.close(code=1008)
            return
        if offer is not None:
            await deliver(ws, commands, token, offer)
        else:
            try:
                await receive(ws, POLL_SECONDS)
            except asyncio.TimeoutError:
                continue
            raise ValueError("unexpected command message")


def register_command_channel(app, commands):
    @app.websocket("/commands")
    async def channel(ws: WebSocket):
        token = bearer(ws)
        identity = await run_in_threadpool(commands.identity, token) if ws.url.scheme == "wss" and not ws.url.query else None
        if identity is None:
            await ws.close(code=1008)
            return
        await ws.accept()
        try:
            await ws.send_json({"type": "command_session", **identity})
            await serve(ws, commands, token)
        except WebSocketDisconnect:
            return
        except asyncio.TimeoutError:
            identity = await run_in_threadpool(commands.identity, token)
            await ws.close(code=1008 if identity is None else 1013)
        except (ValueError, KeyError, TypeError):
            await ws.close(code=1008)
