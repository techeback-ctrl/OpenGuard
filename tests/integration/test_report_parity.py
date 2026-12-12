"""Q5-G/H. Compare the selected Windows device with the Agent and family totals."""
from contextlib import closing
import json
from urllib.parse import urlencode

import pytest

from agent.sync.report_source import ChildReportSource
from server.app import create_app
from server.db import connect
from server.device_auth import digest
from shared.events import DAY_US
from test_dashboard_policy import SIGN, STORAGE
from test_enrollment import lab as base_lab, guarded_endpoint as endpoint, SESSION, enrolled
from test_offline_sync import event, batch, wire, queue, counts, publish_initial, SERVER_KEY
from test_report_ui import (CHILD_SESSION, child_session, parent_path, parent_api,
                            metric, read_page, form_values)


@pytest.fixture
def lab(base_lab):
    path, svc, _ = base_lab
    app = create_app(db_path=path, enrollment_key=svc.key, consent_cipher=svc.cipher,
                     policy_keys=lambda _: SIGN, policy_storage_key=STORAGE,
                     command_storage_key=b"m"*32, event_storage_key=SERVER_KEY,
                     event_domains=("school.test", "museum.test"))
    with closing(connect(path)) as db:
        db.execute("UPDATE child SET timezone='Asia/Ho_Chi_Minh'")
        db.execute("INSERT INTO child SELECT 'sibling',parent_id,display_alias,age_band,timezone "
                   "FROM child WHERE id='p1-child'")
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("second-parent"), "p2", svc.clock()+DAY_US))
    return path, svc, app


def device_url(device, period="day"):
    return f'/ui/parent/{device["child_id"]}/devices/{device["device_id"]}/reports/{period}'


def activity(transport, device, now, app, seconds, domain, queries):
    rows = [event(device, now, "app_stop", app, seconds)]
    rows += [event(device, now, "domain_query", domain) for _ in range(queries)]
    rows += [event(device, now, "blocked_app", app), event(device, now, "blocked_domain", domain)]
    starts = [now-seconds*1_000_000] + [now]*(len(rows)-1)
    result = transport.request("/events", device["access_token"], batch(rows, starts))
    assert result["accepted_count"] == len(rows)


@pytest.fixture
def family(lab, endpoint, tmp_path):
    first, second = [publish_initial(lab, enrolled(lab, endpoint)) for _ in range(2)]
    child_session(lab, first)
    now = lab[1].clock()
    lab[2].state.child_web.events.clock = lambda: now
    transport = wire(endpoint, tmp_path)
    activity(transport, first, now, "paint.exe", 90, "school.test", 2)
    activity(transport, second, now, "notes.exe", 45, "museum.test", 1)
    return first, second, transport


def assert_metrics(body, seconds, dns, blocks):
    assert metric(body, "app-duration", seconds)
    assert metric(body, "dns-count", dns)
    assert metric(body, "blocked-app-count", blocks)
    assert metric(body, "blocked-domain-count", blocks)


@pytest.mark.parametrize("period", ["day", "week"])
@pytest.mark.parametrize("which,app,domain,seconds,dns", [
    (0, "paint.exe", "school.test", 90, 2),
    (1, "notes.exe", "museum.test", 45, 1),
])
def test_parent_view_matches_selected_agent(family, endpoint, tmp_path, period, which, app, domain, seconds, dns):
    device, other, transport = family[which], family[1-which], family[2]
    code, headers, page = read_page(endpoint, device_url(device, period))
    assert code == 200 and headers["cache-control"] == "no-store"
    assert headers["referrer-policy"] == "no-referrer" and headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in headers["content-security-policy"]
    assert_metrics(page, seconds, dns, 1)
    assert app in page and domain in page and "Asia/Ho_Chi_Minh" in page
    assert "Truy vấn DNS" in page and "Báo cáo thiết bị" in page
    assert device["device_id"] in page and other["device_id"] not in page
    assert ("paint.exe" if which else "notes.exe") not in page
    assert ("school.test" if which else "museum.test") not in page
    assert all(device_url(device, p) in page for p in ("day", "week"))
    assert parent_path(device, period) in page
    for item in ("delete-form", "deletion-receipt", "csrf", "Xóa dữ liệu", device["access_token"], SESSION):
        assert item not in page
    source = ChildReportSource(transport, lambda: device["access_token"], queue(tmp_path, device))
    snapshot = source.read(period)
    assert snapshot["status"] == "online" and snapshot["local_pending"] == 0
    data = snapshot["report"]
    scoped = json.loads(read_page(endpoint, parent_api(device, period)+"/"+device["device_id"])[2])
    assert {key: scoped[key] for key in data} == data
    assert data["top_apps"] == [{"subject": app, "duration_sec": seconds}]
    assert data["top_domains"] == [{"subject": domain, "query_count": dns}]
    assert data["days"][-1]["blocked_count"] == 2


