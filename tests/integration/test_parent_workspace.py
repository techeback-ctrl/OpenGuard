"""OpenGuard Kids parent workspace, scoped synthetic HTTPS and headless Chrome."""
from contextlib import closing
from zoneinfo import ZoneInfo

import pytest

from report_browser import Browser
from server.db import connect
from shared.reporting import aggregate, from_us
from test_dashboard_browser import visit
from test_dashboard_policy import draft, path, publish, view
from test_dashboard_session import binary
from test_enrollment import SESSION, endpoint, lab as base_lab, post
from test_offline_sync import batch, event, wire
from test_report_ui import CHILD_SESSION
from test_requests import create, device, lab, payload


def test_preview_validates_scope_and_revision_without_publishing(lab, endpoint, device):
    route = "/ui" + path(device) + "/preview"
    headers = {"Origin": f"https://localhost:{endpoint[0]}", "Cookie": "session=" + SESSION,
               "X-CSRF-Token": lab[1].csrf(SESSION)}
    proposed = draft(1)
    proposed["quota"]["weekday_sec"] = 2717
    proposed["schedule"] = "01" + "1" * 334
    proposed["app_rules"][0]["action"] = "allow"
    code, data = post(endpoint, route, proposed, headers)
    assert code == 200 and data["base"] == 1
    assert data["changes"] == [
        ["Hạn mức ngày thường", "30 phút", "45 phút 17 giây"],
        ["Lịch · Thứ Hai", "00:00–24:00", "00:30–24:00"],
        ["Ứng dụng · game.exe", "Chặn", "Cho phép"],
        ["Tên miền · game.test", "Chặn", "Chặn cả miền con"],
    ]
    assert view(endpoint, device)[1]["version"] == 1
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT COUNT(*) FROM audit_entry WHERE audit_id LIKE 'policy-%'").fetchone() == (1,)
    for field, value in (("X-CSRF-Token", "bad"), ("Origin", "https://other.test")):
        assert post(endpoint, route, proposed, {**headers, field: value})[0] == 403
    other = {**headers, "Cookie": "session=" + CHILD_SESSION, "X-CSRF-Token": lab[1].csrf(CHILD_SESSION)}
    assert post(endpoint, route, proposed, other)[0] == 403
    assert post(endpoint, route, draft(0), headers)[0] == 409
    assert post(endpoint, route, {**proposed, "schedule": "1"}, headers)[0] == 400
    assert publish(lab, endpoint, device, draft(1))[0] == 201
    assert post(endpoint, route, proposed, headers)[0] == 409
    assert publish(lab, endpoint, device, proposed)[0] == 409


def test_report_combines_rankings_without_truncating_the_opposite_count():
    zone = ZoneInfo("Asia/Ho_Chi_Minh")
    day = from_us(1, zone).date().isoformat()
    rows = [{"subject": f"school{i}.test", "type": "domain_query", "ts": 1} for i in range(11) for _ in range(3)]
    rows += [{"subject": "games.test", "type": "blocked_domain", "ts": 2},
             {"subject": "games.test", "type": "domain_query", "ts": 3}]
    report = aggregate(rows, [day], zone, include_web=True)
    assert len(report["web_rows"]) == 11 and len(report["top_domains"]) == 10
    assert report["web_rows"][-1] == {"subject": "games.test", "allowed": 1, "blocked": 1, "last_seen": 3}
    assert "web_rows" not in aggregate(rows, [day], zone)


@pytest.fixture
def workspace(lab, endpoint, device, tmp_path, binary):
    origin = f"https://localhost:{endpoint[0]}"
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO child VALUES (?,?,?,?,?)",
                   ("sibling", "p1", bytes(29), lab[1].fields.seal_band("sibling", "lab"), "Asia/Ho_Chi_Minh"))
    assert create(lab, endpoint, payload(device))[0] == 200
    value = {**device, "policy_id": view(endpoint, device)[1]["policy"]["policy_id"]}
    now = lab[1].clock()
    rows = [event(value, now), event(value, now, "blocked_domain", "game.test"),
            event(value, now, "app_stop", "paint.exe", 120)]
    result = wire(endpoint, tmp_path).request("/events", device["access_token"],
                                               batch(rows, [now, now, now - 120_000_000]))
    assert result["accepted_count"] == 3
    with Browser(binary, tmp_path / "workspace", tmp_path / "certs" / "server.pem") as browser:
        browser.call("Emulation.setDeviceMetricsOverride", width=1366, height=920, deviceScaleFactor=1, mobile=False)
        visit(browser, origin + "/ui/parent", "document.querySelector('#dashboard')")
        browser.wait("document.querySelector('#today-web [data-web-row]')")
        yield browser


