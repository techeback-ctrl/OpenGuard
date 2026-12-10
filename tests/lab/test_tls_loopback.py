"""Real TLS loopback tests using synthetic data only."""
import socket
import ssl
import threading

import pytest

from tools.lab_tls import generate, server_context, certificate_pin, connect_pinned


@pytest.fixture(scope="module")
def certs(tmp_path_factory):
    return generate(tmp_path_factory.mktemp("tls") / "certs")


@pytest.fixture
def endpoint(certs):
    received = []
    ctx = server_context(certs)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(5)
        def serve():
            try:
                raw, _ = listener.accept()
                with raw, ctx.wrap_socket(raw, server_side=True) as peer:
                    peer.settimeout(5)
                    data = peer.recv(4096)
                    received.append(data)
                    if data:
                        peer.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK")
            except (OSError, ssl.SSLError):
                pass
        worker = threading.Thread(target=serve, daemon=True)
        worker.start()
        yield listener.getsockname()[1], received
        worker.join(6)
        assert not worker.is_alive()


@pytest.mark.parametrize("version", [ssl.TLSVersion.TLSv1_2, ssl.TLSVersion.TLSv1_3])
def test_https(certs, endpoint, version):
    port, received = endpoint
    with connect_pinned(certs, port, certificate_pin(certs), version=version) as peer:
        assert peer.version() == ("TLSv1.2" if version == ssl.TLSVersion.TLSv1_2 else "TLSv1.3")
        peer.sendall(b"GET /health HTTP/1.1\r\nHost: localhost\r\n\r\n")
        assert b"200 OK" in peer.recv(4096)
    assert received[0].startswith(b"GET /health")


def test_wrong_pin(certs, endpoint):
    port, received = endpoint
    with pytest.raises(ssl.SSLError, match="pin mismatch"):
        connect_pinned(certs, port, bytes(32))
    assert not any(received)


def test_wrong_hostname(certs, endpoint):
    port, received = endpoint
    with pytest.raises(ssl.SSLCertVerificationError):
        connect_pinned(certs, port, certificate_pin(certs), hostname="wrong.test")
    assert not any(received)
