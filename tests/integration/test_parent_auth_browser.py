"""Browser login through actual password verification, no injected session cookie."""
import asyncio
import json
import os
from contextlib import closing
from threading import Event

import pytest

from report_browser import Browser,find_browser
from server.db import connect
from test_parent_auth import lab,LOGIN,PASSWORD
from test_enrollment import lab as base_lab,endpoint,enroll
from tools.lab_tls import generate
from tls_fixture import tls_endpoint


def navigate(browser,url,selector):
    browser.call("Page.navigate",url=url)
    browser.wait("location.href==="+json.dumps(url)+" && document.readyState==='complete' && document.querySelector("+json.dumps(selector)+")")
    if url.endswith("/ui/parent"):
        await_dashboard(browser)


def submit_login(browser,origin):
    navigate(browser,origin+"/ui/login","#login-form")
    browser.value("document.querySelector('[name=identifier]').value="+json.dumps(LOGIN))
    browser.value("document.querySelector('[name=password]').value="+json.dumps(PASSWORD))
    browser.value("document.querySelector('#login-form button').click()")


def await_dashboard(browser):
    browser.wait("location.pathname==='/ui/parent' && document.readyState==='complete' && document.querySelector('#dashboard')?.dataset.pairReady==='true'")
    assert browser.value("!document.querySelector('#dashboard').hidden")
    assert browser.value("!document.querySelector('[data-pair-child]').disabled")


def login_browser(browser,origin):
    submit_login(browser,origin)
    await_dashboard(browser)
    assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
    assert "session=" not in browser.value("document.cookie")


def pair_browser(browser,endpoint,origin):
    browser.value("document.querySelector('[data-work-link=profiles]').click()")
    browser.wait("document.querySelector('#profile-list').offsetHeight")
    browser.value("document.querySelector('[data-pair-child]').click()")
    assert browser.value("!document.querySelector('#pair-panel').hidden")
    assert browser.value("document.querySelector('#pair-submit').disabled")
    browser.value("document.querySelector('#pair-submit').click()")
    browser.name_device()
    browser.value("document.querySelector('#pair-consent').click()")
    assert browser.value("!document.querySelector('#pair-submit').disabled")
    browser.value("document.querySelector('#pair-submit').click();document.querySelector('#pair-submit').click()")
    browser.wait("['issued','error'].includes(document.querySelector('#pair-result').dataset.state)")
    assert browser.value("document.querySelector('#pair-result').dataset.state")== "issued"
    assert browser.value("document.querySelector('#pair-result').textContent.startsWith('Mã: ')")
    code=browser.value("document.querySelector('#pair-result').textContent.split(' ')[1]")
    status,device=enroll(endpoint,code)
    assert status==200 and device["child_id"]=="login-child"
    assert enroll(endpoint,code)[0]==403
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
        browser.value("document.querySelector('#weekday').value='30';document.querySelector('#weekend').value='60';")
        browser.publish_reviewed()
        browser.wait("document.querySelector('#policy-status').dataset.version==='1'")
        navigate(browser,origin+"/ui/parent","[data-device]")
        browser.value("document.querySelector('form[action=\"/auth/logout\"] button').click()")
        browser.wait("location.pathname==='/ui/login' && document.querySelector('#login-form')")
        browser.call("Page.navigate",url=origin+"/ui/parent")
        browser.wait("location.pathname==='/ui/login' && document.querySelector('#login-form')")
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM enrollment WHERE parent_id=?",(lab[3],)).fetchone()==(1,)
        assert db.execute("SELECT policy_version FROM device WHERE device_id=?",(device["device_id"],)).fetchone()==(1,)
        assert db.execute("SELECT count(*) FROM session WHERE parent_id=? AND revoked_at IS NOT NULL",(lab[3],)).fetchone()==(1,)


@pytest.fixture
def held_dashboard(lab,tmp_path):
    """Withhold only the real JS response until the test releases the gate."""
    entered,release = Event(),Event()

    async def app(scope,receive,send):
        if scope["type"]=="http" and scope["path"]=="/ui/dashboard-assets/dashboard.js":
            entered.set()
            if not await asyncio.to_thread(release.wait,8):
                raise AssertionError("dashboard fixture gate not released")
        await lab[2](scope,receive,send)

    root = generate(tmp_path/"certs")
    with tls_endpoint(app,root) as wire:
        try:
            yield wire,entered,release
        finally:
            release.set()


def test_pairing_controls_disabled_until_real_script_ready(lab,held_dashboard,tmp_path):
    binary=find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for delayed dashboard test")
        pytest.skip("Chromium not installed")
    endpoint,entered,release = held_dashboard
    origin=f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"held-dashboard-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        try:
            submit_login(browser,origin)
            browser.wait("location.pathname==='/ui/parent' && document.querySelector('[data-pair-child]')")
            assert entered.wait(2), "real deferred script request was not observed"
            assert not release.is_set()
            assert browser.value("document.querySelector('#dashboard').dataset.pairReady==='false'")
            assert browser.value("document.querySelector('[data-pair-child]').disabled && document.querySelector('#pair-submit').disabled")
            browser.value("document.querySelector('[data-pair-child]').click()")
            assert browser.value("document.querySelector('#pair-panel').hidden")
            with closing(connect(lab[0])) as db:
                assert db.execute("SELECT count(*) FROM enrollment WHERE parent_id=?",(lab[3],)).fetchone()==(0,)
        finally:
            release.set()
        await_dashboard(browser)
        pair_browser(browser,endpoint,origin)
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM enrollment WHERE parent_id=?",(lab[3],)).fetchone()==(1,)