def test_overview_scope_and_dns_filters(workspace):
    browser = workspace
    browser.wait("document.querySelector('#queue-items').innerText.includes('Xin thêm 15 phút')")
    assert browser.value("document.querySelector('#today-apps').innerText.includes('paint.exe')")
    assert browser.value("document.querySelectorAll('#today-web [data-web-row]').length") == 2
    assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")
    for selected in (1, 0):
        browser.value(f"document.querySelector('#child-select').selectedIndex={selected};"
                      "document.querySelector('#child-select').dispatchEvent(new Event('change'))")
        if selected:
            browser.wait("document.querySelector('#workspace-title').innerText.includes('sibling')")
            assert browser.value("!document.querySelector('#today-web [data-web-row]')")
            assert browser.value("!document.querySelector('#queue-items').innerText.includes('15 phút')")
            assert browser.value("document.querySelector('[data-target=policy]').hidden")
    browser.wait("document.querySelector('#today-web [data-web-row]')")
    browser.value("document.querySelector('[data-target=web]').click()")
    browser.wait("document.querySelector('#web [data-web-row]')")
    browser.mobile()
    for key, domain in (("blocked", "game.test"), ("allowed", "school.test")):
        browser.value(f"document.querySelector('[data-web-filter={key}]').click()")
        assert browser.value("document.querySelectorAll('[data-web-row]:not([hidden])').length") == 1
        assert browser.value("document.querySelector('[data-web-row]:not([hidden]) bdi').textContent") == domain
    browser.value("document.querySelector('[data-section=apps]').click()")
    assert browser.value("document.querySelector('#web').hidden && document.querySelector('#apps').offsetHeight > 0")
    assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")


def test_schedule_review_cancel_publish_and_history(workspace, endpoint, device):
    browser = workspace
    browser.mobile()
    browser.value("document.querySelector('[data-target=schedule]').click()")
    browser.wait("document.querySelectorAll('[data-slot]').length === 336")
    assert browser.value("!document.querySelector('#schedule-panel').hidden")
    browser.value("document.querySelector('#range-start').value='37';document.querySelector('#range-end').value='15';"
                  "document.querySelector('[data-set-range=limit]').click()")
    assert browser.value("document.querySelector('#range-feedback').innerText.includes('phải sau')")
    browser.value("document.querySelector('#range-end').value='48';document.querySelector('[data-set-range=limit]').click()")
    assert browser.value("document.querySelectorAll('[data-slot]:not(:checked)').length") == 11
    browser.value("document.querySelector('#preview-policy').click()")
    browser.wait("document.querySelector('#policy-review').open")
    assert browser.value("document.querySelector('#draft-diff').innerText.includes('00:00–18:30')")
    browser.value("document.querySelector('#cancel-review').click()")
    assert view(endpoint, device)[1]["version"] == 1
    browser.publish_reviewed()
    browser.wait("document.querySelector('#policy-status').dataset.version === '2'")
    assert view(endpoint, device)[1]["policy"]["schedule"] == "1" * 37 + "0" * 11 + "1" * 288
    browser.value("document.querySelector('[href$=\"/history/1\"]').click()")
    browser.wait("document.querySelector('[data-policy-versions]')")
    assert browser.value("document.querySelector('#v2').innerText.includes('00:00–18:30')")
    browser.value("document.querySelector('[href=\"#v1\"]').click()")
    assert browser.value("!document.querySelector('#v1').hidden && document.querySelector('#v2').hidden")
    assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")
