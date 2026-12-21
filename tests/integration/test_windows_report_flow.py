"""Opt-in Windows app, authenticated pipe, owned DNS, TLS, SQLite and Chromium."""
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest
from dnslib import RCODE

from agent.dns.listener import listening
from agent.dns.observed import ScopedResolver
from agent.dns.windows import WindowsDns
from agent.policy.verify import PolicyCache
from agent.service.ipc import caller
from agent.service.product import ProductRuntime
from agent.service.quota_ipc import QuotaPipeClient
from agent.service.runtime import ServiceRuntime
from agent.service.components import bind_windows_session
from agent.sync.activity import ActivityProducer
from agent.sync.heartbeat import Heartbeat
from agent.sync.managed import ManagedEventSync
from agent.sync.outbox import Outbox
from agent.sync.policy_sync import PolicySync, SyncCycle
from agent.time.managed_quota import ManagedQuota
from agent.time.quota import QuotaEngine
from agent.time.runtime import QuotaRuntime
from agent.time.windows_session import WindowsSampler
from dns_fixture import Resolver, ask
from report_browser import Browser, find_browser, wait_until
from test_commands import make_client
from test_dashboard_browser import visit
from test_dashboard_policy import draft, publish
from test_enrollment import lab as base_lab, endpoint, SESSION
from test_offline_sync import wire
from test_report_ui import parent_api, read_page, CHILD_SESSION
from test_requests import lab, device, DOMAINS
from test_windows_quota_native import running

pytestmark = pytest.mark.skipif(sys.platform != "win32" or os.getenv("OGK_REPORT_LAB") != "1",
                                reason="explicit interactive Windows report Lab required")


def compose(device, endpoint, tmp_path):
    transport = wire(endpoint, tmp_path)
    _, journal = make_client(device, endpoint, tmp_path)
    cache = PolicyCache(tmp_path/"policy.db", journal.device, journal.child, b"p"*32, b"s"*32)
    engine = QuotaEngine(journal, cache, synthetic=True, initialize=True)
    runtime = QuotaRuntime(engine, SyncCycle(Heartbeat(transport), PolicySync(transport, cache)))
    identity = caller()
    quota = ManagedQuota(runtime, identity[1])
    box = Outbox(tmp_path/"outbox.db", journal.device, journal.child, b"o"*32, DOMAINS, synthetic=True)
    quota.activity = ActivityProducer(box)
    name = "ogk-report-" + uuid.uuid4().hex
    service = ServiceRuntime(ManagedEventSync(transport, box), transport, lambda:device["access_token"],
                             name, *identity, quota=quota)
    bind_windows_session(service, identity)
    return service, QuotaPipeClient(name+"-quota", os.getpid())


@contextmanager
def controlled_dns(service):
    product = ProductRuntime.__new__(ProductRuntime)
    product.identity, product.agent_ready = caller(), service.running
    product.runtime, product.phase = service, "running"
    dns = product.windows_dns = WindowsDns(product.windows_dns_policy)
    dns.healthy, dns.route = True, SimpleNamespace(ready=True)
    dns.observer = product.dns_observer
    with listening(Resolver().handle) as upstream:
        dns.proxy._saved = upstream
        with listening(ScopedResolver(dns, service._stop)) as address:
            yield address


