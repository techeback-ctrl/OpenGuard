"""Actual Chromium policy editing against synthetic HTTPS/SQLite server."""
import json
import os

import pytest

from report_browser import Browser,find_browser
from server.nt6_catalog import publish_catalog
from server.policy import Policies
from shared.nt6 import REVIEWED_HOSTS
from test_dashboard_policy import SIGN, STORAGE, draft, lab, path, publish, view
from test_enrollment import lab as base_lab, guarded_endpoint as endpoint, enrolled, enroll, SESSION


def visit(browser,url,marker):
    result = browser.call("Network.setCookie",name="session",value=SESSION,url=url,
                          secure=True,httpOnly=True,sameSite="Lax")
    assert result["success"]
    browser.call("Page.navigate",url=url)
    browser.wait("location.href==="+json.dumps(url)+" && document.readyState==='complete' && "+marker)
    if url.endswith("/ui/parent"):
        browser.wait("document.querySelector('#dashboard')?.dataset.pairReady==='true' && !document.querySelector('#dashboard').hidden")


def test_mobile_policy_editor_publish(lab,endpoint,tmp_path):
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for dashboard CI")
        pytest.skip("Chromium not installed")
    device = enrolled(lab,endpoint)
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"dashboard-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        visit(browser,origin+"/ui/parent","document.querySelector('[data-device]')")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        visit(browser,origin+"/ui"+path(device),"document.querySelector('#policy-fields') && !document.querySelector('#policy-fields').disabled")
        assert browser.value("document.querySelectorAll('[data-slot]').length")==336
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        browser.value("document.querySelector('#weekday').value='30';document.querySelector('#weekend').value='60'")
        browser.value("document.querySelector('[data-slot=\"0\"]').checked=false")
        browser.value("document.querySelector('#add-domain').click()")
        browser.value("document.querySelector('[name=domain]').value='game.test';document.querySelector('[name=domain-action]').value='block'")
        browser.publish_reviewed()
        browser.wait("document.querySelector('#policy-status').dataset.version==='1'")
        browser.wait("document.querySelector('#policy-delivery').dataset.state==='offline'")
        verify_policy_receipt(browser, endpoint, device, tmp_path)
        value = view(endpoint,device)[1]["policy"]
        assert value["quota"]=={"weekday_sec":1800,"weekend_sec":3600}
        assert value["schedule"]=="0"+"1"*335
        assert value["domain_rules"]==[{"domain":"game.test","include_subdomains":True,"action":"block"}]
        assert value["safety_constraints"]=={"nt6_required":True}


def test_mobile_safety_exceptions_show_builtin_rules_and_published_status(lab, endpoint, tmp_path):
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for dashboard CI")
        pytest.skip("Chromium not installed")
    device = enrolled(lab, endpoint)
    assert publish(lab, endpoint, device, draft())[0] == 201
    url = f"https://localhost:{endpoint[0]}/ui" + path(device)
    with Browser(binary, tmp_path / "nt6-profile", tmp_path / "certs" / "server.pem") as browser:
        browser.mobile()
        visit(browser, url, "document.querySelector('#policy-status').dataset.version==='1'")
        hosts = "Array.from(document.querySelectorAll('#nt6-entries [data-nt6-host]'), row => row.dataset.nt6Host)"
        published = ("Array.from(document.querySelectorAll('#nt6-entries [data-nt6-published]:not([hidden])'), "
                     "marker => marker.closest('li').dataset.nt6Host)")
        assert browser.value(hosts) == sorted(REVIEWED_HOSTS)
        assert browser.value(published) == []
        assert browser.value("document.querySelector('#nt6-version').hidden")
        for element in ("nt6-entries", "nt6-version", "apps", "policy-delivery"):
            assert browser.value(f"document.querySelectorAll('#{element}').length") == 1
        assert browser.value("!document.querySelector('#nt6-entries').closest('details').open")
        browser.value("document.querySelector('#nt6-entries').closest('details').querySelector('summary').click()")
        assert browser.value("document.querySelector('#nt6-entries').closest('details').open")
        assert browser.value("!document.querySelector('#nt6-entries').closest('section').querySelector('input, button, select')")

        policies = Policies(lab[0], lambda _: SIGN, STORAGE, consent=lab[1].has_consent)
        selected = sorted(set(REVIEWED_HOSTS) - {"student.hcmus.edu.vn"})
        assert publish_catalog(policies, 0, selected) == (1, 1)
        visit(browser, url, "document.querySelector('#policy-status').dataset.version==='2'")
        assert browser.value(hosts) == sorted(REVIEWED_HOSTS)
        assert browser.value(published) == selected
        assert browser.value("!document.querySelector('#nt6-version').hidden")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")


