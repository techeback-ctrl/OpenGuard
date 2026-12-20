"""Actual Chromium rendering and browser deletion flow against pinned Lab TLS."""
import os

import pytest

from agent.sync.event_sync import EventSync
from report_browser import Browser, find_browser
from test_enrollment import lab as base_lab, guarded_endpoint as endpoint, SESSION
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


def test_native_form_fallback_in_guarded_browser(lab, endpoint, device, tmp_path, monkeypatch):
    from server.lab_endpoint import LabEndpoint
    from report_browser import wait_until

    decisions, allowed = [], LabEndpoint.allows

    def observe(self, scope):
        accepted = allowed(self, scope)
        if scope.get("method") == "POST" and scope["path"].endswith("/delete"):
            fields = dict(scope["headers"])
            decisions.append((accepted, b"referer" in fields))
        return accepted

    monkeypatch.setattr(LabEndpoint, "allows", observe)
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for report form checks")
        pytest.skip("Chromium not installed")
    seed(lab, endpoint, device, tmp_path)
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(binary, tmp_path/"native-profile", tmp_path/"certs"/"server.pem") as browser:
        browser.visit(origin + parent_path(device), SESSION)
        browser.value("document.querySelector('[name=confirmation]').click()")
        assert browser.value("document.querySelector('#delete-form').checkValidity()")
        # Exercise normal browser form encoding and navigation without the JS submit handler.
        browser.value("document.querySelector('#delete-form').submit()")
        wait_until(lambda: decisions)
        assert decisions == [(True, False)]
        browser.wait("document.querySelector('#deletion-receipt')?.dataset.status==='agent_pending'")
        assert counts(lab) == (0, 0, 0)
        assert browser.value("document.querySelector('#deletion-receipt')?.dataset.status") == "agent_pending"


def test_parent_delete_retries_with_same_id_after_receipt_loss(lab, endpoint, device, tmp_path):
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for report form checks")
        pytest.skip("Chromium not installed")
    seed(lab, endpoint, device, tmp_path)
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(binary, tmp_path / "receipt-loss-profile", tmp_path / "certs" / "server.pem") as browser:
        browser.visit(origin + parent_path(device), SESSION)
        browser.value("""
            window.originalDeleteForm = document.querySelector('#delete-form');
            window.originalDeleteKey = originalDeleteForm.elements.idempotency_key.value;
            const originalFetch = window.fetch;
            window.fetch = async (path, options) => {
                const response = await originalFetch(path, options);
                if (options?.method === 'POST' && path.endsWith('/delete-data')) {
                    window.fetch = originalFetch;
                    throw new Error('fixture reception failure');
                }
                return response;
            };
            document.querySelector('[name=confirmation]').click();
            originalDeleteForm.querySelector('button').click();
        """)
        browser.wait("!originalDeleteForm.querySelector('button').disabled")
        assert counts(lab) == (0, 0, 0)
        browser.value("window.dispatchEvent(new Event('online'))")
        assert browser.value("originalDeleteForm === document.querySelector('#delete-form')")
        assert browser.value("originalDeleteForm.elements.idempotency_key.value === originalDeleteKey")
        assert browser.value("!document.querySelector('#app-duration')")
        browser.value("originalDeleteForm.querySelector('button').click()")
        browser.wait("document.querySelector('#deletion-receipt')?.dataset.status === 'agent_pending'")
        assert browser.value("document.querySelector('#app-duration').dataset.value") == "0"


def test_native_form_metadata_cannot_replace_user_authorization(lab, endpoint, device, tmp_path):
    import http.client
    from contextlib import closing
    from urllib.parse import urlencode
    from test_report_ui import read_page, form_values

    seed(lab, endpoint, device, tmp_path)
    path = parent_path(device)
    form = form_values(read_page(endpoint, path)[2])
    port, context = endpoint
    for session, csrf, confirmation, expected in (
        (SESSION, "invalid", "yes", 403), (CHILD_SESSION, form["csrf"], "yes", 403),
        (SESSION, form["csrf"], "no", 400),
    ):
        headers = {"Cookie": "session="+session, "Origin": "null", "Sec-Fetch-Site": "same-origin",
                   "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document",
                   "Content-Type": "application/x-www-form-urlencoded"}
        body = urlencode({**form, "csrf": csrf, "confirmation": confirmation})
        with closing(http.client.HTTPSConnection("localhost", port, context=context, timeout=5)) as conn:
            conn.request("POST", path+"/delete", body, headers)
            assert conn.getresponse().status == expected
        assert counts(lab)[0] == 7
