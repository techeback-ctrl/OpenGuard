"""Explicit host and peer boundaries for the single-process synthetic Lab server."""
from dataclasses import dataclass
from ipaddress import IPv4Address, IPv4Network
import re

LOOPBACK = "127.0.0.1"
PRIVATE = tuple(IPv4Network(block) for block in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
REPORT_FORM = re.compile(r"/ui/parent/[A-Za-z0-9_-]{1,128}/reports/(day|week)/delete")


def private_ipv4(value):
    if type(value) is not str:
        raise ValueError("explicit Lab IPv4 address required")
    address = IPv4Address(value)
    if str(address) != value or not any(
            network.network_address < address < network.broadcast_address for network in PRIVATE):
        raise ValueError("private Lab IPv4 address required")
    return value


def native_report_form(scope):
    """A no-referrer form may send a null Origin. The handler still enforces CSRF and ownership."""
    if (scope["type"] != "http" or scope.get("method") != "POST" or scope.get("query_string")
            or not REPORT_FORM.fullmatch(scope.get("path", ""))):
        return False
    required = ((b"sec-fetch-site", b"same-origin"), (b"sec-fetch-mode", b"navigate"),
                (b"sec-fetch-dest", b"document"), (b"content-type", b"application/x-www-form-urlencoded"))
    return all([v for k, v in scope["headers"] if k.lower() == name] == [expected]
               for name, expected in required)


@dataclass(frozen=True)
class LabEndpoint:
    host: str
    port: int
    peers: frozenset[str]

    @classmethod
    def parse(cls, port, lab_ip=None, peers=()):
        if type(port) is not int or not 1024 <= port <= 65535:
            raise ValueError("invalid Lab port")
        if not isinstance(peers, (list, tuple)):
            raise ValueError("explicit Lab peers required")
        if lab_ip is None and not peers:
            return cls(LOOPBACK, port, frozenset((LOOPBACK,)))
        host = private_ipv4(lab_ip)
        addresses = frozenset(private_ipv4(ip) for ip in peers)
        if not addresses or len(addresses) != len(peers):
            raise ValueError("distinct Lab peers required")
        return cls(host, port, addresses)

    def allows(self, scope):
        client = scope.get("client")
        if not client or client[0] not in self.peers:
            return False
        if (scope["type"], scope.get("scheme")) not in (("http", "https"), ("websocket", "wss")):
            return False
        names = (LOOPBACK, "localhost") if self.host == LOOPBACK else (self.host,)
        headers = scope.get("headers", ())
        hosts = [v for k, v in headers if k.lower() == b"host"]
        if len(hosts) != 1 or hosts[0] not in {f"{name}:{self.port}".encode() for name in names}:
            return False
        origins = [v for k, v in headers if k.lower() == b"origin"]
        if origins == [b"null"]:
            return native_report_form(scope)
        return not origins or origins == [b"https://" + hosts[0]]

    def protect(self, app):
        async def checked(scope, receive, send):
            if scope["type"] == "lifespan" or self.allows(scope):
                return await app(scope, receive, send)
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1008})
                return
            await send({"type": "http.response.start", "status": 403,
                        "headers": [(b"cache-control", b"no-store"), (b"content-length", b"0")]})
            await send({"type": "http.response.body", "body": b""})

        return checked
