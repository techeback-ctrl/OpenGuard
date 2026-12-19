"""Actual mobile Chromium child -> parent -> child request response."""
import json
import os
from contextlib import closing

import pytest

from report_browser import Browser,find_browser
from test_requests import lab,device
from test_enrollment import lab as base_lab,endpoint,SESSION
from test_report_ui import CHILD_SESSION
from server.db import connect


def visit(browser,origin,role,session):
    route=origin+"/ui/"+role+"/requests"
    assert browser.call("Network.setCookie",name="session",value=session,url=route,
                        secure=True,httpOnly=True,sameSite="Lax")["success"]
    browser.call("Page.navigate",url=route)
    browser.wait("location.href==="+json.dumps(route)+" && document.readyState==='complete' && document.querySelector('#request-content')")
    assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")


def wait_row(browser,state):
    browser.wait("document.querySelector('.request-card[data-status="+state+"]') && document.readyState==='complete'")


def test_mobile_request_and_parent_decision(lab,endpoint,device,tmp_path):
    binary=find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for request acceptance")
        pytest.skip("Chromium not installed")
    origin=f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"request-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        visit(browser,origin,"child",CHILD_SESSION)
        assert browser.value("document.querySelector('form[data-kind=extra_time] button').textContent")=="Xin thêm giờ"
        assert browser.value("document.querySelector('form[data-kind=mistaken_block] button').textContent")=="Con nghĩ trang này bị chặn nhầm"
        browser.value("document.querySelector('form[data-kind=extra_time] button').click()")
        wait_row(browser,"pending")
        visit(browser,origin,"parent",SESSION)
        browser.value("document.querySelector('[data-decision=grant] [name=confirmation]').click();document.querySelector('[data-decision=grant] button').click()")
        wait_row(browser,"granted")
        visit(browser,origin,"child",CHILD_SESSION)
        assert browser.value("document.querySelector('.request-card').dataset.effect")== "queued"
        assert not browser.value("!!document.querySelector('[data-decision]')")
        browser.value("document.querySelector('form[data-kind=mistaken_block] [name=subject]').value='example.com.vn';document.querySelector('form[data-kind=mistaken_block] button').click()")
        wait_row(browser,"pending")
        visit(browser,origin,"parent",SESSION)
        browser.value("document.querySelector('[data-decision=deny] [name=confirmation]').click();document.querySelector('[data-decision=deny] button').click()")
        wait_row(browser,"denied")
        visit(browser,origin,"child",CHILD_SESSION)
        assert browser.value("document.querySelectorAll('.request-card[data-status=denied]').length")==1
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_request").fetchone()==(2,)
        assert db.execute("SELECT count(*) FROM remote_command").fetchone()==(1,)


def test_history_navigation_has_one_next_and_previous_link(lab,endpoint,device,tmp_path):
    from test_nt3_history import seed_history
    ids=seed_history(lab,device)
    binary=find_browser()
    if not binary:
        pytest.fail("Chromium required for history navigation acceptance")
    origin=f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"history-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        for role,session in (("parent",SESSION),("child",CHILD_SESSION)):
            visit(browser,origin,role,session)
            route=f"/ui/{role}/requests"
            for page,expected,target in ((2,ids[:100],ids[100:]),(1,ids[100:],ids[:100])):
                selector=f'a[href="{route}/page/{page}"]'
                query=f"document.querySelectorAll({json.dumps(selector)})"
                rows="Array.from(document.querySelectorAll('.request-card'),r=>r.dataset.requestId)"
                assert browser.value(rows)==expected
                assert browser.value(query+".length")==1
                browser.value(query+"[0].click()")
                browser.wait("location.pathname==="+json.dumps(f"{route}/page/{page}")+
                             " && document.readyState==='complete' && document.querySelector('#request-content')")
                assert browser.value(rows)==target
                assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
