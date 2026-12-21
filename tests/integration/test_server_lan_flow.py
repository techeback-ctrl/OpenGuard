"""Run real TLS and the LAN-configured application with two simulated peers on loopback."""
import http.client
import json
import socket
from contextlib import closing, contextmanager
from http.cookies import SimpleCookie
from urllib.parse import urlencode

from websockets.sync.client import connect

from server.auth import provision_parent
from server.runtime import configuration, policy_key
from shared.pinned_wss import PinnedContext
from shared.policy import verify_policy
from test_dashboard_policy import draft, path
from test_parent_auth import LOGIN, PASSWORD, field
from test_server_lan import HOST, PEERS, AUTHORITY
from test_server_runtime import secrets_env
from tls_fixture import tls_endpoint
from tools.lab_tls import generate, certificate_pin


@contextmanager
def simulate_peer(app, root, address):
    async def simulated(scope, receive, send):
        assert scope["client"][0] == "127.0.0.1"
        await app({**scope, "client": (address, scope["client"][1])}, receive, send)

    with tls_endpoint(simulated, root) as endpoint:
        yield LabClient(endpoint[0], root)


class LabClient:
    def __init__(self, port, root):
        self.loopback = ("127.0.0.1", port)
        self.context = PinnedContext(root/"ca.pem", certificate_pin(root).hex())
        self.cookies = SimpleCookie()

    def send(self, route, *, form=None, data=None, headers=None, expected=200):
        values = {"Host": AUTHORITY, **(headers or {})}
        body = None
        if self.cookies:
            values["Cookie"] = "; ".join(f"{key}={item.value}" for key, item in self.cookies.items()
                                         if item.value and route.startswith(item["path"]))
        if form is not None:
            values.update({"Origin": "https://"+AUTHORITY, "Content-Type": "application/x-www-form-urlencoded"})
            body = urlencode(form)
        if data is not None:
            values["Content-Type"] = "application/json"
            body = json.dumps(data)
        with closing(http.client.HTTPConnection(*self.loopback, timeout=5)) as conn:
            with socket.create_connection(self.loopback, timeout=5) as local:
                conn.sock = self.context.wrap_socket(local, server_hostname=HOST)
                conn.request("POST" if body is not None else "GET", route, body, values)
                response = conn.getresponse()
                assert response.status == expected
                for name, value in response.getheaders():
                    if name.lower() == "set-cookie":
                        self.cookies.load(value)
                raw = response.read()
                if "application/json" in response.getheader("Content-Type", ""):
                    return json.loads(raw)
                return raw.decode("utf-8")

    def pair_code(self, child, headers, name="Máy phòng học"):
        reserved = self.send("/parent/devices", headers=headers, expected=201,
                             data={"child_id": child, "name": name})
        data = {"child_id": child, "consent_confirmation": True, **reserved}
        return self.send("/enroll/code", data=data, headers=headers)["pairing_code"]

    def resume(self, tokens):
        auth = {"Authorization": "Bearer " + tokens["access_token"]}
        with socket.create_connection(self.loopback, timeout=5) as sock:
            with connect(f"wss://{AUTHORITY}/commands", sock=sock, ssl=self.context, proxy=None,
                         additional_headers=auth, open_timeout=5, close_timeout=5) as ws:
                hello = json.loads(ws.recv(timeout=5))
                assert hello["type"] == "command_session" and hello["device_id"] == tokens["device_id"]
                ws.send(json.dumps({"type": "resume", "receipts": []}))
                assert json.loads(ws.recv(timeout=5)) == {"type": "resumed", "confirmed": []}


def onboard(parent):
    page = parent.send("/ui/login")
    parent.send("/auth/login", expected=303,
                form={"csrf": field(page, "csrf"), "identifier": LOGIN, "password": PASSWORD})
    page = parent.send("/ui/parent")
    csrf = field(page, "csrf")
    parent.send("/parent/children", expected=303, headers={"X-Forwarded-For": "192.0.2.1"},
                form={"csrf": csrf, "creation_id": field(page, "creation_id"),
                      "alias": "Mây Xanh", "age_band": "6-11"})
    child, = parent.send("/parent/dashboard")["children"]
    assert not child["devices"]
    return child["child_id"], {"X-CSRF-Token": csrf, "Origin": "https://"+AUTHORITY}


def test_pinned_two_peer_login_pair_policy_resume_and_audit(tmp_path):
    db, keys = tmp_path/"family.db", secrets_env()
    root = generate(tmp_path/"certs", lan_ip=HOST)
    config = configuration(db, root, 8443, keys, initialize=True, lab_ip=HOST, peers=PEERS)
    provision_parent(db, bytes.fromhex(keys["OGK_PARENT_AUTH_KEY"]), LOGIN, PASSWORD)
    with simulate_peer(config.loaded_app, root, PEERS[0]) as parent, \
            simulate_peer(config.loaded_app, root, PEERS[1]) as device:
        child, headers = onboard(parent)
        data = {"pairing_code": parent.pair_code(child, headers), "device_fingerprint": "b"*64}
        tokens = device.send("/enroll", data=data)
        assert tokens["child_id"] == child
        device.send("/enroll", data=data, expected=403)
        parent.send(path(tokens), data=draft(), headers=headers, expected=201)
        auth = {"Authorization": "Bearer " + tokens["access_token"]}
        signed = device.send("/policy", headers=auth)
        signing = policy_key(bytes.fromhex(keys["OGK_POLICY_SIGNING_KEY"]), tokens["device_id"])
        assert verify_policy(signed, signing, tokens["device_id"], child)["version"] == 1
        device.resume(tokens)
        current, = parent.send("/parent/dashboard")["children"][0]["devices"]
        assert current["device_id"] == tokens["device_id"]
        rows = parent.send(f"/parent/{child}/audit/1")["entries"]
        assert {row["kind"] for row in rows} == {"profile", "policy"}
        assert {row["source_ip"] for row in rows} == {PEERS[0]}
