"""Literal IPv4 addresses shared by the two ends of an isolated Lab."""
from ipaddress import IPv4Address, IPv4Network

PRIVATE = tuple(IPv4Network(block) for block in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))


def private_ipv4(value):
    if type(value) is not str:
        raise ValueError("explicit Lab IPv4 address required")
    address = IPv4Address(value)
    if str(address) != value or not any(
            network.network_address < address < network.broadcast_address for network in PRIVATE):
        raise ValueError("private Lab IPv4 address required")
    return value


def cloud_host(value):
    """Canonical public DNS syntax only. TLS identity and pins are separate checks."""
    import re
    if type(value) is not str or not 3 <= len(value) <= 253:
        raise ValueError("explicit Cloud DNS name required")
    parts = value.split(".")
    if (len(parts) < 2 or not re.fullmatch("[a-z]{2,63}", parts[-1])
            or parts[-1] in {"internal", "local", "localhost", "invalid", "test", "example", "onion"}
            or any(not re.fullmatch("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", p) for p in parts)):
        raise ValueError("invalid Cloud DNS name")
    return value


def endpoint(host, port, cloud=False):
    if type(port) is not int or type(cloud) is not bool:
        raise ValueError("invalid endpoint")
    if cloud and port == 443:
        return cloud_host(host)
    if not cloud and 1024 <= port <= 65535:
        return private_ipv4(host)
    raise ValueError("invalid Lab port")
