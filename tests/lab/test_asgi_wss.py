"""Actual Uvicorn WSS handshake with a synthetic scoped identity."""
import socket
import ssl
import threading
import time
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
import uvicorn
from websockets.sync.client import connect
from websockets.exceptions import InvalidStatus

from server.app import create_app
from tools.lab_tls import generate


@pytest.fixture
def wss_endpoint(tmp_path):
    with TemporaryDirectory(dir=tmp_path) as directory, socket.socket() as listener:
        root = generate(Path(directory) / "certs")
        listener.bind(("127.0.0.1", 0))
        app = create_app(lambda token: ("synthetic-device", 3) if token == "lab-only" else None)
        server = uvicorn.Server(uvicorn.Config(app, ssl_certfile=str(root / "server.pem"),
                                ssl_keyfile=str(root / "server.key"), lifespan="off", access_log=False))
        worker = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        worker.start()
        try:
            deadline = time.monotonic() + 5
            while not server.started and worker.is_alive() and time.monotonic() < deadline:
                time.sleep(0.02)
            assert server.started
            ctx = ssl.create_default_context(cafile=str(root / "ca.pem"))
            ctx.minimum_version = ssl.TLSVersion.TLSv1_2
            yield f"wss://localhost:{listener.getsockname()[1]}/commands", ctx
        finally:
            server.should_exit = True
            worker.join(6)
            assert not worker.is_alive()


def test_authenticated_wss(wss_endpoint):
    url, ctx = wss_endpoint
    with connect(url, ssl=ctx, additional_headers={"Authorization": "Bearer lab-only"},
                 proxy=None, open_timeout=5) as ws:
        assert json.loads(ws.recv(timeout=5)) == {"type": "policy_version", "version": 3}


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer invalid"}])
def test_unauthorized_wss(wss_endpoint, headers):
    url, ctx = wss_endpoint
    with pytest.raises(InvalidStatus) as error:
        with connect(url, ssl=ctx, additional_headers=headers, proxy=None, open_timeout=5):
            pytest.fail("unauthorized connection accepted")
    assert error.value.response.status_code == 403