@pytest.mark.parametrize("period", ["day", "week"])
def test_total_sums_concurrent_device_time_and_preserves_child_parity(family, endpoint, period):
    first, second, _ = family
    dash = read_page(endpoint, "/ui/parent")[2]
    paths = (device_url(first), device_url(second))
    assert all(path in dash for path in paths)
    assert dash.count("Báo cáo máy này") == 2
    parent = read_page(endpoint, parent_path(first, period))[2]
    child = read_page(endpoint, "/ui/child/reports/"+period, CHILD_SESSION)[2]
    for page in (parent, child):
        assert_metrics(page, 135, 3, 2)
        assert "Tất cả thiết bị" in page and "cùng lúc" in page
        assert "paint.exe" in page and "notes.exe" in page
    assert "delete-form" in parent and "delete-form" not in child
    assert first["device_id"] not in child and second["device_id"] not in child


def test_wrong_session_profile_or_period_never_reveals_device_activity(family, endpoint, lab):
    device = family[0]
    path = device_url(device)
    cases = [(path, who, 403) for who in ("second-parent", "admin-session", CHILD_SESSION, "unknown", "")]
    for child in ("sibling", "p2-child"):
        cases.append((device_url(dict(device, child_id=child)), SESSION, 403))
    cases.extend([(device_url(dict(device, device_id="unknown")), SESSION, 403),
                  (path+"?period=week", SESSION, 403), (device_url(device, "month"), SESSION, 400),
                  (device_url(dict(device, device_id="invalid%20id")), SESSION, 400)])
    for url, session, expected in cases:
        code, headers, body = read_page(endpoint, url, session)
        assert code == expected and headers["cache-control"] == "no-store"
        assert "paint.exe" not in body and device["device_id"] not in body
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET revoked_at=? WHERE session_id_digest=?", (lab[1].clock(), digest(SESSION)))
    assert read_page(endpoint, path)[0] == 403


def test_deletion_is_profile_only_and_device_view_never_reads_its_receipt(family, endpoint, lab, monkeypatch):
    from server import report_details

    device, other, _ = family
    lab[2].state.child_web.events.clock = lab[1].clock
    parent, path = parent_path(device), device_url(device)
    form = form_values(read_page(endpoint, parent)[2])
    payload = urlencode({**form, "confirmation": "yes"})
    assert read_page(endpoint, path+"/delete", payload=payload)[0] in (404, 405)
    assert counts(lab)[0] == 9
    assert read_page(endpoint, parent+"/delete", payload=payload)[0] == 303
    aggregate = read_page(endpoint, parent)[2]
    assert other["device_id"] in aggregate and 'id="deletion-receipt"' in aggregate
    calls = []
    monkeypatch.setattr(report_details, "latest_deletion", lambda *args: calls.append(True))
    code, _, body = read_page(endpoint, path)
    assert code == 200 and not calls
    assert_metrics(body, 0, 0, 0)
    assert all(x not in body for x in ("delete-form", "deletion-receipt", other["device_id"], "paint.exe"))


def test_unrelated_ciphertext_is_never_decrypted(family, endpoint, lab):
    first, second, _ = family
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE activity_event SET subject=? WHERE type='app_stop' AND device_id=?",
                   (bytes(40), second["device_id"]))
    code, _, body = read_page(endpoint, device_url(first))
    assert code == 200 and "paint.exe" in body
    assert read_page(endpoint, device_url(second))[0] == 503
    assert read_page(endpoint, parent_path(first))[0] == 503


def test_readable_labels_and_device_expiry_are_scoped(family, endpoint):
    first, second, transport = family
    now = transport.request("/events/state", second["access_token"])["server_time_utc"]
    old = event(second, now-89*DAY_US, "domain_query", "museum.test")
    transport.request("/events", second["access_token"], batch([old]))
    for device, expected, days in ((first, "1 phút 30 giây", 90), (second, "45 giây", 1)):
        code, _, page = read_page(endpoint, device_url(device))
        assert code == 200 and f'data-seconds="{days*86400}"' in page
        assert f'>{expected}</strong>' in page
        assert "blocked_app" not in page and "blocked_domain" not in page
    child = read_page(endpoint, "/ui/child/reports/day", CHILD_SESSION)[2]
    assert "Dữ liệu chưa gửi" in child and ">2 phút 15 giây</strong>" in child
    assert 'data-seconds="86400"' in child


def test_parent_without_reporting_configuration_has_no_device_link(base_lab, tmp_path):
    from tls_fixture import tls_endpoint
    from tools.lab_tls import generate

    with tls_endpoint(base_lab[2], generate(tmp_path / "certs")) as origin:
        device = enrolled(base_lab, origin)
        code, _, page = read_page(origin, "/ui/parent")
        assert code == 200 and device["device_id"] in page
        assert "Báo cáo máy này" not in page and "/reports/day" not in page
        assert read_page(origin, device_url(device))[0] == 404
