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
