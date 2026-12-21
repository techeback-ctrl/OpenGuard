"""Opt-in Railway Lab behind an explicitly trusted TLS terminator."""
import argparse
from dataclasses import dataclass
from ipaddress import ip_address, ip_network
import logging
import os
from pathlib import Path
import re
import sqlite3
from zoneinfo import ZoneInfo

import uvicorn
from fastapi import Request
from fastapi.responses import RedirectResponse, Response

from server.lab_endpoint import native_report_form
from server.report_ui import HEADERS, safe
from server.runtime import check_database, database_app, read_keys
from shared.lab_address import cloud_host


def values(headers, name):
    return [v for k, v in headers if k.lower() == name]


@dataclass(frozen=True)
class Edge:
    host: str
    networks: tuple
    alias: str | None = None

    @classmethod
    def parse(cls, env):
        host = cloud_host(env.get("OGK_CLOUD_HOST"))
        alias = cloud_host(env["OGK_CLOUD_ALIAS"]) if "OGK_CLOUD_ALIAS" in env else None
        networks = tuple(ip_network(s) for s in env.get("OGK_EDGE_CIDRS", "").split(","))
        if any(n.prefixlen == 0 or n.is_multicast or n.is_unspecified for n in networks):
            raise ValueError("explicit proxy networks required")
        return cls(host, networks, alias)

    def request_host(self, headers):
        hosts = values(headers, b"host")
        for host in (self.host, self.alias):
            if host and hosts in ([host.encode("ascii")], [(host + ":443").encode("ascii")]):
                return host
        return None

    def normalize(self, scope):
        if (scope.get("type"), scope.get("scheme")) not in (("http", "http"), ("websocket", "ws")):
            return None
        headers = scope.get("headers", ())
        try:
            peer = ip_address((scope.get("client") or ("",))[0])
            if not any(peer in n for n in self.networks):
                return None
            raw, = values(headers, b"x-real-ip")
            remote = ip_address(raw.decode("ascii"))
            if remote.is_unspecified or remote.is_multicast or "%" in str(remote):
                return None
        except (ValueError, UnicodeError):
            return None
        host = self.request_host(headers)
        if host is None or values(headers, b"x-forwarded-proto") != [b"https"]:
            return None
        name = host.encode("ascii")
        origins = values(headers, b"origin")
        if origins and origins != [b"https://" + name]:
            if origins != [b"null"] or not native_report_form(scope):
                return None
        clean = [(k,v) for k,v in headers if k.lower() not in
                 (b"host", b"x-real-ip", b"forwarded") and not k.lower().startswith(b"x-forwarded-")]
        return dict(scope, headers=[(b"host", name), *clean], server=(host,443),
                    scheme=scope["scheme"]+"s", client=(str(remote),0))

    def protect(self, app):
        async def checked(scope, receive, send):
            if scope["type"] == "lifespan":
                return await app(scope, receive, send)
            normalized = self.normalize(scope)
            if normalized is not None:
                return await app(normalized, receive, send)
            if scope["type"] == "websocket":
                return await send({"type": "websocket.close", "code": 1008})
            await send({"type":"http.response.start", "status":403,
                        "headers":[(b"cache-control",b"no-store"), (b"content-length",b"0")]})
            await send({"type":"http.response.body", "body":b""})
        return checked


def volume_db(env, initialize):
    root = Path(env.get("RAILWAY_VOLUME_MOUNT_PATH", ""))
    if (not root.is_absolute() or root == root.parent or root.resolve() != root
            or not root.is_dir() or not root.is_mount()):
        raise ValueError("dedicated persistent volume required")
    private = root / "ogk"
    if initialize:
        private.mkdir(mode=0o700, exist_ok=True)
    if private.is_symlink() or not private.is_dir():
        raise ValueError("private database directory required")
    db = private / "family.db"
    check_database(db, initialize)
    return db


async def cloud_home(request: Request):
    if not safe(request):
        return Response(status_code=403, headers=HEADERS)
    return RedirectResponse("/ui/parent", status_code=303, headers=HEADERS)


def configuration(env, *, initialize=False):
    edge = Edge.parse(env)
    port = env.get("PORT", "")
    if not re.fullmatch("[1-9][0-9]{0,4}", port) or not 1024 <= int(port) <= 65535:
        raise ValueError("invalid internal port")
    keys = read_keys(env)
    ZoneInfo("Asia/Ho_Chi_Minh")
    app = database_app(volume_db(env, initialize), keys, True)
    app.add_api_route("/", cloud_home, methods=["GET", "HEAD"], include_in_schema=False)
    config = uvicorn.Config(edge.protect(app), host="0.0.0.0", port=int(port), workers=1,
                            lifespan="on", proxy_headers=False, server_header=False,
                            access_log=False, log_config=None, ws_max_size=16384,
                            ws="websockets-sansio", ws_per_message_deflate=False,
                            timeout_graceful_shutdown=10)
    config.load()
    return config


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("action", choices=("init", "check", "serve"))
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    os.umask(0o077)
    try:
        config = configuration(os.environ, initialize=args.action == "init")
        if args.action == "serve":
            uvicorn.Server(config).run()
    except (ValueError, RuntimeError, OSError, sqlite3.Error, KeyError):
        raise SystemExit("Cloud startup refused. Check edge, secrets, PORT and mounted volume.") from None


if __name__ == "__main__":
    main()
