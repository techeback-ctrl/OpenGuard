"""Real TLS loopback tests using synthetic data only."""
import socket
import ssl
import threading

import pytest

from tools.lab_tls import generate, server_context, certificate_pin, connect_pinned


@pytest.fixture(scope="module")
def certs(tmp_path_factory):
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(dir=tmp_path_factory.mktemp("tls")) as directory:
        from pathlib import Path
        yield generate(Path(directory) / "certs")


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


def test_untrusted_ca(certs, endpoint):
    port, received = endpoint
    ctx = ssl.create_default_context()
    with socket.create_connection(("127.0.0.1", port), timeout=5) as raw:
        with pytest.raises(ssl.SSLCertVerificationError):
            ctx.wrap_socket(raw, server_hostname="localhost")
    assert not any(received)


def test_downgrade(certs, endpoint):
    import warnings
    port, received = endpoint
    ctx = ssl.create_default_context(cafile=str(certs / "ca.pem"))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_1
        ctx.maximum_version = ssl.TLSVersion.TLSv1_1
    ctx.set_ciphers("DEFAULT:@SECLEVEL=0")
    with socket.create_connection(("127.0.0.1", port), timeout=5) as raw:
        with pytest.raises(ssl.SSLError):
            ctx.wrap_socket(raw, server_hostname="localhost")
    assert not any(received)


def test_cleanup_after_failure(tmp_path):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    with pytest.raises(RuntimeError, match="synthetic failure"):
        with TemporaryDirectory(dir=tmp_path) as directory:
            root = generate(Path(directory) / "certs")
            assert (root / "server.key").exists()
            raise RuntimeError("synthetic failure")
    assert not root.exists()
    with TemporaryDirectory(dir=tmp_path) as directory:
        recovered = generate(Path(directory) / "certs")
        assert server_context(recovered).minimum_version == ssl.TLSVersion.TLSv1_2
