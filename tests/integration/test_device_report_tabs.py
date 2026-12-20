"""Browser regression for both parent report scopes."""
import json
import os

import pytest

from report_browser import Browser, find_browser
from test_dashboard_policy import draft, publish
from test_enrollment import SESSION, endpoint, lab as base_lab
from test_report_ui import parent_path
from test_requests import create, device, lab, one, payload


@pytest.fixture(params=["device", "profile"])
def parent_report(request, lab, endpoint, device, tmp_path):
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for parent report navigation")
        pytest.skip("Chromium not installed")
    description = payload(device)
    assert create(lab, endpoint, description)[0] == 200
    if request.param == "device":
        base = f"/ui/parent/{device['child_id']}/devices/{device['device_id']}/reports/"
        title = "Báo cáo thiết bị"
    else:
        base = parent_path(device).removesuffix("day")
        title = "Báo cáo của trẻ"
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(binary, tmp_path / "parent-report-profile", tmp_path / "certs" / "server.pem") as browser:
        browser.mobile()
        browser.visit(origin + base + "week", SESSION)
        browser.value("window.parentReportDocument = true")
        yield browser, base, title, description["request_id"]


def click(browser, selector):
    browser.value(f"document.querySelector({json.dumps(selector)}).click()")


@pytest.mark.parametrize("link,content", [
    ('a[href="/ui/parent/requests"]', "#request-content"),
    ('a[href$="/audit/1"]', "#audit-content"),
])
def test_parent_report_auxiliary_view_keeps_document(parent_report, link, content):
    browser, base, title, _ = parent_report
    click(browser, ".intro " + link)
    browser.wait(f"document.querySelector({json.dumps(content)})")
    assert browser.value("window.parentReportDocument === true")
    assert browser.value("location.pathname") == base + "week"
    assert browser.value(f"document.querySelector({json.dumps('.intro ' + link)}).getAttribute('aria-current')") == "page"
    assert browser.value("document.querySelector('h1').textContent") == title
    assert browser.value("document.querySelector('#delete-form') === null")
    assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")


def test_parent_report_decision_and_history_stay_inline(parent_report, lab, endpoint, device):
    browser, base, title, ident = parent_report
    for version in range(1, 10):
        assert publish(lab, endpoint, device, draft(version))[0] == 201
    click(browser, '.intro a[href="/ui/parent/requests"]')
    browser.wait("document.querySelector('[data-decision=grant]')")
    click(browser, '[data-decision=grant] [name=confirmation]')
    click(browser, '[data-decision=grant] button')
    browser.wait("document.querySelector('.request-card[data-status=granted]')")
    assert browser.value("window.parentReportDocument === true")
    assert one(endpoint, "parent", SESSION, ident)["status"] == "granted"

    click(browser, '.intro a[href$="/audit/1"]')
    browser.wait("document.querySelector('#audit-content')?.textContent.includes('Phản hồi yêu cầu')")
    click(browser, '#audit-content a[href$="/audit/11"]')
    browser.wait("location.hash === '#audit/11' && document.querySelector('#audit-content article')")
    assert browser.value("window.parentReportDocument === true")
    click(browser, '#audit-content a[href$="/audit/1"]')
    browser.wait("location.hash === '#audit' && document.querySelectorAll('#audit-content article').length === 10")
    assert browser.value("window.parentReportDocument === true")

    click(browser, '.intro a[href$="/day"]')
    browser.wait(f"location.pathname === {json.dumps(base + 'day')} && document.querySelector('#app-duration')")
    assert browser.value("window.parentReportDocument === true")
    assert browser.value("!!document.querySelector('#delete-form')") == (title == "Báo cáo của trẻ")
    browser.value("history.back()")
    browser.wait("document.querySelector('#audit-content')")
    assert browser.value("location.pathname") == base + "week"
    assert browser.value("window.parentReportDocument === true")
    browser.value("window.dispatchEvent(new Event('offline'))")
    assert browser.value("!document.querySelector('#audit-content article')")
