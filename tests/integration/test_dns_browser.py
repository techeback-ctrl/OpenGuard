"""Real Chromium navigation through an isolated synthetic SafeSearch proxy."""
import os
import sys
import socket
from http.client import HTTPConnection

import pytest

from agent.policy.domain_rules import DomainState
from report_browser import Browser,find_browser
from dns_fixture import dns_lab
from dns_browser_fixture import search_proxy
from tools.lab_tls import generate

pytestmark = pytest.mark.skipif(sys.platform!="linux",reason="isolated Linux browser Lab")


def test_idle_preconnect_does_not_block_search_proxy():
    with dns_lab() as (dns,proxy,resolver,state):
        with search_proxy(dns) as (port,receipts):
            with socket.create_connection(("127.0.0.1",port),timeout=2):
                client = HTTPConnection("127.0.0.1",port,timeout=2)
                try:
                    client.request("GET","http://bing.search.test/")
                    response = client.getresponse()
                    assert response.status==200
                    assert b'data-mode="safe"' in response.read()
                finally:
                    client.close()
            assert ("www.bing.com","safe","strict.bing.com") in receipts


def visit(browser,url,mode,alias=""):
    browser.call("Page.navigate",url=url)
    import json
    browser.wait("location.href==="+json.dumps(url)+" && document.readyState==='complete' && "
                 "document.querySelector('#search-result')?.dataset.mode==="+json.dumps(mode))
    assert browser.value("document.querySelector('#search-result').dataset.alias")==alias


def test_browser_synthetic_safesearch_and_lock(tmp_path):
    isolated = {name for _,name in socket.if_nameindex()}=={"lo"}
    if not isolated:
        if os.getenv("GITHUB_ACTIONS")=="true":
            pytest.fail("loopback-only network namespace required")
        pytest.skip("explicit isolated browser Lab required")
    binary = find_browser()
    assert binary, "Chromium required in isolated CI"
    cert = generate(tmp_path/"certs")/"server.pem"
    with dns_lab() as (dns,proxy,resolver,state):
        with search_proxy(dns) as (port,receipts):
            with Browser(binary,tmp_path/"profile",cert,proxy_port=port) as browser:
                visit(browser,"http://google.search.test/","safe","forcesafesearch.google.com")
                visit(browser,"http://bing.search.test/","safe","strict.bing.com")
                state[0]=DomainState(2,"restricted",())
                visit(browser,"http://google.search.test/","blocked")
                state[0]=DomainState(0,"safe_stop",())
                visit(browser,"http://google.search.test/","plain")
            assert ("www.google.com","safe","forcesafesearch.google.com") in receipts
            assert ("www.bing.com","safe","strict.bing.com") in receipts
            assert ("www.google.com","blocked","") in receipts
            assert ("www.google.com","plain","") in receipts
        assert {row[0] for row in resolver.received}=={
            "forcesafesearch.google.com","strict.bing.com","www.google.com"}
    print("Chromium synthetic SafeSearch aliases, LOCK and safe stop verified",flush=True)
