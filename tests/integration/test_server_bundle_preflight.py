"""T014/T025 and T086. Compare public Server TLS material without a network call."""
import hashlib
import ipaddress
import socket
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from agent.sync.server_bundle import check_server_bundle, main
from test_server_lan import HOST
from tools.lab_tls import certificate_pin, generate
from tls_fixture import crlf_pem


def test_matching_server_bundle_is_read_only(tmp_path, monkeypatch):
    root = generate(tmp_path/"certs", lan_ip=HOST)
    pin = certificate_pin(root).hex()
    before = {p: hashlib.sha256(p.read_bytes()).digest() for p in root.iterdir()}
    reads = []
    old = Path.open
    def record(path, *args, **kwargs):
        reads.append(path.name)
        return old(path, *args, **kwargs)
    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", record)
        patch.setattr(socket, "socket", lambda *_: pytest.fail("unexpected socket"))
        patch.setattr(socket, "getaddrinfo", lambda *_: pytest.fail("unexpected DNS"))
        result = check_server_bundle(HOST, 8443, root/"ca.pem", root/"server.pem", pin)
    assert result == {"host": HOST, "port": 8443, "pin_match": True}
    assert sorted(reads) == ["ca.pem", "server.pem"]
    assert before == {p: hashlib.sha256(p.read_bytes()).digest() for p in root.iterdir()}
    assert list(tmp_path.iterdir()) == [root]


@pytest.mark.parametrize("pin", ["0"*64, ("0"*64, "1"*64)])
def test_wrong_server_pin_is_rejected_before_network(tmp_path, pin):
    root = generate(tmp_path/"certs", lan_ip=HOST)
    with pytest.raises(ValueError, match="bundle"):
        check_server_bundle(HOST, 8443, root/"ca.pem", root/"server.pem", pin)


def test_server_certificate_must_match_ip_and_not_contain_private_material(tmp_path):
    root = generate(tmp_path/"certs", lan_ip=HOST)
    with pytest.raises(ValueError, match="bundle"):
        check_server_bundle("192.168.37.22", 8443, root/"ca.pem", root/"server.pem",
                            certificate_pin(root).hex())
    mixed = tmp_path/"mixed.pem"
    mixed.write_bytes((root/"server.pem").read_bytes() + (root/"ca.key").read_bytes())
    with pytest.raises(ValueError, match="bundle"):
        check_server_bundle(HOST, 8443, root/"ca.pem", mixed, certificate_pin(root).hex())


def test_bundle_rejects_bad_port_and_linked_public_files(tmp_path):
    root = generate(tmp_path/"certs", lan_ip=HOST)
    for port in (True, 443, 65536):
        with pytest.raises(ValueError):
            check_server_bundle(HOST, port, root/"ca.pem", root/"server.pem",
                                certificate_pin(root).hex())
    linked = tmp_path/"server.pem"
    linked.hardlink_to(root/"server.pem")
    with pytest.raises(ValueError, match="bundle"):
        check_server_bundle(HOST, 8443, root/"ca.pem", linked, certificate_pin(root).hex())


def test_cli_reports_only_the_result_without_connecting(tmp_path, capsys):
    root = generate(tmp_path/"certs", lan_ip=HOST)
    args = ["--host", HOST, "--port", "8443", "--ca", str(root/"ca.pem"),
            "--server", str(root/"server.pem"), "--pin", certificate_pin(root).hex()]
    assert main(args) == 0
    assert "No network" in capsys.readouterr().out
    assert main(args[:-1] + ["0"*64]) == 2
    assert str(tmp_path) not in capsys.readouterr().err


def test_cli_malformed_arguments_never_echo_data_or_override_settings(tmp_path, capsys):
    root = generate(tmp_path/"certs", lan_ip=HOST)
    args = ["--host", HOST, "--port", "8443", "--ca", str(root/"ca.pem"),
            "--server", str(root/"server.pem"), "--pin", certificate_pin(root).hex()]
    for bad in (["--pin", "0"*64, *args], ["--hos", *args[1:]], [*args, "canary"],
                [*args[:3], "canary", *args[4:]], [*args[:3], "+8443", *args[4:]], args[:-1]):
        assert main(bad) == 2
        output = capsys.readouterr()
        assert not output.out and output.err == "Server bundle did not match the supplied Lab inputs.\n"


