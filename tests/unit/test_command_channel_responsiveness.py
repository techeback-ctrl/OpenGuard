"""Command DB work must never block the shared HTTPS/WSS event loop."""
import asyncio
import threading
from types import SimpleNamespace

from fastapi import FastAPI

from server import command_channel as channel


def test_command_identity_does_not_stall_asgi_loop(monkeypatch):
    """Hold the real route's storage boundary; another ASGI task must progress."""
    async def scenario():
        owner = threading.get_ident()
        entered, released = threading.Event(), threading.Event()
        closed = []

        def identity(_):
            # RED on the original route, without relying on a scheduler race.
            assert threading.get_ident() != owner, "identity blocks ASGI owner"
            entered.set()
            assert released.wait(2), "independent ASGI task stalled"
            return None

        async def close(*, code):
            closed.append(code)

        app = FastAPI()
        channel.register_command_channel(app, SimpleNamespace(identity=identity))
        route = next(r.endpoint for r in app.routes if r.path == "/commands")
        monkeypatch.setattr(channel, "bearer", lambda _: "synthetic")
        ws = SimpleNamespace(url=SimpleNamespace(scheme="wss", query=""), close=close)
        task = asyncio.create_task(route(ws))
        try:
            assert await asyncio.to_thread(entered.wait, 2)
        finally:
            released.set()
            await task
        assert closed == [1008]

    asyncio.run(scenario())


def test_resume_offer_and_ack_storage_are_off_asgi_owner(monkeypatch):
    async def scenario():
        owner = threading.get_ident()
        calls, sent = [], []
        receipt = {"command_id": "synthetic-id"}

        def store(name, result):
            def call(*_):
                assert threading.get_ident() != owner, name + " blocks ASGI owner"
                calls.append(name)
                return result
            return call

        commands = SimpleNamespace(
            identity=store("identity", {"device_id": "synthetic"}),
            acknowledge=store("ack", 200),
            offer=store("offer", (200, {"command": receipt})),
        )
        messages = iter([{"type": "resume", "receipts": []},
                         {"type": "ack", "receipt": receipt}])

        async def receive(_):
            return next(messages)

        async def send(value):
            sent.append(value)
            if value.get("type") == "confirmed":
                raise StopAsyncIteration

        monkeypatch.setattr(channel, "receive", receive)
        try:
            await channel.serve(SimpleNamespace(send_json=send), commands, "synthetic")
        except StopAsyncIteration:
            pass
        assert calls == ["identity", "offer", "ack"]
        assert [message["type"] for message in sent] == ["resumed", "command", "confirmed"]

    asyncio.run(scenario())
