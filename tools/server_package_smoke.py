"""Exercise installed Server, real TLS/HTTP and login on an isolated loopback listener."""
import asyncio
import http.client
import ipaddress
import json
import re
import secrets
import socket
import ssl
import sys
import tempfile
import threading
import time
from contextlib import closing
from pathlib import Path
from urllib.parse import urlencode

import server
import uvicorn
from server.auth import provision_parent
from server.runtime import NAMES, configuration
from tools.lab_tls import generate


def guard(event, args):
    if event in ("socket.bind", "socket.connect") and isinstance(args[1], tuple):
        if not ipaddress.ip_address(args[1][0]).is_loopback:
            raise PermissionError("package smoke allows loopback only")
    if event in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr"):
        if args[0] not in ("localhost", "127.0.0.1", "::1", None):
            raise PermissionError("package smoke allows loopback resolution only")


def request(port, context, path, data=None, cookie=None):
    headers = {}
    if cookie:
        headers["Cookie"] = cookie
    if data is not None:
        headers.update({"Content-Type": "application/x-www-form-urlencoded",
                        "Origin": f"https://localhost:{port}"})
    with closing(http.client.HTTPSConnection("localhost", port, context=context, timeout=10)) as conn:
        conn.request("GET" if data is None else "POST", path, data, headers)
        response = conn.getresponse()
        return response.status, dict(response.getheaders()), response.read()


def exercise(port, tls, username, password):
    context = ssl.create_default_context(cafile=str(tls/"ca.pem"))
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    status, _, raw = request(port, context, "/health")
    assert status == 200 and json.loads(raw) == {"status": "ok"}
    status, headers, raw = request(port, context, "/ui/login")
    headers = {name.lower(): value for name, value in headers.items()}
    assert status == 200 and headers["cache-control"] == "no-store"
    csrf = re.search(rb'name="csrf"[^>]*value="([^"]+)"', raw)
    assert csrf is not None
    cookie = headers["set-cookie"].split(";", 1)[0]
    status, _, _ = request(port, context, "/auth/login", urlencode(
        {"csrf": csrf[1].decode("ascii"), "identifier": username, "password": password}), cookie)
    assert status == 303
    print("Installed Server HTTPS health, login page and synthetic authentication PASS")


def serve(config, listener, tls, username, password):
    app = uvicorn.Server(config)
    errors = []

    def run():
        try:
            with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
                runner.run(app.serve(sockets=[listener]))
        except BaseException as error:
            errors.append(type(error).__name__)

    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    try:
        deadline = time.monotonic()+15
        while not app.started and worker.is_alive() and time.monotonic()<deadline:
            time.sleep(.05)
        assert app.started and not errors
        exercise(config.port, tls, username, password)
    finally:
        app.should_exit = True
        worker.join(20)
        assert not worker.is_alive() and not errors


def main():
    site = Path(sys.prefix)/"Lib"/"site-packages"
    assert Path(server.__file__).is_relative_to(site)
    sys.addaudithook(guard)
    with tempfile.TemporaryDirectory(prefix="ogk-server-smoke-") as directory:
        root = Path(directory)
        tls = generate(root/"certs")
        db = root/"family.db"
        keys = {"OGK_"+name+"_KEY": secrets.token_hex(32) for name in NAMES}
        username, password = "lab-parent", secrets.token_urlsafe(24)
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
            configuration(db, tls, port, keys, initialize=True)
            provision_parent(db, bytes.fromhex(keys["OGK_PARENT_AUTH_KEY"]), username, password)
            serve(configuration(db, tls, port, keys), listener, tls, username, password)
    print("Packaged Server stopped cleanly; no LAN acceptance claimed")


if __name__ == "__main__":
    main()
