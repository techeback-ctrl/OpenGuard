"""Minimal RFC 6455 wire probe over pinned TLS, not a production WS stack."""
import base64
import hashlib
import socket

from tools.lab_tls import generate, server_context, certificate_pin, connect_pinned


def read_headers(peer):
    data = bytearray()
    while not data.endswith(b"\r\n\r\n"):
        chunk = peer.recv(1)
        if not chunk or len(data) >= 8192:
            raise ValueError("invalid headers")
        data.extend(chunk)
    return bytes(data)


def read_exact(peer, size):
    data = bytearray()
    while len(data) < size:
        chunk = peer.recv(size - len(data))
        if not chunk:
            raise EOFError("truncated frame")
        data.extend(chunk)
    return bytes(data)


def test_wss_wire(tmp_path):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    from concurrent.futures import ThreadPoolExecutor
    key = base64.b64encode(bytes(range(16)))
    accept = base64.b64encode(hashlib.sha1(
        key + b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest())
    with TemporaryDirectory(dir=tmp_path) as directory:
        root = generate(Path(directory) / "certs")
        ctx = server_context(root)
        with socket.socket() as listener, ThreadPoolExecutor(max_workers=1) as pool:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            listener.settimeout(5)
            def serve():
                raw, _ = listener.accept()
                with raw, ctx.wrap_socket(raw, server_side=True) as peer:
                    peer.settimeout(5)
                    assert b"Sec-WebSocket-Key: " + key in read_headers(peer)
                    peer.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + accept + b"\r\n\r\n")
                    assert read_exact(peer, 2) == b"\x81\x82"
                    mask = read_exact(peer, 4)
                    payload = read_exact(peer, 2)
                    assert bytes(v ^ mask[i % 4] for i, v in enumerate(payload)) == b"OK"
                    peer.sendall(b"\x81\x02OK")
            future = pool.submit(serve)
            with connect_pinned(root, listener.getsockname()[1], certificate_pin(root)) as peer:
                peer.sendall(b"GET /lab HTTP/1.1\r\nHost: localhost\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: " + key + b"\r\n\r\n")
                headers = read_headers(peer)
                assert headers.startswith(b"HTTP/1.1 101 ")
                assert b"Sec-WebSocket-Accept: " + accept in headers
                peer.sendall(b"\x81\x82\x01\x02\x03\x04" + bytes([79 ^ 1, 75 ^ 2]))
                assert read_exact(peer, 4) == b"\x81\x02OK"
            future.result(timeout=6)
