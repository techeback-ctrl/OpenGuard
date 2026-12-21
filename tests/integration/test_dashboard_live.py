"""Browser regression for background heartbeat and request notifications."""
import json
import os
from contextlib import closing

import pytest

from report_browser import Browser, find_browser, wait_until
from server.db import connect
from server.device_auth import digest
from server.request_notices import NOTICE_LIMIT
from test_dashboard_browser import visit
from test_enrollment import SESSION, guarded_endpoint as endpoint, lab as base_lab, post
from test_parent_auth import request
from test_report_ui import CHILD_SESSION
from test_requests import create, device, lab, payload


@pytest.fixture
def dashboard(lab, device, endpoint, tmp_path):
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for live dashboard")
        pytest.skip("Chromium not installed")
    origin = f"https://localhost:{endpoint[0]}"
    route = origin + "/ui/parent"
    with Browser(binary, tmp_path / "live-dashboard-profile", tmp_path / "certs" / "server.pem") as browser:
        browser.mobile()
        visit(browser, route, "document.querySelector('[data-device]')")
        yield browser, route


def test_background_heartbeat_updates_without_interrupting_pairing(dashboard, lab, device):
    browser, _ = dashboard
    assert browser.value("!Array.from(document.querySelectorAll('.toolbar a')).some(a=>a.textContent==='Cập nhật trạng thái')")
    assert browser.value("document.querySelector('#online-count').previousElementSibling.textContent") == "Trực tuyến"
    assert browser.value("document.querySelector('#heartbeat-refresh').textContent.includes('giây')")
    browser.value("document.querySelector('[data-work-link=profiles]').click()")
    browser.wait("document.querySelector('#profile-list').offsetHeight")
    browser.value("""
        window.liveDocument = true;
        document.querySelector('[data-pair-child]').click();
    """)
    browser.name_device()
    browser.value("document.querySelector('#pair-consent').click()")
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET last_seen=? WHERE device_id=?", (lab[1].clock(), device["device_id"]))
    wait_until(lambda: browser.value("document.querySelector('#online-count')?.textContent === '1'"), timeout=23)
    assert browser.value("window.liveDocument && document.querySelector('[data-device] .status').textContent === 'Trực tuyến'")
    assert browser.value("!document.querySelector('#pair-panel').hidden && document.querySelector('#pair-consent').checked")
    assert browser.value("document.activeElement === document.querySelector('#pair-consent')")


def test_notifications_mark_visible_requests_read_across_refresh(dashboard, lab, endpoint, device):
    browser, route = dashboard
    assert browser.value("document.querySelector('#request-notifications') !== null")
    assert create(lab, endpoint, payload(device))[0] == 200
    wait_until(lambda: browser.value("document.querySelector('#unread-requests')?.textContent === '1'"
                                    " && !document.querySelector('#unread-requests').hidden"), timeout=23)
    browser.value("window.liveDocument = true; document.querySelector('#request-notifications summary').click()")
    browser.wait("document.querySelector('#notification-list li')?.textContent.includes('Xin thêm giờ')")
    browser.wait("document.querySelector('#unread-requests').hidden")
    assert browser.value("window.liveDocument && location.pathname === '/ui/parent'")
    assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")
    visit(browser, route, "document.querySelector('#request-notifications')")
    browser.value("document.querySelector('#request-notifications summary').click()")
    browser.wait("document.querySelector('#notification-list li')")
    assert browser.value("document.querySelector('#unread-requests').hidden")
    browser.value("window.dispatchEvent(new Event('offline'))")
    assert browser.value("document.querySelector('#request-notifications').hidden && !document.querySelector('#notification-list li')")


def test_notification_counts_and_reads_are_parent_scoped(lab, endpoint, device):
    other = "p2-notification-session"
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest(other), "p2", lab[1].clock() + 10**12))
    data = payload(device)
    assert create(lab, endpoint, data)[0] == 200
    path = "/parent/requests/notifications"
    owner = {"X-CSRF-Token": lab[1].csrf(SESSION)}
    assert request(endpoint, path, cookies={"session": SESSION})[0] == 403
    assert request(endpoint, path, cookies={"session": CHILD_SESSION},
                   headers={"X-CSRF-Token": lab[1].csrf(CHILD_SESSION)})[0] == 403
    other_headers = {"Cookie": "session=" + other, "X-CSRF-Token": lab[1].csrf(other),
                     "Origin": f"https://localhost:{endpoint[0]}"}
    code, value = post(endpoint, path + "/seen", {"request_ids": [data["request_id"]]}, other_headers)
    assert (code, value) == (200, {"items": [], "unread_count": 0})
    code, _, body, _ = request(endpoint, path, cookies={"session": SESSION}, headers=owner)
    assert code == 200 and json.loads(body)["unread_count"] == 1
    assert request(endpoint, "/ui/parent", cookies={"session": other}, headers=owner)[0] == 403


def test_unread_requests_beyond_the_preview_are_available_next(lab, endpoint, device):
    for _ in range(NOTICE_LIMIT + 1):
        assert create(lab, endpoint, payload(device))[0] == 200
    path = "/parent/requests/notifications"
    token = lab[1].csrf(SESSION)
    code, _, body, _ = request(endpoint, path, cookies={"session": SESSION}, headers={"X-CSRF-Token": token})
    assert code == 200
    model = json.loads(body)
    assert model["unread_count"] == NOTICE_LIMIT + 1
    seen = [item["request_id"] for item in model["items"]]
    assert len(seen) == NOTICE_LIMIT
    headers = {"Cookie": "session=" + SESSION, "X-CSRF-Token": token,
               "Origin": f"https://localhost:{endpoint[0]}"}
    code, result = post(endpoint, path + "/seen", {"request_ids": seen}, headers)
    assert code == 200 and result["unread_count"] == 1
    assert result["items"][0]["unread"] and result["items"][0]["request_id"] not in seen
