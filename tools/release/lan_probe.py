"""CI-only two-network-namespace wire probe. No Windows enforcement or real data."""
import argparse
import http.client
import json
import logging
import re
import secrets
import shutil
import socket
import ssl
import threading
import time
import uuid
from contextlib import closing
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import urlencode

import uvicorn

from agent.sync.command_journal import CommandJournal
from agent.sync.commands import CommandClient
from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox
from server.auth import provision_parent
from server.runtime import NAMES, configuration
from shared.pinned_https import PinnedHTTPS
from shared.pinned_wss import PinnedContext
from shared.policy import verify_policy
from tools.lab_tls import certificate_pin, generate

HOST = "192.168.57.1"
PEER = "192.168.57.2"
PORT = 8443
ORIGIN = f"https://{HOST}:{PORT}"
LOGIN = "lan-fixture-parent"
PASSWORD = "synthetic lab password only"


def wait_until(predicate, seconds):
    deadline = time.monotonic()+seconds
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(.05)
    raise TimeoutError("owned LAN fixture deadline exceeded")


def server(root):
    private = root/"server"
    private.mkdir(mode=0o700)
    tls = generate(private/"certs", lan_ip=HOST)
    keys = {"OGK_"+name+"_KEY": secrets.token_hex(32) for name in NAMES}
    db = private/"family.db"
    options = dict(lab_ip=HOST, peers=(HOST, PEER), provision_policy_keys=True)
    configuration(db, tls, PORT, keys, initialize=True, **options)
    provision_parent(db, bytes.fromhex(keys["OGK_PARENT_AUTH_KEY"]), LOGIN, PASSWORD)
    public = root/"public"
    public.mkdir()
    for name in ("ca.pem", "server.pem"):
        shutil.copyfile(tls/name, public/name)
    application = uvicorn.Server(configuration(db, tls, PORT, keys, **options))
    errors = []

    def run():
        try:
            application.run()
        except BaseException as error:
            errors.append(type(error).__name__)

    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    try:
        wait_until(lambda: application.started, 20)
        (root/"ready").touch(exist_ok=False)
        wait_until(lambda: (root/"stop").exists(), 150)
    finally:
        application.should_exit = True
        worker.join(20)
        assert not worker.is_alive() and not errors


class Parent:
    def __init__(self, public, pin):
        self.context = PinnedContext(public/"ca.pem", pin)
        self.cookies = SimpleCookie()

    def send(self, path, *, form=None, data=None, csrf=None, expected=200):
        headers = {}
        if self.cookies:
            headers["Cookie"] = "; ".join(f"{key}={item.value}" for key, item in self.cookies.items()
                                          if item.value and path.startswith(item["path"]))
        body = None
        if form is not None:
            headers.update({"Content-Type": "application/x-www-form-urlencoded", "Origin": ORIGIN})
            body = urlencode(form)
        elif data is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(data)
        if csrf is not None:
            headers.update({"X-CSRF-Token": csrf, "Origin": ORIGIN})
        with closing(http.client.HTTPSConnection(HOST, PORT, context=self.context, timeout=5)) as conn:
            conn.request("POST" if body is not None else "GET", path, body, headers)
            response = conn.getresponse()
            assert response.status == expected
            if path != "/health":
                assert response.getheader("Cache-Control") == "no-store"
            for name, value in response.getheaders():
                if name.lower() == "set-cookie":
                    self.cookies.load(value)
            raw = response.read()
            if "application/json" in response.getheader("Content-Type", ""):
                return json.loads(raw)
            return raw.decode("utf-8")


def field(page, name):
    value = re.search(r'name="'+name+r'" value="([^"]+)"', page)
    assert value is not None
    return value[1]


def onboard(parent):
    page = parent.send("/ui/login")
    parent.send("/auth/login", expected=303, form={"csrf": field(page, "csrf"),
                "identifier": LOGIN, "password": PASSWORD})
    page = parent.send("/ui/parent")
    csrf = field(page, "csrf")
    parent.send("/parent/children", expected=303, form={"csrf": csrf,
                "creation_id": field(page, "creation_id"), "alias": "Synthetic LAN", "age_band": "6-11"})
    child, = parent.send("/parent/dashboard")["children"]
    pending = parent.send("/parent/devices", data={"child_id": child["child_id"], "name": "Máy LAN"},
                          csrf=csrf, expected=201)
    code = parent.send("/enroll/code", data={"child_id": child["child_id"], **pending,
                       "consent_confirmation": True}, csrf=csrf)["pairing_code"]
    return child["child_id"], csrf, code


