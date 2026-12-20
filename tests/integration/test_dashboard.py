"""Parent dashboard over real HTTPS and SQLite, with synthetic accounts."""
import json
from contextlib import closing

import pytest

from server.db import connect
from server.device_auth import digest
from test_enrollment import lab, endpoint, enrolled, SESSION, issue, enroll
from test_report_ui import read_page, CHILD_SESSION


def snapshot(endpoint, session=SESSION):
    code, headers, body = read_page(endpoint,"/parent/dashboard",session)
    assert headers["cache-control"]=="no-store"
    return code,json.loads(body)


def test_owned_device_dashboard(lab,endpoint):
    first = enrolled(lab,endpoint)
    with closing(connect(lab[0])) as db:
        # Enrollment-only schema has no child web feature. A legacy child
        # session still must never confer parent access.
        db.execute("INSERT INTO session VALUES (?,NULL,?,?,NULL)",
                   (digest(CHILD_SESSION),first["child_id"],lab[1].clock()+10**12))
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("other-parent"),"p2",lab[1].clock()+10**12))
    code,pair = issue(lab,endpoint,"p2-child",session="other-parent")
    assert code==200
    code,second = enroll(endpoint,pair["pairing_code"])
    assert code==200
    code,model = snapshot(endpoint)
    assert code==200 and [c["child_id"] for c in model["children"]]==["p1-child"]
    assert model["children"][0]["devices"][0]=={
        "device_id":first["device_id"],"presence":"offline","last_seen":None,
        "published_version":0}
    code,headers,page = read_page(endpoint,"/ui/parent")
    assert code==200 and first["device_id"] in page and second["device_id"] not in page
    assert "frame-ancestors 'none'" in headers["content-security-policy"]
    assert "p2-child" not in page and first["access_token"] not in page
    assert SESSION not in page and "data-pair-child" in page
    assert "Chưa nhận được tín hiệu từ thiết bị" in page
    for unauthorized in ("unknown","admin-session",CHILD_SESSION):
        assert snapshot(endpoint,unauthorized)[0]==403
        assert read_page(endpoint,"/ui/parent",unauthorized)[0]==403


def test_presence_is_actual_heartbeat_not_policy_ack(lab,endpoint):
    device = enrolled(lab,endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET last_seen=? WHERE device_id=?",
                   (lab[1].clock(),device["device_id"]))
    row = snapshot(endpoint)[1]["children"][0]["devices"][0]
    assert row["presence"]=="online" and row["published_version"]==0
    assert "quota_remaining" not in row and "applied_version" not in row
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET status='revoked' WHERE device_id=?",(device["device_id"],))
    assert snapshot(endpoint)[1]["children"][0]["devices"][0]["presence"]=="revoked"


def test_dashboard_revoked_session_and_assets(lab,endpoint):
    assert snapshot(endpoint)[0]==200
    for asset in ("dashboard.css","dashboard.js"):
        code,headers,value = read_page(endpoint,"/ui/dashboard-assets/"+asset)
        assert code==200 and headers["cache-control"]=="no-store"
        assert "localStorage" not in value and "sessionStorage" not in value
    assert read_page(endpoint,"/ui/dashboard-assets/unknown.js")[0]==404
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET revoked_at=0 WHERE session_id_digest=?",(digest(SESSION),))
    assert snapshot(endpoint)[0]==403


def test_pairing_initial_markup_is_fail_closed(lab,endpoint):
    from html.parser import HTMLParser

    class Buttons(HTMLParser):
        def __init__(self):
            super().__init__()
            self.root,self.pair,self.submit = None,[],None

        def handle_starttag(self,tag,attrs):
            values=dict(attrs)
            if values.get("id")=="dashboard":
                self.root=values
            if tag=="button" and "data-pair-child" in values:
                self.pair.append(values)
            if tag=="button" and values.get("id")=="pair-submit":
                self.submit=values

    code,_,page=read_page(endpoint,"/ui/parent")
    assert code==200
    parsed=Buttons()
    parsed.feed(page)
    assert parsed.root["data-pair-ready"]=="false"
    assert parsed.pair and all("disabled" in b for b in parsed.pair)
    assert "disabled" in parsed.submit
