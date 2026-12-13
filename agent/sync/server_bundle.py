"""Offline comparison of public Server TLS material for an authorized Lab."""
import ipaddress
import re
import sys

from cryptography import x509
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives.serialization import Encoding
from cryptography.x509.verification import PolicyBuilder, Store, VerificationError

from agent.sync.lab_config import public_chain, validate_ca
from shared.lab_address import private_ipv4
from shared.transport_policy import trusted_pins, verify_peer_pin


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


def check_server_bundle(host, port, cafile, serverfile, pin):
    try:
        private_ipv4(host)
        if type(port) is not int or not 1024 <= port <= 65535 or type(pin) is not str:
            raise ValueError
        pins = trusted_pins(pin)
        ca = validate_ca(cafile)
        der = _verify_leaf(ca, public_chain(serverfile), host)
        verify_peer_pin(der, pins)
    except (OSError, ValueError, TypeError, x509.ExtensionNotFound, x509.DuplicateExtension,
            UnsupportedAlgorithm, VerificationError):
        raise ValueError("invalid public Server bundle") from None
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