def enroll(parent, wire):
    child, csrf, code = onboard(parent)
    value = {"pairing_code": code, "device_fingerprint": secrets.token_hex(32)}
    tokens = wire.enrollment("/enroll", value)
    assert tokens["child_id"] == child
    token = tokens["access_token"]
    key = wire.request("/device/policy-key", token)
    assert key["child_id"] == child and key["device_id"] == tokens["device_id"]
    draft = {"expected_version": 0, "quota": {"weekday_sec": 1800, "weekend_sec": 3600},
             "schedule": "1"*336, "app_rules": [],
             "domain_rules": [{"domain": "game.test", "include_subdomains": True, "action": "block"}]}
    parent.send("/parent/devices/"+tokens["device_id"]+"/policy", data=draft, csrf=csrf, expected=201)
    policy = verify_policy(wire.request("/policy", token), bytes.fromhex(key["policy_key"]),
                           tokens["device_id"], child)
    assert policy["version"] == 1 and policy["quota"] == draft["quota"]
    return tokens, csrf, policy


def commands(parent, public, pin, root, tokens, csrf):
    path = root/"command.db"
    secret = secrets.token_bytes(32)
    for kind in ("lock", "unlock", "add15"):
        # Reopen the same synthetic journal and WSS for every command.
        journal = CommandJournal(path, tokens["device_id"], tokens["child_id"], secret, synthetic=True)
        client = CommandClient(f"wss://{HOST}:{PORT}/commands", public/"ca.pem", pin, journal)
        data = {"command_id": str(uuid.uuid4()), "device_id": tokens["device_id"], "kind": kind}
        with client.session(tokens["access_token"]) as channel:
            parent.send("/commands", data=data, csrf=csrf, expected=202)
            receipt = channel.receive(eligible=True, timeout=5)
            assert receipt["status"] == "applied" and receipt["command_id"] == data["command_id"]
            channel.ack(receipt)
            assert parent.send("/commands/"+data["command_id"])["receipt"] == receipt
        assert journal.state()["manual_locked"] == (kind == "lock")
    assert journal.state()["bonus_sec"] == 900
    print("Actual cross-namespace WSS LOCK/UNLOCK/ADD15, durable synthetic ACK and journal reopen PASS")


def events(parent, wire, root, tokens, policy):
    token = tokens["access_token"]
    box = Outbox(root/"outbox.db", tokens["device_id"], tokens["child_id"], secrets.token_bytes(32),
                 ("school.test",), synthetic=True)
    sync = EventSync(wire, box)
    assert sync.tick(token) == "empty"
    now = box.estimated_now()
    value = {"ts": now, "device_id": tokens["device_id"], "child_id": tokens["child_id"],
             "type": "domain_query", "subject": "school.test", "duration_sec": None,
             "policy_id": policy["policy_id"]}
    assert box.enqueue(str(uuid.uuid4()), value, now)
    assert sync.tick(token) == "accepted" and box.count() == 0
    own = wire.request("/events/report/day", token)
    remote = parent.send("/children/"+tokens["child_id"]+"/reports/day")
    assert own["domain_query_count"] == remote["domain_query_count"] == 1
    print("Actual cross-namespace event upload and report parity PASS (synthetic event)")


def client(root):
    public = root/"public"
    pin = certificate_pin(public).hex()
    parent = Parent(public, pin)
    wire = PinnedHTTPS(ORIGIN, public/"ca.pem", pin)
    tokens, csrf, policy = enroll(parent, wire)
    try:
        PinnedHTTPS(ORIGIN, public/"ca.pem", "0"*64).request("/policy", tokens["access_token"])
    except ssl.SSLError:
        pass
    else:
        raise AssertionError("wrong pin accepted")
    print("Actual cross-namespace HTTPS enrollment, scoped HMAC, signed quota/policy and wrong-pin rejection PASS")
    local = root/"client"
    local.mkdir(mode=0o700)
    commands(parent, public, pin, local, tokens, csrf)
    events(parent, wire, local, tokens, policy)


def health(root, offline=False):
    public = root/"public"
    parent = Parent(public, certificate_pin(public).hex())
    if offline:
        try:
            parent.send("/health")
        except OSError:
            print("Owned veth link-down blocks HTTPS as expected")
            return
        raise AssertionError("link-down unexpectedly reachable")
    assert parent.send("/health") == {"status": "ok"}
    print("Pinned HTTPS health after veth link restored PASS")


def main():
    import os
    import sys
    if (sys.platform != "linux" or os.getenv("GITHUB_ACTIONS") != "true"
            or os.getenv("OGK_VETH_LAB") != "1"):
        raise SystemExit("disposable isolated CI network only")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("server", "client", "offline", "health"))
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    try:
        if args.mode == "server":
            server(args.root)
        elif args.mode == "client":
            client(args.root)
        else:
            health(args.root, args.mode == "offline")
    except Exception as error:
        print("Isolated LAN probe failed: "+type(error).__name__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
