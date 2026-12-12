"""Actual Windows UI pairing over setup pipe, private vault and integrated runtime."""
import os
import sys
import uuid
from types import SimpleNamespace

import pytest

from agent.service.ipc import caller,ReportPipeClient
from agent.service.setup_ipc import SetupClient
from agent.service.product import ProductRuntime
from agent.service.quota_ipc import QuotaPipeClient
from agent.service.request_ipc import RequestPipeClient
from agent.storage.acl import own_created_objects
from agent.tray.product import ProductWindow
from test_enrollment import lab as base_lab,endpoint,issue
from test_requests import lab,DOMAINS
from test_agent_credentials import wire
from test_windows_quota_native import window,running,wait_ui

pytestmark=pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1",
                              reason="explicit hosted Windows synthetic Lab only")


def test_visible_pairing_and_child_dashboard(lab,endpoint,tmp_path,window):
    transport=wire(endpoint,tmp_path)
    pipe="ogk-report-"+uuid.uuid4().hex
    _,issued=issue(lab,endpoint)
    with own_created_objects():
        product=ProductRuntime(tmp_path/"product-private",transport,pipe,caller(),b"p"*32,DOMAINS,
                               initialize=True,synthetic=True)
        clients=SimpleNamespace(setup=SetupClient(pipe+"-setup",os.getpid()),
            report=ReportPipeClient(pipe,os.getpid()),quota=QuotaPipeClient(pipe+"-quota",os.getpid()),
            requests=RequestPipeClient(pipe,os.getpid()))
        with running(product):
            ui=ProductWindow(window,clients)
            try:
                wait_ui(window,lambda:ui.setup.model["state"]=="unpaired" and ui.setup.future is None,stage="pairing UI")
                ui.setup.code.insert(0,issued["pairing_code"])
                ui.setup.pair()
                assert product.credentials.scope() is None
                ui.setup.consent.set(True)
                ui.setup.pair()
                wait_ui(window,lambda:ui.setup.model["paired"] and product.agent_ready.is_set(),stage="paired product runtime")
                wait_ui(window,lambda:ui.child_button.cget("state")=="normal",stage="child dashboard entry")
                ui.open_child()
                assert ui.child is not None and ui.child!=window
                assert ui.setup.code.get()=="" and not ui.setup.consent.get()
                assert set(clients.setup.status())==set(ui.setup.model)
                assert clients.requests.list()["status"]=="online"
                ui.close_child()
                assert ui.child is None and window.winfo_viewable()
                window.withdraw()
                wait_ui(window,lambda:product.runtime.quota.status()["mode"]=="safe_stop",stage="hidden status releases Lab scope")
            finally:
                ui.icon.close()
                ui.close_child()
        assert product.phase=="stopped" and not product.runtime.running.is_set()
