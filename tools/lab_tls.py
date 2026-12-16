"""Disposable synthetic Lab certificates. Never install the generated CA globally."""
import hashlib
import hmac
import socket
import ssl
import subprocess
from pathlib import Path


def generate(directory, *, lan_ip=None, cloud_dns=None):
    host, san = "localhost", "DNS:localhost,IP:127.0.0.1"
    if cloud_dns is not None:
        from shared.lab_address import cloud_host
        if lan_ip is not None:
            raise ValueError("select one test identity")
        host = cloud_host(cloud_dns)
        san = "DNS:" + host
    if lan_ip is not None:
        from shared.lab_address import private_ipv4

        host = private_ipv4(lan_ip)
        san = "IP:" + host
    root = Path(directory)
    root.mkdir(mode=0o700, exist_ok=False)
    def openssl(*args):
        subprocess.run(["openssl", *args], cwd=root, check=True,
                       capture_output=True, timeout=30)
    openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes",
            "-keyout", "ca.key", "-out", "ca.pem", "-days", "1",
            "-subj", "/CN=OGK disposable lab CA",
            "-addext", "subjectKeyIdentifier=hash",
            "-addext", "basicConstraints=critical,CA:TRUE",
            "-addext", "keyUsage=critical,keyCertSign,cRLSign")
    openssl("req", "-new", "-newkey", "rsa:2048", "-nodes",
            "-keyout", "server.key", "-out", "server.csr",
            "-subj", "/CN=" + host)
    # Strict clients need the issuer key ID even when the CLI omits defaults.
    (root / "extensions").write_text(
        "subjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid:always\n"
        f"subjectAltName={san}\n"
        "basicConstraints=critical,CA:FALSE\nextendedKeyUsage=serverAuth\n")
    openssl("x509", "-req", "-in", "server.csr", "-CA", "ca.pem",
            "-CAkey", "ca.key", "-CAcreateserial", "-days", "1",
            "-extfile", "extensions", "-out", "server.pem")
    return root


def server_context(root):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(root / "server.pem", root / "server.key")
    return ctx


def certificate_pin(root):
    der = ssl.PEM_cert_to_DER_cert((root / "server.pem").read_text())
    return hashlib.sha256(der).digest()


def connect_pinned(root, port, pin, hostname="localhost", version=None):
    ctx = ssl.create_default_context(cafile=str(root / "ca.pem"))
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    if version is not None:
        ctx.maximum_version = version
    raw = socket.create_connection(("127.0.0.1", port), timeout=5)
    try:
        peer = ctx.wrap_socket(raw, server_hostname=hostname)
    except BaseException:
        raw.close()
        raise
    if not hmac.compare_digest(hashlib.sha256(peer.getpeercert(binary_form=True)).digest(), pin):
        peer.close()
        raise ssl.SSLError("certificate pin mismatch")
    return peer
