"""T061/T069, T073/T080. Parent trends, scope changes and quiet sync over real HTTPS."""
import json

import pytest

from report_browser import Browser
from test_dashboard_browser import visit
from test_dashboard_session import binary
from test_enrollment import guarded_endpoint as endpoint, lab as base_lab
from test_family_reports import household
from test_report_parity import activity, family, lab


def click(browser, selector):
    browser.value("document.querySelector(" + json.dumps(selector) + ").click()")


def rendered(browser, seconds):
    browser.wait(f"document.querySelector('[data-stat=app_duration_sec]')?.dataset.value==='{seconds}'")
    assert browser.value("document.documentElement.scrollWidth <= innerWidth+1")
    assert browser.value("!document.querySelector('#family-overview').offsetHeight")


@pytest.fixture
def page(household, endpoint, tmp_path, binary):
    with Browser(binary, tmp_path/"trends", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        visit(browser, f"https://localhost:{endpoint[0]}/ui/parent#reports",
              "document.querySelector('#dashboard')?.dataset.pairReady==='true'")
        assert browser.value("!!document.querySelector('#family-reports')"), "Missing family report view"
        rendered(browser, 210)
        yield browser


def test_week_to_child_device_and_back(page, household):
    assert page.value("document.querySelector('#workspace-title').textContent") == "Báo cáo gia đình"
    assert page.value("document.querySelectorAll('#family-reports [data-report-day]').length") == 7
    assert page.value("document.querySelectorAll('[data-report-child]').length") == 2
    assert page.value("document.querySelectorAll('[data-stat]').length") == 4
    assert page.value("!document.querySelector('#family-reports').innerText.includes('private.exe')")
    click(page, "[data-report-day]:not(:disabled)")
    assert page.value("!!document.querySelector('[data-report-day][aria-pressed=true]')")
    click(page, "[data-whole-week]")
    click(page, "[data-report-child=p1-child]")
    rendered(page, 135)
    assert page.value("document.querySelector('#report-device').options.length") == 3
    assert page.value("document.querySelectorAll('[data-report-machine]').length") == 2
    chosen = household[0]["device_id"]
    click(page, f'[data-report-machine="{chosen}"]')
    rendered(page, 90)
    assert page.value("document.querySelector('#report-device').value") == chosen
    assert page.value("!document.querySelector('#family-reports').innerText.includes('notes.exe')")
    click(page, "[data-report-period=day]")
    page.wait("document.querySelector('[data-app-shares]')?.innerText.includes('100%')")
    page.value("const s=document.querySelector('#report-device');s.value='';s.dispatchEvent(new Event('change'))")
    rendered(page, 135)
    assert page.value("document.querySelector('[data-app-shares]').innerText.includes('67%')")
    click(page, "#family-home")
    rendered(page, 210)
    assert page.value("document.querySelectorAll('[data-day-machine]').length") == 3
    assert page.value("localStorage.length+sessionStorage.length") == 0


def test_refresh_preserves_selection_and_removes_private_data_on_suspend(page, household, lab):
    first, _, _, wire = household
    click(page, "[data-rank=app-blocked]")
    page.value("window.btn=document.querySelector('[data-rank=app-blocked]');btn.focus();window.token=1")
    activity(wire, first, lab[2].state.child_web.events.clock(), "new.exe", 10, "school.test", 3)
    page.value("document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-refresh'))")
    rendered(page, 220)
    assert page.value("document.activeElement===btn && btn.getAttribute('aria-pressed')==='true' && token===1")
    assert page.value("document.querySelector('#rank-app').innerText.includes('new.exe')")
    click(page, "[data-rank=web-allowed]")
    assert page.value("document.querySelector('#rank-web').innerText.includes('8 truy vấn')")
    page.value("window.panel=document.querySelector('#family-reports');window.dispatchEvent(new Event('offline'))")
    assert page.value("!panel.textContent.includes('paint.exe') && !document.querySelector('#family-reports')")


@pytest.mark.parametrize("width", [320, 768, 1366])
def test_report_navigation_and_width(page, width):
    page.call("Emulation.setDeviceMetricsOverride", width=width, height=900, deviceScaleFactor=1, mobile=width < 600)
    rendered(page, 210)
    click(page, "[data-work-link=overview]")
    page.wait("document.querySelector('#family-overview').offsetHeight")
    assert page.value("!document.querySelector('#family-reports').textContent.includes('paint.exe')")
    click(page, "[data-work-link=reports]")
    rendered(page, 210)
    click(page, "[data-report-child=sibling]")
    rendered(page, 75)
    click(page, "[data-work-link=reports]")
    rendered(page, 210)
