"""Opt-in NT6 publishing surface with a dedicated operator credential."""
from contextlib import closing
import hmac
import re
import sqlite3

from fastapi import Request
from fastapi.responses import HTMLResponse
from starlette.concurrency import run_in_threadpool

from server.db import connect
from server.device_api import bearer, read_object
from server.enrollment_api import reply
from server.nt6_catalog import CatalogConflict, latest_catalog, publish_catalog
from server.report_ui import HEADERS, safe
from server.report_views import ROOT
from shared.nt6 import REVIEWED_HOSTS


def valid_operator_token(value):
    return (isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value)
            is not None and value != "0" * 64)


def register_nt6_admin(app, policies, token):
    if not valid_operator_token(token):
        raise ValueError("explicit NT6 operator credential required")

    def authorized(request):
        value = bearer(request)
        return safe(request) and value is not None and hmac.compare_digest(value, token)

    @app.get("/ui/operator/nt6")
    def page(request: Request):
        if not safe(request):
            return reply(status=403)
        return HTMLResponse((ROOT / "templates" / "nt6_admin.html").read_text(encoding="utf-8"),
                            headers=HEADERS)

    @app.get("/operator/nt6")
    def read(request: Request):
        if not authorized(request):
            return reply(status=403)
        try:
            with closing(connect(policies.path)) as db:
                return reply({"catalog": latest_catalog(db), "reviewed_hosts": REVIEWED_HOSTS})
        except (sqlite3.Error, ValueError):
            return reply(status=503)

    @app.post("/operator/nt6")
    async def write(request: Request):
        if not authorized(request):
            return reply(status=403)
        draft = await read_object(request)
        if not isinstance(draft, dict) or set(draft) != {"expected_version", "hosts"}:
            return reply(status=400)
        try:
            revision, updated = await run_in_threadpool(
                publish_catalog, policies, draft["expected_version"], draft["hosts"])
        except CatalogConflict:
            return reply(status=409)
        except ValueError:
            return reply(status=400)
        except (sqlite3.Error, RuntimeError):
            return reply(status=503)
        return reply({"version": revision, "device_policies_updated": updated}, 201)
