"""Actual HTTPS report pages, scoped API parity and deletion UI workflow."""
import http.client
import json
import re
from contextlib import closing
from urllib.parse import urlencode

import pytest

from agent.sync.event_sync import EventSync
from agent.sync.report_source import ChildReportSource
from agent.tray.reports import report_text
from server.db import connect
from server.device_auth import digest
from shared.events import DAY_US, RETENTION_US
from test_enrollment import lab as base_lab, endpoint, SESSION
from test_offline_sync import lab, device, earlier_device, event, batch, wire, queue, counts

CHILD_SESSION = "synthetic-child-view"


def read_page(endpoint, path, session=SESSION, payload=None):
    port, ctx = endpoint
    conn = http.client.HTTPSConnection("localhost", port, context=ctx, timeout=5)
    headers = {"Cookie":"session="+session}
    if payload is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    try:
        conn.request("GET" if payload is None else "POST",path,payload,headers)
        response = conn.getresponse()
        return response.status, dict(response.getheaders()), response.read().decode()
    finally:
        conn.close()


def parent_path(device, period="day"):
    return "/ui/parent/"+device["child_id"]+"/reports/"+period


def parent_api(device, period="day"):
    return "/children/"+device["child_id"]+"/reports/"+period


def child_session(lab, device):
    with closing(connect(lab[0])) as db:
        hashed=digest(CHILD_SESSION)
        parent=db.execute("SELECT parent_id FROM child WHERE id=?",(device["child_id"],)).fetchone()[0]
        db.execute("DELETE FROM session WHERE session_id_digest=?",(hashed,))
        db.execute("INSERT INTO session VALUES (?,NULL,?,?,NULL)",
                   (hashed,device["child_id"],lab[1].clock()+DAY_US))
        db.execute("INSERT INTO child_web_binding VALUES (?,?,?,?)",
                   (hashed,device["device_id"],device["child_id"],parent))


def seed(lab, endpoint, device, tmp_path):
    transport = wire(endpoint,tmp_path)
    now = lab[1].clock()
    rows = [event(device,now-180_000_000,"app_stop","notepad.exe",120),
            event(device,now-90_000_000,"app_stop","notepad.exe",60),
            event(device,now,"domain_query","school.test"),
            event(device,now,"domain_query","school.test"),
            event(device,now,"blocked_app","game.exe"),
            event(device,now,"blocked_domain","school.test")]
    starts = [rows[0]["ts"]-120_000_000,rows[1]["ts"]-60_000_000]+[now]*4
    assert transport.request("/events",device["access_token"],batch(rows,starts))["accepted_count"]==6
    older = event(device,now-89*DAY_US,"domain_query","school.test")
    transport.request("/events",device["access_token"],batch([older]))
    child_session(lab,device)
    return transport,older["ts"]+RETENTION_US


def form_values(page):
    return {name:re.search('name="'+name+'" value="([^"]+)"',page).group(1)
            for name in ("csrf","idempotency_key","expected_generation")}


def metric(body, name, number):
    return 'id="'+name+'" data-value="'+str(number)+'"' in body


def test_parent_report_page(lab, endpoint, device, tmp_path):
    seed(lab,endpoint,device,tmp_path)
    code,headers,body = read_page(endpoint,parent_path(device))
    assert code==200 and headers["cache-control"]=="no-store"
    assert "frame-ancestors 'none'" in headers["content-security-policy"]
    assert headers["referrer-policy"]=="no-referrer"
    assert "OpenGuard Kids" in body and metric(body,"app-duration",180)
    assert metric(body,"dns-count",2) and metric(body,"blocked-app-count",1)
    assert metric(body,"blocked-domain-count",1)
    assert "notepad.exe" in body and "school.test" in body and "game.exe" in body
    assert 'data-web-row data-allowed="2" data-blocked="1"' in body
    assert 'id="expiry"' in body and 'id="countdown"' in body
    assert 'name="confirmation"' in body and 'required' in body
    assert device["access_token"] not in body and SESSION not in body
    for filename in ("reports.css","reports.js"):
        code,headers,asset = read_page(endpoint,"/ui/assets/"+filename)
        assert code==200 and headers["cache-control"]=="no-store"
        assert "localStorage" not in asset and "sessionStorage" not in asset
        assert "https://" not in asset


@pytest.mark.parametrize("period",["day","week"])
def test_parent_child_and_device_api_parity(lab, endpoint, device, tmp_path, period):
    transport,expiry = seed(lab,endpoint,device,tmp_path)
    parent = json.loads(read_page(endpoint,parent_api(device,period))[2])
    child = json.loads(read_page(endpoint,"/child/reports/"+period,CHILD_SESSION)[2])
    paired = transport.request("/events/report/"+period,device["access_token"])
    keys = ("app_duration_sec","domain_query_count","blocked_app_count","blocked_domain_count",
            "top_apps","top_domains","blocked_apps","blocked_domains","days","next_expiry_utc")
    assert all(parent[k]==child[k]==paired[k] for k in keys)
    assert parent["app_duration_sec"]==180 and parent["domain_query_count"]==2
    assert parent["top_apps"]==[{"subject":"notepad.exe","duration_sec":180}]
    assert parent["top_domains"]==[{"subject":"school.test","query_count":2}]
    assert parent["next_expiry_utc"]==expiry and 86300<=parent["remaining_seconds"]<=86400
    assert "deletion" not in child and "deletion" not in paired
    page = read_page(endpoint,"/ui/child/reports/"+period,CHILD_SESSION)[2]
    assert metric(page,"app-duration",180) and metric(page,"dns-count",2)
    assert 'id="delete-form"' not in page and 'name="csrf"' not in page


