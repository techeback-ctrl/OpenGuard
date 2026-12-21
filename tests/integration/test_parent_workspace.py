"""OpenGuard Kids parent workspace, scoped synthetic HTTPS and headless Chrome."""
from contextlib import closing
from zoneinfo import ZoneInfo

import pytest

from report_browser import Browser, wait_until
from server.db import connect
from shared.commands import local_day
from shared.reporting import aggregate, from_us
from test_dashboard_browser import visit
from test_dashboard_policy import draft, path, publish, view
from test_dashboard_session import binary
from test_enrollment import SESSION, endpoint, issue, lab as base_lab, post
from test_heartbeat import heartbeat, payload as heartbeat_packet
from test_offline_sync import batch, event, wire
from test_report_ui import CHILD_SESSION, read_page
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


def test_filtered_web_table_recent_pages_and_separate_top_ten(lab, endpoint, device, tmp_path, binary):
    value = {**device, "policy_id":view(endpoint, device)[1]["policy"]["policy_id"]}
    now = lab[1].clock()
    rows = [event(value, now - 30 + i, "domain_query", f"class{i:02}.org") for i in range(23)]
    rows.extend(event(value, now, "blocked_domain", "class10.org") for _ in range(3))
    result = wire(endpoint, tmp_path).request("/events", device["access_token"], batch(rows))
    assert result["accepted_count"] == 26
    url = f"https://localhost:{endpoint[0]}/ui/parent/{device['child_id']}/reports/day"
    with Browser(binary, tmp_path/"ranking", tmp_path/"certs"/"server.pem") as browser:
        browser.visit(url, SESSION)
        visible = "Array.from(document.querySelectorAll('[data-web-row]:not([hidden]) bdi'), e=>e.textContent)"
        browser.value("window.choose = v => {const s=document.querySelector('[data-web-sort]');"
                      "s.value=v;s.dispatchEvent(new Event('change',{bubbles:true}))}")
        assert len(browser.value(visible)) == 20
        assert browser.value(visible)[:2] == ["class10.org", "class22.org"]
        browser.value("document.querySelector('[data-web-next]').click()")
        assert browser.value(visible) == ["class02.org", "class01.org", "class00.org"]
        browser.value("choose('oldest')")
        assert browser.value(visible)[0] == "class00.org"
        browser.value("choose('fewest')")
        assert "class10.org" not in browser.value(visible)
        browser.value("choose('most')")
        assert browser.value(visible)[0] == "class10.org"
        browser.value("document.querySelector('[data-web-filter=allowed]').click()")
        assert len(browser.value(visible)) == 20
        browser.value("document.querySelector('[data-web-top]').click()")
        assert browser.value(visible) == [f"class{i:02}.org" for i in range(10)]
        browser.value("document.querySelector('[data-web-filter=blocked]').click()")
        assert browser.value(visible) == ["class10.org"]
        browser.value("document.querySelector('[data-web-top]').click()")
        browser.value("document.querySelector('[data-web-filter=all]').click()")
        assert len(browser.value(visible)) == 20 and browser.value(visible)[0] == "class10.org"



def test_report_combines_rankings_without_truncating_the_opposite_count():
    zone = ZoneInfo("Asia/Ho_Chi_Minh")
    day = from_us(1, zone).date().isoformat()
    rows = [{"subject": f"school{i}.test", "type": "domain_query", "ts": 1} for i in range(11) for _ in range(3)]
    rows += [{"subject": "games.test", "type": "blocked_domain", "ts": 2},
             {"subject": "games.test", "type": "domain_query", "ts": 3}]
    report = aggregate(rows, [day], zone, include_web=True)
    assert len(report["web_rows"]) == 12 and len(report["top_domains"]) == 10
    assert report["web_rows"][0] == {"subject": "games.test", "allowed": 1, "blocked": 1, "last_seen": 3}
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
        browser.expand_family_devices()
        browser.value("document.querySelector('[data-family-open]').click()")
        browser.wait("document.querySelector('#today-web [data-web-row]')")
        yield browser


def test_dashboard_keeps_navigation_and_device_balance(lab, endpoint, device):
    packet = heartbeat_packet(device, policy_version=1, quota_period=local_day(lab[1].clock()), remaining_sec=179)
    assert heartbeat(endpoint, device, packet)[0] == 200
    code, _, page = read_page(endpoint, "/ui/parent")
    assert code == 200
    assert 'data-work-link="overview" aria-current="page"' in page
    assert 'data-device-balance>00:02:59' in page
    assert all(f'data-route="{name}"' in page for name in ("policy", "commands", "reports", "profile-report", "audit"))
    assert "data-selected" in page and "data-open-child" in page


