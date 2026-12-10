"""Loopback-only Python socket guard for the Windows synthetic acceptance run."""
import ipaddress
import sys


def local(host):
    if host in ("localhost", None, ""):
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except (ValueError, TypeError):
        return False


def guard(event, args):
    if event in ("socket.connect", "socket.bind"):
        address = args[1]
        if isinstance(address, tuple) and not local(address[0]):
            raise PermissionError("non-loopback socket denied")
    if event in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr"):
        if not local(args[0]):
            raise PermissionError("non-loopback resolution denied")


def main():
    sys.addaudithook(guard)
    import socket
    try:
        socket.getaddrinfo("example.invalid",443)
    except PermissionError:
        print("Python socket guard negative control PASS")
    else:
        raise RuntimeError("socket guard failed")
    import pytest
    return pytest.main(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
