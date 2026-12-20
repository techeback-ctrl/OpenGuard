"""Direct, bounded HTTPS using the same pre-request certificate pin policy."""
import http.client
import json
import re
import socket
from urllib.parse import urlsplit

from shared.app_picker import DEVICE_APP_PICKER
from shared.pinned_wss import PinnedContext
from shared.transport_policy import trusted_pins


def connect_address(address, timeout, source_address):
    """Retry only Windows WSANO_RECOVERY before TLS. Keep the original HTTPS host."""
    try:
        return socket.create_connection(address, timeout, source_address)
    except socket.gaierror as error:
        if error.errno != 11003:
            raise
        addresses = socket.getaddrinfo(*address, socket.AF_INET, socket.SOCK_STREAM)
        if not addresses:
            raise
        return socket.create_connection(addresses[0][4], timeout, source_address)


def unique_object(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("duplicate response field")
        result[name] = value
    return result


class RemoteRejected(Exception):
    def __init__(self, status):
        super().__init__(f"device request rejected ({status})")
        self.status = status


class InvalidResponse(Exception):
    pass


class PinnedHTTPS:
    def __init__(self, origin, cafile, pin):
        target = urlsplit(origin)
        if (target.scheme != "https" or not target.hostname or target.username is not None
                or target.password is not None or target.path not in ("", "/")
                or target.query or target.fragment):
            raise ValueError("explicit HTTPS origin required")
        self.host, self.port = target.hostname, target.port or 443
        self.cafile, self.pin = cafile, trusted_pins(pin)

    def request(self, route, token, data=None):
        if route not in ("/heartbeat", "/policy", "/device/policy-key", "/events", "/events/state", "/deletion/ack", "/events/report",
                         "/events/report/day", "/events/report/week", "/device/requests", "/auth/child/ticket",
                         DEVICE_APP_PICKER) and not (
                data is None and isinstance(route,str) and re.fullmatch(r"/device/(?:audit/|requests/page/)(?:[1-9][0-9]{0,3}|10000)",route)):
            raise ValueError("unsupported device endpoint")
        if route == "/device/policy-key" and data is not None:
            raise ValueError("key provisioning does not accept a target or body")
        if route=="/auth/child/ticket" and (not isinstance(data,dict) or set(data)!={"consent"} or data["consent"] is not True):
            raise ValueError("explicit child web consent required")
        if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", token):
            raise ValueError("invalid access credential")
        return self._exchange(route,{"Authorization":"Bearer "+token,"Accept":"application/json"},data)

    def enrollment(self,route,data):
        fields={"/enroll":{"pairing_code","device_fingerprint"},
                "/auth/device/refresh":{"device_id","refresh_token"}}
        if route not in fields or not isinstance(data,dict) or set(data)!=fields[route]:
            raise ValueError("unsupported credential exchange")
        if not all(isinstance(v,str) and 0<len(v)<=256 and v.isascii() for v in data.values()):
            raise ValueError("invalid credential exchange")
        return self._exchange(route,{"Accept":"application/json"},data)

    def _exchange(self,route,headers,data):
        context = PinnedContext(self.cafile, self.pin)
        conn = http.client.HTTPSConnection(self.host, self.port, context=context, timeout=5)
        conn._create_connection = connect_address
        try:
            if data is not None:
                headers["Content-Type"] = "application/json"
            conn.request("POST" if data is not None else "GET", route,
                         None if data is None else json.dumps(data, allow_nan=False, separators=(",", ":")), headers)
            response = conn.getresponse()
            if response.status != 200:
                raise RemoteRejected(response.status)
            if response.getheader("Cache-Control") != "no-store":
                raise InvalidResponse("missing no-store")
            raw = response.read(131073)
            if len(raw) > 131072:
                raise InvalidResponse("oversized response")
            try:
                result = json.loads(raw, object_pairs_hook=unique_object)
            except (ValueError, UnicodeError, RecursionError):
                raise InvalidResponse("invalid JSON response") from None
            if not isinstance(result, dict):
                raise InvalidResponse("expected object")
            return result
        finally:
            conn.close()