def test_selected_balance_follows_device_and_refresh(lab, endpoint, device, tmp_path, binary):
    code, pairing = issue(lab, endpoint)
    assert code == 200
    code, other = post(endpoint, "/enroll", {"pairing_code": pairing["pairing_code"], "device_fingerprint": "b"*64})
    assert code == 200 and other["child_id"] == device["child_id"]
    assert publish(lab, endpoint, other, draft())[0] == 201
    today = local_day(lab[1].clock())
    for target, seconds, status in ((device, 179, "idle"), (other, 0, "online")):
        packet = heartbeat_packet(target, policy_version=1, quota_period=today, remaining_sec=seconds, status=status)
        assert heartbeat(endpoint, target, packet)[0] == 200
    with Browser(binary, tmp_path / "device-balance", tmp_path / "certs" / "server.pem") as browser:
        browser.mobile()
        visit(browser, f"https://localhost:{endpoint[0]}/ui/parent", "document.querySelector('[data-device]')")
        browser.expand_family_devices()
        browser.value("document.querySelector('[data-family-open]').click()")
        browser.wait("document.querySelector('#device-select').length === 2")
        balance = "document.querySelector('#selected-quota').innerText"
        for target, expected in ((device, "00:02:59"), (other, "00:00:00")):
            browser.value(f"document.querySelector('#device-select').value='{target['device_id']}';"
                          "document.querySelector('#device-select').dispatchEvent(new Event('change'))")
            assert expected in browser.value(balance)
            assert ("Tạm dừng" in browser.value(balance)) == (target is device)
            assert target["device_id"] in browser.value("document.querySelector('[data-target=history]').href")
        legacy = heartbeat_packet(other, policy_version=1, quota_period=today)
        assert heartbeat(endpoint, other, legacy)[0] == 200
        wait_until(lambda: "Chờ thiết bị xác nhận" in browser.value(balance), timeout=23)
        assert "00:00:00" not in browser.value(balance)
        assert browser.value("document.querySelector('#device-select').value") == other["device_id"]
        assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")


def test_overview_scope_and_dns_filters(workspace):
    browser = workspace
    browser.wait("document.querySelector('#queue-items').innerText.includes('Xin thêm giờ')")
    assert "15 phút" not in browser.value("document.querySelector('#queue-items').innerText")
    assert "15 phút" in browser.value("document.querySelector('[data-target=bonus]').innerText")
    assert browser.value("document.querySelector('#today-apps').innerText.includes('paint.exe')")
    assert browser.value("document.querySelectorAll('#today-web [data-web-row]').length") == 2
    assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")
    for selected in (1, 0):
        browser.value(f"document.querySelector('#child-select').selectedIndex={selected};"
                      "document.querySelector('#child-select').dispatchEvent(new Event('change'))")
        if selected:
            browser.wait("document.querySelector('#workspace-title').innerText.includes('sibling')")
            assert browser.value("!document.querySelector('#today-web [data-web-row]')")
            assert browser.value("!document.querySelector('#queue-items').innerText.includes('Xin thêm giờ')")
            assert browser.value("document.querySelector('#selected-quota').hidden")
            assert browser.value("document.querySelector('[data-target=policy]').hidden")
    browser.wait("document.querySelector('#today-web [data-web-row]')")
    browser.value("document.querySelector('[data-target=web]').click()")
    browser.wait("document.readyState === 'complete' && document.querySelector('#web [data-web-row]')")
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

@pytest.mark.parametrize("role,width", [("parent", 1280), ("child", 390)])
def test_web_latest_includes_single_visits_below_ranking(lab, endpoint, device, tmp_path, binary, role, width):
    from test_report_ui import child_session, parent_path

    child_session(lab, device)
    value = {**device, "policy_id": view(endpoint, device)[1]["policy"]["policy_id"]}
    now = lab[1].clock()
    rows = [event(value, now - 100 + i, "domain_query", f"school{i:02}.org")
            for i in range(12) for _ in range(2)]
    rows.extend([event(value, now, "domain_query", "youtube.com"),
                 event(value, now - 1, "domain_query", "facebook.com")])
    result = wire(endpoint, tmp_path).request("/events", device["access_token"], batch(rows))
    assert result["accepted_count"] == len(rows)
    path, session = ((parent_path(device), SESSION) if role == "parent"
                     else ("/ui/child/reports/week", CHILD_SESSION))
    with Browser(binary, tmp_path/"recent", tmp_path/"certs"/"server.pem") as browser:
        browser.call("Emulation.setDeviceMetricsOverride", width=width, height=844,
                     deviceScaleFactor=1, mobile=width < 600)
        browser.visit(f"https://localhost:{endpoint[0]}" + path, session)
        visible = "Array.from(document.querySelectorAll('[data-web-row]:not([hidden]) bdi'), e=>e.textContent)"
        browser.wait("document.querySelector('[data-web-sort]')")
        assert browser.value(visible)[:2] == ["youtube.com", "facebook.com"]
        assert len(browser.value(visible)) == 14
        assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")
        browser.value("document.querySelector('[data-web-top]').click()")
        assert browser.value(visible) == [f"school{i:02}.org" for i in range(10)]
        browser.value("document.querySelector('[data-web-top]').click()")
        assert browser.value(visible)[:2] == ["youtube.com", "facebook.com"]
