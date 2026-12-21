"""T073/T080. Navigate actual parent reports through the device card on mobile and desktop."""
import json
import os

import pytest

from report_browser import Browser, find_browser
from test_dashboard_browser import visit
from test_enrollment import lab as base_lab, guarded_endpoint as endpoint
from test_report_parity import family, lab, device_url
from test_report_ui import parent_path


def follow(browser, path):
    selector = json.dumps('a[href="' + path + '"]')
    link = "document.querySelector("+selector+")"
    assert browser.value("Boolean("+link+")")
    browser.value(link+".click()")
    browser.wait("location.pathname==="+json.dumps(path)+" && document.readyState==='complete' "
                 "&& document.querySelector('#app-duration')")
    assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
    assert browser.value("document.querySelector('.intro a[aria-current=page]').pathname===location.pathname")
    assert browser.value("document.querySelector('[data-work-link=reports]').getAttribute('href')==='/ui/parent#reports'")


def verify_selected(browser, device):
    assert browser.value("document.querySelector('#app-duration').dataset.value") == "90"
    assert browser.value("document.querySelector('#dns-count').dataset.value") == "2"
    assert browser.value("document.querySelectorAll('#delete-form, #deletion-receipt, input').length") == 0
    assert browser.value("document.querySelector('main').textContent.includes("+json.dumps(device["device_id"])+")")
    assert not browser.value("document.body.textContent.includes('notes.exe')")
    assert browser.value("document.querySelectorAll('meter').length") >= 2
    assert browser.value("document.querySelectorAll('.tabs a').length") >= 4


@pytest.mark.parametrize("width", [320, 390, 1280])
def test_open_specific_device_switch_period_and_return_to_totals(family, endpoint, tmp_path, width):
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for dashboard CI")
        pytest.skip("Chromium not installed in local environment")
    device = family[0]
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(binary, tmp_path/"report-profile", tmp_path/"certs"/"server.pem") as browser:
        browser.call("Emulation.setDeviceMetricsOverride", width=width, height=844,
                     deviceScaleFactor=1, mobile=width < 600)
        visit(browser, origin+"/ui/parent", "document.querySelectorAll('[data-device]').length===2")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        assert browser.value("""Array.from(document.querySelectorAll('[data-device]')).every(card=>
            Array.from(card.querySelectorAll('a')).some(a=>
                a.pathname.endsWith('/devices/'+card.dataset.device+'/reports/day')))""")
        follow(browser, device_url(device))
        verify_selected(browser, device)
        follow(browser, device_url(device, "week"))
        verify_selected(browser, device)
        follow(browser, parent_path(device, "week"))
        assert browser.value("document.querySelector('#app-duration').dataset.value") == "135"
        assert browser.value("document.querySelector('#dns-count').dataset.value") == "3"
        assert browser.value("document.querySelector('#delete-form')!==null")
        assert browser.value("document.body.textContent.includes('notes.exe')")
        assert browser.value("document.body.textContent.includes('cùng lúc')")
        assert browser.value("localStorage.length+sessionStorage.length") == 0