def issued(issuer, key, *, intermediate=False, kind="valid"):
    new_key = ec.generate_private_key(ec.SECP256R1())
    now = datetime.now(timezone.utc)
    delta = -2 if kind == "expired" else 1
    subject = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "synthetic")])
    recipe = (x509.CertificateBuilder().subject_name(subject).issuer_name(issuer.subject)
              .serial_number(x509.random_serial_number()).not_valid_before(now-timedelta(days=3))
              .not_valid_after(now+timedelta(days=delta)).public_key(new_key.public_key())
              .add_extension(x509.BasicConstraints(ca=intermediate, path_length=None), critical=True)
              .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(key.public_key()), critical=False))
    if intermediate:
        use = x509.KeyUsage(False, False, False, False, False, True, True, False, False)
        recipe = recipe.add_extension(use, critical=True)
        recipe = recipe.add_extension(x509.SubjectKeyIdentifier.from_public_key(new_key.public_key()), critical=False)
    else:
        ip = x509.IPAddress(ipaddress.IPv4Address(HOST))
        recipe = recipe.add_extension(x509.SubjectAlternativeName([ip]), critical=False)
        if kind != "no-purpose":
            eku = x509.ExtendedKeyUsageOID
            role = eku.CLIENT_AUTH if kind == "client" else eku.SERVER_AUTH
            recipe = recipe.add_extension(x509.ExtendedKeyUsage([role]), critical=False)
    return recipe.sign(key, hashes.SHA256()), new_key


def issue_public_leaf(root, destination, kind="valid"):
    ca = x509.load_pem_x509_certificate((root/"ca.pem").read_bytes())
    key = serialization.load_pem_private_key((root/"ca.key").read_bytes(), password=None)
    leaf, _ = issued(ca, key, kind=kind)
    destination.write_bytes(leaf.public_bytes(serialization.Encoding.PEM))
    return leaf.fingerprint(hashes.SHA256()).hex()


@pytest.fixture(scope="module")
def authorities(tmp_path_factory):
    folder = tmp_path_factory.mktemp("public-chain")
    root = generate(folder/"root", lan_ip=HOST)
    other = generate(folder/"other", lan_ip=HOST)
    issuer = x509.load_pem_x509_certificate((root/"ca.pem").read_bytes())
    key = serialization.load_pem_private_key((root/"ca.key").read_bytes(), password=None)
    return root/"ca.pem", other/"ca.pem", issued(issuer, key, intermediate=True)


@pytest.mark.parametrize("kind", ["valid", "root", "missing", "other-ca", "duplicate", "trailing",
                                  "mixed", "oversize", "no-purpose", "client", "expired", "wrong-level"])
def test_chain_uses_matching_leaf_and_only_its_issuers(authorities, tmp_path, kind):
    ca, other, (intermediate, key) = authorities
    leaf, _ = issued(intermediate, key, kind=kind)
    pem = serialization.Encoding.PEM
    head, issuer = leaf.public_bytes(pem), intermediate.public_bytes(pem)
    chain = head + issuer
    alternatives = {"root": chain+ca.read_bytes(), "missing": head, "duplicate": chain+issuer,
                    "trailing": chain+other.read_bytes(), "mixed": chain+(ca.parent/"ca.key").read_bytes(),
                    "oversize": chain+b" "*65536}
    target = tmp_path/"server.pem"
    target.write_bytes(crlf_pem(alternatives.get(kind, chain)))
    digest = (intermediate if kind == "wrong-level" else leaf).fingerprint(hashes.SHA256()).hex()
    if kind in ("valid", "root"):
        assert check_server_bundle(HOST, 8443, ca, target, digest)["pin_match"]
    else:
        with pytest.raises(ValueError, match="bundle"):
            check_server_bundle(HOST, 8443, other if kind == "other-ca" else ca, target, digest)


@pytest.mark.parametrize("source_newline", [b"\n", b"\r\n"])
def test_crlf_fixture_is_portable_and_idempotent(tmp_path, source_newline):
    root = generate(tmp_path/"certs", lan_ip=HOST)
    for name in ("ca.pem", "server.pem"):
        path = root/name
        source = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", source_newline)
        converted = crlf_pem(source)
        assert b"\r\r\n" not in converted and crlf_pem(converted) == converted
        path.write_bytes(converted)
    assert check_server_bundle(HOST, 8443, root/"ca.pem", root/"server.pem",
                               certificate_pin(root).hex())["pin_match"]


@pytest.mark.parametrize("name", ["ca.pem", "server.pem"])
def test_double_cr_pem_is_not_a_valid_bundle(tmp_path, name):
    root = generate(tmp_path/"certs", lan_ip=HOST)
    pin = certificate_pin(root).hex()
    path = root/name
    path.write_bytes(crlf_pem(path.read_bytes()).replace(b"\r\n", b"\r\r\n"))
    with pytest.raises(ValueError, match="bundle"):
        check_server_bundle(HOST, 8443, root/"ca.pem", root/"server.pem", pin)