def build_window(tmp_path):
    compiler = Path(os.environ["SystemRoot"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    target = tmp_path/"study00.exe"
    subprocess.run([compiler, "/nologo", "/target:winexe", "/r:System.Windows.Forms.dll",
                    "/out:"+str(target), Path(__file__).parents[1]/"lab/ReportWindow.cs"], check=True)
    return target


def own_window(pid):
    import win32gui
    import win32process

    windows = []

    def match(hwnd, unused):
        if (win32process.GetWindowThreadProcessId(hwnd)[1] == pid and win32gui.IsWindowVisible(hwnd)
                and win32gui.GetClassName(hwnd).startswith("WindowsForms10.Window")):
            windows.append(hwnd)
        return True

    win32gui.EnumWindows(match, None)
    return windows[0] if len(windows) == 1 else None


def observe_window(binary, channel, service, address, index):
    import win32con
    import win32gui

    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = win32con.SW_SHOWNOACTIVATE
    with subprocess.Popen([binary], startupinfo=info) as process, pytest.MonkeyPatch.context() as patch:
        wait_until(lambda:own_window(process.pid))
        hwnd = own_window(process.pid)
        # Role-play only the focus/idle signals. Resolve the HWND, PID, token and image on Windows.
        patch.setattr(win32gui, "GetForegroundWindow", lambda:hwnd)
        patch.setattr("agent.time.windows_session.read_idle", lambda:0)
        sampler = WindowsSampler(hwnd, taskbar=True)
        try:
            wait_until(lambda:sampler.read().get("foreground_pid") == process.pid, timeout=4)
            start, sent = time.monotonic(), False
            while time.monotonic()-start < 3:
                sample = sampler.read()
                if sample.get("foreground_pid") != process.pid:
                    pytest.fail(f"Lab scope lost: visible={sample['visible']}, locked={sample['locked']}, "
                                f"active={sample['foreground']}")
                view = channel.observe(sample)
                if view["collection"] and not sent:
                    assert ask(address, f"private.subject{index:02}.com", tcp=bool(index%2)).header.rcode == RCODE.NOERROR
                    if index == 0:
                        assert ask(address, "other.subject00.com", tcp=True).header.rcode == RCODE.NOERROR
                        assert ask(address, "blocked.example.org").header.rcode == RCODE.REFUSED
                    sent = True
                time.sleep(.18)
            assert sent
            patch.setattr(win32gui, "GetForegroundWindow", lambda:0)
            channel.observe(sampler.read())
            wait_until(lambda:service.quota.activity.interval is None, timeout=2)
        finally:
            if own_window(process.pid) == hwnd:
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)


def check_browser(endpoint, device, tmp_path, report):
    origin = f"https://localhost:{endpoint[0]}"
    path = f"/ui/parent/{device['child_id']}/devices/{device['device_id']}/reports/day"
    with Browser(find_browser(), tmp_path/"chrome", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        visit(browser, origin + "/ui/parent", "document.querySelector('#dashboard')")
        browser.expand_family_devices()
        browser.value("document.querySelector('[data-family-open]').click()")
        browser.wait("document.querySelector('#today-apps strong') && document.querySelector('#today-web bdi')")
        assert report["top_apps"][0]["subject"] in browser.value("document.querySelector('#today-apps').innerText")
        assert "subject00.com" in browser.value("document.querySelector('#today-web').innerText")
        for page, session in ((path, SESSION), ("/ui/child/reports/week", CHILD_SESSION)):
            browser.visit(origin + page, session)
            assert browser.value("+document.querySelector('#dns-count').dataset.value") == 12
            assert browser.value("+document.querySelector('#app-duration').dataset.value") == report["app_duration_sec"]
            assert browser.value("+document.querySelector('#blocked-domain-count').dataset.value") == 1
            browser.value("document.querySelector('[data-web-filter=allowed]').click()")
            browser.value("document.querySelector('[data-web-top]').click()")
            names = browser.value("Array.from(document.querySelectorAll('[data-web-row]:not([hidden]) bdi'), e=>e.textContent)")
            assert names == [row["subject"] for row in report["top_domains"]]
            browser.value("document.querySelector('[data-section=apps]').click()")
            assert browser.value("!document.querySelector('#apps').hidden")
            names = browser.value("Array.from(document.querySelectorAll('[data-top-apps] tbody tr'), r=>r.cells[0].textContent)")
            assert names == [row["subject"] for row in report["top_apps"]]
            assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")


def test_report_flow(lab, endpoint, device, tmp_path):
    policy = draft(1)
    policy["domain_rules"] = [{"domain":"blocked.example.org", "include_subdomains":False, "action":"block"}]
    assert publish(lab, endpoint, device, policy)[0] == 201
    binary = build_window(tmp_path)
    service, channel = compose(device, endpoint, tmp_path)
    with running(service), controlled_dns(service) as address:
        wait_until(lambda:service.quota.activity.outbox.collection_stamp() and service.quota.runtime.latest_version,
                   timeout=25)
        for index in range(11):
            image = binary.with_name(f"study{index:02}.exe")
            if index:
                shutil.copyfile(binary, image)
            observe_window(image, channel, service, address, index)
            print("Measured fixture", index, flush=True)
        wait_until(lambda:service.quota.activity.outbox.count() == 0, timeout=25)
    status, _, raw = read_page(endpoint, parent_api(device))
    assert status == 200 and "private." not in raw
    report = json.loads(raw)
    print("Seconds, queries, app rows, domain rows:", report["app_duration_sec"], report["domain_query_count"],
          len(report["top_apps"]), len(report["top_domains"]), flush=True)
    assert report["blocked_domains"] == [{"subject":"example.org", "blocked_count":1}]
    assert report["app_duration_sec"] >= 11 and report["domain_query_count"] == 12
    assert len(report["top_apps"]) == len(report["top_domains"]) == 10
    assert report["top_domains"][0] == {"subject":"subject00.com", "query_count":2}
    check_browser(endpoint, device, tmp_path, report)
