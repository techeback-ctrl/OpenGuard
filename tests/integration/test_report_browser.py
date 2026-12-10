"""Actual Chromium rendering and browser deletion flow against pinned Lab TLS."""
import os

import pytest

from agent.sync.event_sync import EventSync
from report_browser import Browser, find_browser
from test_enrollment import lab as base_lab, endpoint, SESSION
from test_offline_sync import lab, device, queue, counts
from test_report_ui import seed, parent_path, CHILD_SESSION


def test_browser_mobile_parent_child_delete(lab,endpoint,device,tmp_path):
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("browser executable required for CI report acceptance")
        pytest.skip("Chromium not installed in local environment")
    transport,_ = seed(lab,endpoint,device,tmp_path)
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"chrome-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        browser.visit(origin+"/ui/child/reports/day",CHILD_SESSION)
        assert browser.value("document.querySelector('#app-duration').dataset.value")== "180"
        assert browser.value("document.querySelector('#dns-count').dataset.value")== "2"
        assert browser.value("document.querySelector('#delete-form')===null")
        assert browser.value("getComputedStyle(document.querySelector('.metrics')).display")== "grid"
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        browser.visit(origin+parent_path(device),SESSION)
        assert browser.value("document.querySelector('#app-duration').dataset.value")== "180"
        assert browser.value("document.querySelectorAll('meter').length")>=2
        assert not browser.value("document.querySelector('#delete-form').checkValidity()")
        browser.value("document.querySelector('#delete-form button').click()")
        assert counts(lab)[0]==7
        before = browser.value("document.querySelector('#countdown').textContent")
        browser.wait("document.querySelector('#countdown').textContent!=="+__import__("json").dumps(before))
        browser.value("document.querySelector('[name=confirmation]').click()")
        browser.value("document.querySelector('#delete-form button').click()")
        browser.wait("document.querySelector('#deletion-receipt')?.dataset.status==='agent_pending'")
        assert browser.value("document.querySelector('#app-duration').dataset.value")== "0"
        assert counts(lab)==(0,0,0)
        assert EventSync(transport,queue(tmp_path,device)).tick(device["access_token"])=="empty"
        browser.visit(origin+parent_path(device),SESSION)
        browser.wait("document.querySelector('#deletion-receipt')?.dataset.status==='confirmed'")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
