"""Offline comparison of public Server TLS material for an authorized Lab."""
import hashlib
import ipaddress
import re
import sys

from cryptography import x509
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives.serialization import Encoding
from cryptography.x509.verification import PolicyBuilder, Store, VerificationError

from agent.sync.lab_config import public_chain, validate_ca
from shared.lab_address import private_ipv4
from shared.transport_policy import trusted_pins


def _verify_leaf(ca, chain, host):
    leaf = chain[0]
    verifier = (PolicyBuilder().store(Store([ca]))
                .build_server_verifier(x509.IPAddress(ipaddress.ip_address(host))))
    actual = verifier.verify(leaf, chain[1:])
    if chain != actual and chain != actual[:-1]:
        raise ValueError("unexpected certificates or chain order")
    usage = leaf.extensions.get_extension_for_class(x509.ExtendedKeyUsage).value
    if x509.ExtendedKeyUsageOID.SERVER_AUTH not in usage:
        raise ValueError("server purpose required")
    return leaf.public_bytes(Encoding.DER)


def _check_chains(host, port, cafile, files, pin):
    try:
        private_ipv4(host)
        if type(port) is not int or not 1024 <= port <= 65535:
            raise ValueError
        pins = trusted_pins(pin)
        expected = (pins,) if isinstance(pins, str) else pins
        if len(files) != len(expected):
            raise ValueError
        ca = validate_ca(cafile)
        leaves = (_verify_leaf(ca, public_chain(path), host) for path in files)
        if tuple(sorted(hashlib.sha256(der).hexdigest() for der in leaves)) != expected:
            raise ValueError
    except (OSError, ValueError, TypeError, x509.ExtensionNotFound, x509.DuplicateExtension,
            UnsupportedAlgorithm, VerificationError):
        raise ValueError("invalid public Server bundle") from None


def check_core_bundle(server):
    files = [server.cafile.with_name("server.pem")]
    if isinstance(server.pin, tuple):
        files.append(server.cafile.with_name("server-next.pem"))
    _check_chains(server.host, server.port, server.cafile, files, server.pin)


def check_server_bundle(host, port, cafile, serverfile, pin):
    _check_chains(host, port, cafile, [serverfile], pin)
    return {"host": host, "port": port, "pin_match": True}


def parse_port(value):
    if not re.fullmatch(r"[1-9][0-9]{3,4}", value):
        raise ValueError("invalid Lab port")
    return int(value)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        fields = {"--host", "--port", "--ca", "--server", "--pin"}
        if len(argv) != 2*len(fields) or set(argv[::2]) != fields:
            raise ValueError
        args = dict(zip(argv[::2], argv[1::2]))
        check_server_bundle(args["--host"], parse_port(args["--port"]), args["--ca"],
                            args["--server"], args["--pin"])
    except (OSError, ValueError, TypeError):
        print("Server bundle did not match the supplied Lab inputs.", file=sys.stderr)
        return 2
    print("Server bundle matches the supplied Lab inputs. No network connection was made.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