def verify_policy_receipt(browser, endpoint, device, tmp_path):
    import threading
    from agent.sync.policy_push import PolicyPush
    from test_policy_push import quota_for, sampling
    from test_propagation import transport

    wire = transport(endpoint, tmp_path)
    wire.host = "127.0.0.1"
    quota = quota_for(tmp_path, device, wire)
    client = PolicyPush(wire, quota)
    stop = threading.Event()
    token = device["access_token"]
    with client.connect(token) as ws, sampling(quota, stop):
        client.receive(ws, token, lambda: True, stop)
        browser.wait("document.querySelector('#policy-delivery').dataset.state==='applied'")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        assert browser.value("document.querySelector('#policy-delivery').innerText.includes('Đã áp dụng')")


def test_mobile_remote_control_receipt(lab,endpoint,tmp_path):
    from test_commands import make_client
    from test_dashboard_commands import route

    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for dashboard CI")
        pytest.skip("Chromium not installed")
    device = enrolled(lab,endpoint)
    origin = f"https://localhost:{endpoint[0]}"
    client,journal = make_client(device,endpoint,tmp_path)
    with Browser(binary,tmp_path/"commands-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        visit(browser,origin+"/ui"+route(device),"document.querySelector('#command-fields') && !document.querySelector('#command-fields').disabled")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        assert browser.value("document.querySelector('[value=add15]').offsetWidth < 40")
        with client.session(device["access_token"]) as channel:
            browser.value("document.querySelector('[value=add15]').click();document.querySelector('#confirm-command').click();document.querySelector('#send-command').click()")
            receipt = channel.receive(eligible=True,timeout=5)
            assert receipt["status"]=="applied" and receipt["added_sec"]==900
            channel.ack(receipt)
            browser.wait("document.querySelector('[data-kind=add15]')?.dataset.status==='applied'")
        assert journal.state()["bonus_sec"]==900
        assert browser.value("document.querySelectorAll('[data-kind=add15]').length")==1


def test_mobile_pairing_from_dashboard(lab,endpoint,tmp_path):
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for dashboard CI")
        pytest.skip("Chromium not installed")
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"pairing-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        visit(browser,origin+"/ui/parent","document.querySelector('#dashboard')?.dataset.pairReady==='true' && !document.querySelector('[data-pair-child]').disabled")
        browser.value("document.querySelector('[data-work-link=profiles]').click()")
        browser.wait("document.querySelector('#profile-list').offsetHeight")
        browser.value("document.querySelector('[data-pair-child]').click()")
        browser.name_device()
        browser.value("document.querySelector('#pair-consent').click();document.querySelector('#pair-submit').click()")
        browser.wait("document.querySelector('#pair-result').textContent.startsWith('Mã: ')")
        code = browser.value("document.querySelector('#pair-result').textContent.split(' ')[1]")
        status,device = enroll(endpoint,code)
        assert status==200
        assert enroll(endpoint,code)[0]==403
        visit(browser,origin+"/ui/parent","document.querySelector('[data-device]')")
        assert browser.value("document.querySelector('[data-device]').dataset.device")==device["device_id"]
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
