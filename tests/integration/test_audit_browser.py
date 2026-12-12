"""Actual Chromium parent/child audit parity and revoked-session UI clearing."""
import os
from contextlib import closing

import pytest

from report_browser import Browser,find_browser
from test_enrollment import lab as base_lab,endpoint,SESSION
from test_requests import lab,device
from test_dashboard_policy import publish,draft
from test_report_ui import CHILD_SESSION,parent_path
from test_parent_auth_browser import navigate
from server.db import connect
from server.device_auth import digest


def test_mobile_audit_history_parity(lab,endpoint,device,tmp_path):
    binary=find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for audit acceptance")
        pytest.skip("Chromium unavailable")
    update=draft(1)
    update["quota"]["weekday_sec"]=600
    assert publish(lab,endpoint,device,update)[0]==201
    origin=f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"audit-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        browser.visit(origin+parent_path(device),SESSION)
        browser.value("document.querySelector('a[href*=\"/audit/1\"]').click()")
        browser.wait("document.readyState==='complete' && document.querySelector('#audit-content')")
        parent=browser.value("document.querySelector('#audit-content').innerText")
        assert "600" in parent and "IP nguồn" in parent
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        browser.visit(origin+"/ui/child/reports/day",CHILD_SESSION)
        browser.value("document.querySelector('a[href*=\"/audit/1\"]').click()")
        browser.wait("location.pathname==='/ui/child/audit/1' && document.readyState==='complete' && document.querySelector('#audit-content')")
        assert browser.value("document.querySelector('#audit-content').innerText")==parent
        assert not browser.value("!!document.querySelector('form')")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        browser.value("window.dispatchEvent(new Event('offline'))")
        assert browser.value("document.querySelector('#audit-content').hidden && !document.querySelector('#audit-content').children.length")
        with closing(connect(lab[0])) as db:
            db.execute("UPDATE session SET revoked_at=0 WHERE session_id_digest=?",(digest(CHILD_SESSION),))
        browser.call("Page.navigate",url=origin+"/ui/child/audit/1")
        browser.wait("document.readyState==='complete' && document.body.textContent.includes('request rejected')")
        assert not browser.value("!!document.querySelector('#audit-content')")
