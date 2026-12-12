"""Real parent password login, device-authenticated child request, WSS effect."""
import os
import uuid
from types import SimpleNamespace

import pytest

from agent.sync.request_source import ChildRequestSource
from report_browser import Browser,find_browser
from test_parent_auth import lab
from test_enrollment import lab as base_lab,endpoint
from test_parent_auth_browser import login_browser,pair_browser,navigate
from test_commands import make_client
from test_offline_sync import wire


def test_real_parent_approves_device_request_browser(lab,endpoint,tmp_path):
    binary=find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("Chromium required for real request approval")
        pytest.skip("Chromium not installed")
    origin=f"https://localhost:{endpoint[0]}"
    with Browser(binary,tmp_path/"auth-request-profile",tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        login_browser(browser,origin)
        device=pair_browser(browser,endpoint,origin)
        scope=SimpleNamespace(device=device["device_id"],child=device["child_id"],domains=("school.test",))
        source=ChildRequestSource(wire(endpoint,tmp_path),lambda:device["access_token"],scope)
        data={"request_id":str(uuid.uuid4()),"kind":"extra_time","subject_type":None,"subject":None}
        assert source.submit(data)["status"]=="accepted"
        navigate(browser,origin+"/ui/parent/requests",".request-card")
        client,journal=make_client(device,endpoint,tmp_path)
        with client.session(device["access_token"]) as channel:
            browser.value("document.querySelector('[data-decision=grant] [name=confirmation]').click();document.querySelector('[data-decision=grant] button').click()")
            browser.wait("document.querySelector('.request-card[data-status=granted]')")
            receipt=channel.receive(eligible=True,timeout=5)
            assert receipt["status"]=="applied" and receipt["added_sec"]==900
            channel.ack(receipt)
        assert journal.state()["bonus_sec"]==900
        assert source.read()["requests"][0]["effect"]["status"]=="applied"
        navigate(browser,origin+"/ui/parent/requests",".request-card[data-effect=applied]")
        assert not browser.value("!!document.querySelector('[data-decision]')")