def test_report_scope_and_child_read_only(lab, endpoint, device):
    child_session(lab,device)
    parent = parent_path(device)
    assert read_page(endpoint,parent,"unknown")[0]==403
    assert read_page(endpoint,parent,"admin-session")[0]==403
    assert read_page(endpoint,parent,CHILD_SESSION)[0]==403
    assert read_page(endpoint,"/ui/parent/p2-child/reports/day")[0]==403
    assert read_page(endpoint,"/ui/child/reports/day",SESSION)[0]==403
    assert read_page(endpoint,parent_api(device)+"/unknown-device")[0]==403
    assert read_page(endpoint,parent_api(device,"all"))[0]==400
    values = form_values(read_page(endpoint,parent)[2])
    payload = urlencode({**values,"confirmation":"yes"})
    assert read_page(endpoint,parent+"/delete",CHILD_SESSION,payload)[0]==403
    assert read_page(endpoint,parent+"/delete",SESSION,urlencode(values))[0]==400
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET revoked_at=? WHERE session_id_digest=?",
                   (lab[1].clock(),digest(CHILD_SESSION)))
    assert read_page(endpoint,"/ui/child/reports/day",CHILD_SESSION)[0]==403


def test_deletion_ui_pending_then_confirmed(lab, endpoint, device, tmp_path):
    transport,_ = seed(lab,endpoint,device,tmp_path)
    parent = parent_path(device)
    form = form_values(read_page(endpoint,parent)[2])
    payload = urlencode({**form,"confirmation":"yes"})
    assert read_page(endpoint,parent+"/delete",SESSION,payload)[0]==303
    assert read_page(endpoint,parent+"/delete",SESSION,payload)[0]==303
    body = read_page(endpoint,parent)[2]
    assert 'data-status="agent_pending"' in body and "Chờ thiết bị xác nhận" in body
    assert metric(body,"app-duration",0) and "notepad.exe" not in body
    assert device["device_id"] in body and counts(lab)==(0,0,0)
    child = read_page(endpoint,"/ui/child/reports/day",CHILD_SESSION)[2]
    assert metric(child,"dns-count",0) and "school.test" not in child
    outbox = queue(tmp_path,device)
    assert EventSync(transport,outbox).tick(device["access_token"])=="empty"
    body = read_page(endpoint,parent)[2]
    assert 'data-status="confirmed"' in body and "Chờ thiết bị xác nhận" not in body
    assert json.loads(read_page(endpoint,parent_api(device))[2])["generation"]==1


def test_child_tray_live_source_and_offline_clear(lab,endpoint,device,tmp_path):
    transport,_ = seed(lab,endpoint,device,tmp_path)
    source = ChildReportSource(transport,lambda:device["access_token"],queue(tmp_path,device))
    first = source.read("day")
    assert first["status"]=="online" and first["local_pending"]==0
    assert "notepad.exe" in report_text(first) and "school.test" in report_text(first)

    class Offline:
        def request(self,*args,**kwargs):
            raise OSError("synthetic loss")

    source.transport = Offline()
    offline = source.read("day")
    assert offline["status"]=="offline" and offline["report"] is None
    assert offline["last_success"]==first["last_success"]
    assert "notepad.exe" not in report_text(offline)
    assert device["access_token"] not in report_text(first)


def test_corrupt_encrypted_activity_does_not_render(lab,endpoint,device,tmp_path):
    seed(lab,endpoint,device,tmp_path)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE activity_event SET subject=? WHERE type='app_stop'",(bytes(40),))
    code,_,body = read_page(endpoint,parent_path(device))
    assert code==503 and "notepad.exe" not in body and "school.test" not in body

def test_parent_index_only_lists_owned_children(lab,endpoint,device):
    child_session(lab,device)
    code,headers,body = read_page(endpoint,"/ui/parent/reports")
    assert code==200 and headers["cache-control"]=="no-store"
    assert parent_path(device) in body
    assert "p2-child" not in body and "admin-child" not in body
    assert read_page(endpoint,"/ui/parent/reports",CHILD_SESSION)[0]==403
    assert read_page(endpoint,"/ui/parent/reports","admin-session")[0]==403


def test_expired_rows_filtered_before_scheduler_runs(lab,endpoint,earlier_device,tmp_path):
    from server.events import Events
    from test_offline_sync import SERVER_KEY, DOMAINS

    device = earlier_device
    transport,_ = seed(lab,endpoint,device,tmp_path)
    now = lab[1].clock()
    events = Events(lab[0],SERVER_KEY,DOMAINS,lambda:now-2_000_000,consent=lab[1].has_consent)
    expired = event(device,now-RETENTION_US-1_000_000,"blocked_app","expired.exe")
    assert events.ingest(device["access_token"],batch([expired]))[0]==200
    assert counts(lab)[0]==8
    parent = read_page(endpoint,parent_path(device))[2]
    child = read_page(endpoint,"/ui/child/reports/day",CHILD_SESSION)[2]
    assert "expired.exe" not in parent and "expired.exe" not in child
    assert metric(parent,"blocked-app-count",1) and metric(child,"blocked-app-count",1)
    report = transport.request("/events/report/day",device["access_token"])
    assert report["blocked_apps"]==[{"subject":"game.exe","blocked_count":1}]

