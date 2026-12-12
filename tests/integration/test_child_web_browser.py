"""Real Chromium: pinned Agent ticket -> child browser -> session logout."""
import json
import os

import pytest

from agent.sync.child_web_source import ChildWebSource
from report_browser import Browser,find_browser
from test_enrollment import lab as base_lab,endpoint
from test_requests import lab,device
from test_offline_sync import wire
from test_parent_auth_browser import navigate


def test_child_browser_without_injected_cookie(lab,endpoint,device,tmp_path):
    binary=find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for child web acceptance")
        pytest.skip("Chromium unavailable")
    source=ChildWebSource(wire(endpoint,tmp_path),lambda:device["access_token"])
    handoff=source.issue(True)
    assert handoff["status"]=="online"
    origin=f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"child-session-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        navigate(browser,origin+"/ui/child/login","#child-login-form")
        browser.value("document.querySelector('[name=ticket]').value="+json.dumps(handoff["ticket"]))
        browser.value("document.querySelector('#child-login-form button').click()")
        browser.wait("location.pathname==='/ui/child/reports/day' && document.readyState==='complete' && document.querySelector('#app-duration')")
        assert "session=" not in browser.value("document.cookie")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        navigate(browser,origin+"/ui/child/requests","#request-content")
        navigate(browser,origin+"/ui/child/audit/1","#audit-content")
        navigate(browser,origin+"/ui/child/session","form")
        browser.value("document.querySelector('form button').click()")
        browser.wait("location.pathname==='/ui/child/login' && document.querySelector('#child-login-form')")
        browser.call("Page.navigate",url=origin+"/ui/child/reports/day")
        browser.wait("document.readyState==='complete' && document.body.textContent.includes('request rejected')")
        assert not browser.value("!!document.querySelector('#app-duration')")
