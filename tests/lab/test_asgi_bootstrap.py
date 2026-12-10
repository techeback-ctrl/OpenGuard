"""Run the actual ASGI server on a disposable TLS loopback socket."""
import socket
import threading
import time
from tempfile import TemporaryDirectory
from pathlib import Path

import uvicorn

from server.app import create_app
from tools.lab_tls import generate, certificate_pin, connect_pinned


def test_asgi_https_health(tmp_path):
    with TemporaryDirectory(dir=tmp_path) as directory, socket.socket() as listener:
        root = generate(Path(directory) / "certs")
        listener.bind(("127.0.0.1", 0))
        config = uvicorn.Config(create_app(), ssl_certfile=str(root / "server.pem"),
                                ssl_keyfile=str(root / "server.key"),
                                lifespan="off", access_log=False)
        server = uvicorn.Server(config)
        worker = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        worker.start()
        try:
            deadline = time.monotonic() + 5
            while not server.started and worker.is_alive() and time.monotonic() < deadline:
                time.sleep(0.02)
            assert server.started
            with connect_pinned(root, listener.getsockname()[1], certificate_pin(root)) as peer:
                peer.sendall(b"GET /health HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
                response = b""
                while chunk := peer.recv(4096):
                    response += chunk
                assert b"200 OK" in response
                assert b'{"status":"ok"}' in response
        finally:
            server.should_exit = True
            worker.join(6)
            assert not worker.is_alive()
