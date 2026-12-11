"""Actual Windows service runtime, quota IPC, WSS commands and DNS listeners."""
import os
import sys

import pytest
from dnslib import RCODE,QTYPE

from agent.service.quota_ipc import QuotaPipeClient
from agent.storage.acl import own_created_objects
from agent.tray.quota import QuotaPanel
from agent.dns.listener import listening
from dns_fixture import Resolver,ask
from test_dns_service import assert_closed
from test_enrollment import lab as base_lab,endpoint
from test_quota_live import lab
from test_propagation import transport
from test_windows_quota_native import window,compose_service,running,VisibleLabSignal,wait_ui,issue_command

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1",
                               reason="explicit Windows Lab")


def exercise(lab,endpoint,device,window,panel,quota,dns,wire):
    wait_ui(window,lambda:quota.eligible() and panel.view["mode"]=="allowed",stage="DNS quota ready")
    assert ask(dns,"ordinary.test").header.rcode==RCODE.NOERROR
    issue_command(lab,endpoint,device,window,panel,quota,"lock","manual")
    assert ask(dns,"ordinary.test").header.rcode==RCODE.REFUSED
    assert ask(dns,"school.test",QTYPE.AAAA,tcp=True).header.rcode==RCODE.NOERROR
    assert ask(dns,"ogk-server.test").header.rcode==RCODE.NOERROR
    assert wire.request("/policy",device["access_token"])
    issue_command(lab,endpoint,device,window,panel,quota,"unlock","quota_available")
    assert ask(dns,"ordinary.test",tcp=True).header.rcode==RCODE.NOERROR
    window.withdraw()
    wait_ui(window,lambda:not quota.eligible(),stage="DNS scope released")
    assert ask(dns,"game-01.games.test").header.rcode==RCODE.NOERROR


def test_windows_service_owned_dns_and_wss(lab,endpoint,tmp_path,window):
    resolver = Resolver()
    with listening(resolver.handle) as upstream,own_created_objects():
        device,name,quota,service = compose_service(lab,endpoint,tmp_path,dns_upstream=upstream)
        with running(service):
            dns = service.dns.endpoint
            assert dns is not None
            client = QuotaPipeClient(name+"-quota",os.getpid())
            panel = QuotaPanel(window,client.observe,VisibleLabSignal(window.winfo_id()))
            panel.frame.pack(fill="x")
            try:
                exercise(lab,endpoint,device,window,panel,quota,dns,transport(endpoint,tmp_path))
            finally:
                panel.frame.destroy()
        assert service.dns.endpoint is None and not service.dns.proxy.cache.entries
        assert_closed(dns)
