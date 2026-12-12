"""Browser login through actual password verification, no injected session cookie."""
import json
import os
from contextlib import closing

import pytest

from report_browser import Browser,find_browser
from server.db import connect
from test_parent_auth import lab,LOGIN,PASSWORD
from test_enrollment import lab as base_lab,endpoint,enroll


def navigate(browser,url,selector):
    browser.call("Page.navigate",url=url)
    browser.wait("location.href==="+json.dumps(url)+" && document.readyState==='complete' && document.querySelector("+json.dumps(selector)+")")


def login_browser(browser,origin):
    navigate(browser,origin+"/ui/login","#login-form")
    browser.value("document.querySelector('[name=identifier]').value="+json.dumps(LOGIN))
    browser.value("document.querySelector('[name=password]').value="+json.dumps(PASSWORD))
    browser.value("document.querySelector('#login-form button').click()")
    browser.wait("location.pathname==='/ui/parent' && document.querySelector('#dashboard')")
    assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
    assert "session=" not in browser.value("document.cookie")


def pair_browser(browser,endpoint,origin):
    browser.value("document.querySelector('[data-pair-child]').click();document.querySelector('#pair-consent').click();document.querySelector('#pair-submit').click()")
    browser.wait("document.querySelector('#pair-result').textContent.startsWith('Mã: ')")
    code=browser.value("document.querySelector('#pair-result').textContent.split(' ')[1]")
    status,device=enroll(endpoint,code)
    assert status==200 and device["child_id"]=="login-child"
    navigate(browser,origin+"/ui/parent","[data-device]")
    assert browser.value("document.querySelector('[data-device]').dataset.device")==device["device_id"]
    return device


def test_mobile_real_login_pair_policy_logout(lab,endpoint,tmp_path):
    binary=find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for parent login acceptance")
        pytest.skip("Chromium not installed")
    origin=f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"auth-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        login_browser(browser,origin)
        device=pair_browser(browser,endpoint,origin)
        navigate(browser,origin+"/ui/parent/devices/"+device["device_id"]+"/policy","#policy-form")
        browser.wait("!document.querySelector('#policy-fields').disabled")
        browser.value("document.querySelector('#weekday').value='1800';document.querySelector('#weekend').value='3600';document.querySelector('#confirm-policy').click();document.querySelector('#publish-policy').click()")
        browser.wait("document.querySelector('#policy-status').dataset.version==='1'")
        navigate(browser,origin+"/ui/parent","[data-device]")
        browser.value("document.querySelector('form[action=\"/auth/logout\"] button').click()")
        browser.wait("location.pathname==='/ui/login' && document.querySelector('#login-form')")
        browser.call("Page.navigate",url=origin+"/ui/parent")
        browser.wait("location.pathname==='/ui/login' && document.querySelector('#login-form')")
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT policy_version FROM device WHERE device_id=?",(device["device_id"],)).fetchone()==(1,)
        assert db.execute("SELECT count(*) FROM session WHERE parent_id=? AND revoked_at IS NOT NULL",(lab[3],)).fetchone()==(1,)
