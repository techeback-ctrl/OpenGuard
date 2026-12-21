"""Actual Windows UI pairing over setup pipe, private vault and integrated runtime."""
import os
import gc
import threading
import time
import sys
import uuid
from collections import deque
from types import SimpleNamespace
from concurrent.futures import ThreadPoolExecutor

import pytest

from agent.policy.app_controller import AppOutcome
from agent.service.ipc import caller,ReportPipeClient
from agent.service.setup_ipc import SetupClient
from agent.service.product import ProductRuntime
from agent.service.quota_ipc import QuotaPipeClient
from agent.service.request_ipc import RequestPipeClient
from agent.service.audit_ipc import AuditPipeClient
from agent.service.child_web_ipc import ChildWebPipeClient
from agent.storage.acl import own_created_objects
from agent.tray.product import ProductWindow
from agent.tray.child_dashboard import DashboardWindow
from agent.tray.setup import SetupPanel
from agent.tray.reports import ReportPanel
from agent.tray.requests import RequestPanel
from test_enrollment import lab as base_lab,endpoint,issue
from test_requests import lab,DOMAINS
from test_agent_credentials import wire
from test_windows_quota_native import window,running,wait_ui

pytestmark=pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1",
                              reason="explicit hosted Windows synthetic Lab only")


class PanelFixture:
    """Inspect real Tk panels against this process's synthetic pipe, outside the SCM CLI."""
    def __init__(self, parent, clients):
        self.parent, self.clients, self.board = parent, clients, None
        self.device = None

    def bind_device(self, device):
        if self.device != device and self.child is not None:
            self.board.close()
        self.device = device

    def open(self):
        import tkinter as tk

        if self.device is None:
            return False
        if self.child is None:
            self.board = DashboardWindow(tk.Toplevel(self.parent), self.clients)
        else:
            self.child.lift()
        return True

    @property
    def child(self):
        if self.board is not None and not self.board.closed:
            return self.board.window
        return None

    def reap(self):
        return None


def fixture_clients(pipe):
    pid=os.getpid()
    return SimpleNamespace(setup=SetupClient(pipe+"-setup",pid),
        report=ReportPipeClient(pipe,pid),quota=QuotaPipeClient(pipe+"-quota",pid),
        requests=RequestPipeClient(pipe,pid),audit=AuditPipeClient(pipe,pid),
        web=ChildWebPipeClient(pipe,pid))


def test_dashboard_slow_initial_report_does_not_starve_other_tabs(window):
    import tkinter as tk
    import time
    from agent.service.audit_ipc import AuditReportPipe
    from shared.reporting import aggregate
    from test_windows_native import running_pipe

    pipe = "ogk-report-" + uuid.uuid4().hex
    calls = []
    now = 1796880000000000

    def report(period):
        calls.append(period)
        time.sleep(2.25)  # Longer than the existing 2s WaitNamedPipe limit.
        data = dict(aggregate([], [], None), next_expiry_utc=None, remaining_seconds=None)
        return dict(status="online", report=data, last_success=now, local_pending=0)

    def requests():
        calls.append("requests")
        return dict(status="online", requests=[], last_success=now)

    def audit(page):
        calls.append("audit")
        return dict(status="online", audit=dict(page=page, next_page=None, entries=[], server_time_utc=now))

    server = AuditReportPipe(pipe, *caller(), report, SimpleNamespace(read=requests), SimpleNamespace(read=audit))
    with own_created_objects(), running_pipe(server):
        board = DashboardWindow(tk.Toplevel(window), fixture_clients(pipe))
        try:
            panels = board.panels[:3]
            wait_ui(window, lambda: all(p.future is None for p in panels), stage="slow initial report")
            labels = ("Thời gian dùng ứng dụng", "Chưa có yêu cầu", "Chưa có thay đổi")
            assert all(label in panel.text.get("1.0", "end") for panel, label in zip(panels, labels))
            assert calls == ["day", "requests", "audit"]
        finally:
            board.close()


def test_visible_pairing_and_child_dashboard(lab,endpoint,tmp_path,window,monkeypatch):
    callback_errors=[]
    monkeypatch.setattr(window,"report_callback_exception",lambda *args:callback_errors.append(args[0].__name__))
    transport=wire(endpoint,tmp_path)
    pipe="ogk-report-"+uuid.uuid4().hex
    _,issued=issue(lab,endpoint)
    with own_created_objects():
        product=ProductRuntime(tmp_path/"product-private",transport,pipe,caller(),b"p"*32,DOMAINS,
                               initialize=True,synthetic=True)
        clients=fixture_clients(pipe)
        with running(product):
            ui=ProductWindow(window,clients,PanelFixture(window,clients))
            try:
                wait_ui(window,lambda:ui.setup.model["state"]=="unpaired" and ui.setup.future is None,stage="pairing UI")
                ui.setup.code.insert(0,issued["pairing_code"])
                ui.setup.pair()
                assert product.credentials.scope() is None
                ui.setup.consent.set(True)
                ui.setup.pair()
                wait_ui(window,lambda:ui.setup.model["paired"] and product.agent_ready.is_set(),stage="paired product runtime")
                wait_ui(window,lambda:ui.child_button.instate(("!disabled",)),stage="child dashboard entry")
                ui.child_button.invoke()
                assert ui.dashboard.child is not None and ui.dashboard.child!=window
                assert ui.setup.code.get()=="" and not ui.setup.consent.get()
                assert set(clients.setup.status())==set(ui.setup.model)
                wait_ui(window,lambda:clients.requests.list()["status"]=="online",stage="live child request source")
                wait_ui(window,lambda:clients.audit.read_audit(1)["status"]=="online",stage="live child audit source")
                assert len(ui.dashboard.board.panels)==3
                verify_web_handoff(window,ui,endpoint,pipe)
                exercise_child_windows(window,ui)
                assert ui.dashboard.child is None and window.winfo_viewable()
                window.withdraw()
                wait_ui(window,lambda:product.runtime.quota.status()["mode"]=="safe_stop",stage="hidden status releases Lab scope")
            finally:
                ui.dispose()
                assert ui.closed and ui.job is None and ui.icon.hwnd is None
                assert ui.setup.closed and ui.setup.future is None and ui.setup.consent is None
        assert product.phase=="stopped" and not product.runtime.running.is_set()
    assert not callback_errors,callback_errors




def verify_web_handoff(window,ui,endpoint,pipe):
    from test_child_web_session import redeem
    from test_parent_auth import request
    from shared.child_web import UNAVAILABLE

    assert ChildWebPipeClient(pipe,os.getpid()+1000).issue_web(True)==UNAVAILABLE
    assert ui.clients.web.issue_web(False)==UNAVAILABLE
    # Mount the web handoff only in this isolated test.
    from agent.tray.child_web import WebSessionPanel
    board=ui.dashboard.board
    notebook=board.panels[0].frame.master
    web=WebSessionPanel(notebook,ui.clients.web,executor=board.worker)
    board.panels.append(web)
    notebook.add(web.frame,text="Test")
    web.frame.master.select(web.frame)
    window.update()
    web.generate.invoke()
    wait_ui(window,lambda:bool(web.code.get()),stage="visible web ticket")
    ticket=web.code.get()
    assert len(ticket)==43 and web.url.cget("text").endswith("/ui/child/login")
    code,_,_,cookies=redeem(endpoint,ticket)
    assert code==303
    assert request(endpoint,"/child/requests",cookies={"session":cookies["session"].value})[0]==200
    assert redeem(endpoint,ticket)[0]==403
    web.frame.master.select(ui.dashboard.board.panels[0].frame)
    window.update()
    assert web.code.get()==""
    web.dispose()
    web.frame.destroy()
    board.panels.remove(web)
    print("Child web handoff: scoped native IPC, single-use HTTPS redemption and hidden-code clear PASS",flush=True)


def exercise_child_windows(window,ui):
    import win32gui
    import win32con

    first=ui.dashboard.child
    ui.child_button.invoke()
    assert ui.dashboard.child is first  # one child window, not a second instance
    first.destroy()  # native window teardown, not only the normal close path
    assert ui.dashboard.child is None
    ui.child_button.invoke()
    assert ui.dashboard.child is not None and ui.dashboard.child is not first
    reports,requests,*audit=ui.dashboard.board.panels
    ui.dashboard.board.close()
    assert reports.closed and requests.closed
    assert all(panel.closed and panel.future is None and panel.job is None for panel in audit)
    assert reports.period is None and requests.kind is None
    assert reports.future is None and requests.future is None
    assert reports.job is None and requests.job is None
    assert ui.dashboard.child is None and window.winfo_viewable()
    if ui.icon.ready:
        window.withdraw()
        # Send the documented callback only to our own fixture window.
        win32gui.SendMessage(ui.icon.hwnd,win32con.WM_USER+20,0,win32con.WM_LBUTTONUP)
        wait_ui(window,window.winfo_viewable,stage="notification restores status")
    else:
        assert not ui.icon.ready
        print("Notification Area shell unavailable; fail-safe branch only",flush=True)


def expect_owned_admission(window, service, identity, expected):
    """Probe actual owned gate while Tk keeps the short visibility lease alive."""
    deadline = time.monotonic() + 5
    stale = AppOutcome("not_restricted", "scope_unavailable")
    misses = 0
    with ThreadPoolExecutor(max_workers=1) as worker:
        while time.monotonic() < deadline:
            assert service.running.is_set(), "owned runtime unexpectedly stopped"
            future = worker.submit(service.lab_application_admission, identity)
            wait_ui(window, future.done, timeout=max(0, deadline-time.monotonic()),
                    stage="owned application gate result")
            outcome = future.result()
            if outcome == expected:
                print(f"Owned application gate: {outcome.state}/{outcome.reason}; "
                      f"scope unavailable probes={misses}", flush=True)
                return
            # An expired observation must release restrictions. Only that
            # explicit fail-safe result may be followed by a fresh probe.
            assert outcome == stale, ("wrong live application decision", expected, outcome)
            misses += 1
    pytest.fail(f"owned application gate did not reach {expected.state}/{expected.reason}; "
                f"scope unavailable probes={misses}", pytrace=False)


def test_owned_admission_probe_rejects_wrong_live_decision():
    state = threading.Event()
    state.set()
    service = SimpleNamespace(running=state, lab_application_admission=lambda _: AppOutcome(
        "not_restricted", "ordinary_allowed"))
    window = SimpleNamespace(update=lambda: None)
    with pytest.raises(AssertionError, match="wrong live application decision"):
        expect_owned_admission(window, service, object(), AppOutcome("launch_denied", "manual"))


def test_owned_admission_probe_requires_actual_fresh_denial():
    state = threading.Event()
    state.set()
    decisions = iter([AppOutcome("not_restricted", "scope_unavailable"),
                      AppOutcome("launch_denied", "manual")])
    service = SimpleNamespace(running=state, lab_application_admission=lambda _: next(decisions))
    window = SimpleNamespace(update=lambda: None)
    expect_owned_admission(window, service, object(), AppOutcome("launch_denied", "manual"))
    assert next(decisions, None) is None


def run_while_ui(window, operation, *args, stage, **kwargs):
    """Do not starve real Tk visibility IPC with synchronous Lab I/O."""
    with ThreadPoolExecutor(max_workers=1) as worker:
        future = worker.submit(operation, *args, **kwargs)
        wait_ui(window, future.done, timeout=5, stage=stage)
        return future.result()


def expect_dns(window, dns, name, expected, *args, **kwargs):
    from dns_fixture import ask

    answer = run_while_ui(window, ask, dns, name, *args, stage="owned DNS response", **kwargs)
    assert answer.header.rcode == expected


def wait_eligible(window, quota, panel):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if (run_while_ui(window, quota.eligible, stage="read command eligibility")
                and panel.view["mode"] == "allowed"):
            return
    pytest.fail("integrated quota policy never became eligible", pytrace=False)


def trace_leases(monkeypatch):
    """Capture the actual bound command worker callback before service startup."""
    from agent.sync.command_journal import CommandLease
    from agent.time.managed_quota import ManagedQuota

    history = deque(maxlen=12)
    original = ManagedQuota.command_lease

    def record(quota, stage, valid):
        sample = quota.sample
        age = None if sample is None else (quota.clock()-sample["sampled_ns"])//1_000_000
        history.append((stage, valid, age, quota.blocked, quota.sleeping,
                        quota.runtime.engine.clock.anchor is not None))
        return valid

    def observed(quota):
        lease = original(quota)
        record(quota, "initial", isinstance(lease, CommandLease))
        if not isinstance(lease, CommandLease):
            return lease
        return CommandLease(lambda: record(quota, "commit", lease.current()))

    monkeypatch.setattr(ManagedQuota, "command_lease", observed)
    return history


def verify_owned_gates(lab,endpoint,scope,window,product,panel):
    from dnslib import RCODE,QTYPE
    from agent.policy.app_rules import AppIdentity
    from test_windows_quota_native import issue_command

    service=product.runtime
    quota=service.quota
    ordinary=AppIdentity("ordinary.exe","b"*64,"ordinary")
    safety=AppIdentity("school.exe","c"*64,"school")
    dns=service.dns.endpoint
    wait_eligible(window,quota,panel)
    expect_owned_admission(window, service, ordinary, AppOutcome("not_restricted", "ordinary_allowed"))
    expect_dns(window,dns,"ordinary.test",RCODE.NOERROR)
    verify_activity_source(service,window)
    issue_command(lab,endpoint,scope,window,panel,quota,"lock","manual")
    expect_owned_admission(window, service, ordinary, AppOutcome("launch_denied", "manual"))
    expect_owned_admission(window, service, safety, AppOutcome("not_restricted", "nt6_or_safety"))
    expect_dns(window,dns,"ordinary.test",RCODE.REFUSED)
    expect_dns(window,dns,"school.test",RCODE.NOERROR,QTYPE.AAAA,tcp=True)
    issue_command(lab,endpoint,scope,window,panel,quota,"unlock","quota_available")
    expect_owned_admission(window, service, ordinary, AppOutcome("not_restricted", "ordinary_allowed"))
    expect_dns(window,dns,"ordinary.test",RCODE.NOERROR,tcp=True)
    verify_activity_delivery(product,window)
    window.withdraw()
    wait_ui(window,lambda:not quota.eligible(),stage="integrated scope loss")
    assert service.lab_application_admission(ordinary)==AppOutcome("not_restricted", "scope_unavailable")
    expect_dns(window,dns,"game-01.games.test",RCODE.NOERROR)
    return dns,ordinary



def verify_activity_source(service,window):
    from dnslib import DNSRecord,RCODE

    quota=service.quota
    def activity_ready():
        return quota.activity.outbox.collection_stamp() is not None and quota.activity_policy() is not None

    wait_ui(window,lambda:run_while_ui(window,activity_ready,stage="read activity scope"),
            stage="trusted activity source scope")
    # Only the explicit owned fixture ingress attributes these queries.
    for name,expected in (("school.test",RCODE.NOERROR),("game.test",RCODE.REFUSED)):
        answer=run_while_ui(window,service.lab_dns_query,DNSRecord.question(name).pack(),
                            stage="owned activity query")
        assert DNSRecord.parse(answer).header.rcode==expected


def verify_activity_delivery(product,window):
    report=ReportPipeClient(product.pipe,os.getpid())
    audit=AuditPipeClient(product.pipe,os.getpid())
    def delivered():
        data=run_while_ui(window,report.read,"day",stage="owned report response")
        if data["status"]!="online" or not data["report"]:
            return False
        view=data["report"]
        return view["domain_query_count"]>=1 and view["blocked_domain_count"]>=1 and view["blocked_app_count"]>=1
    wait_ui(window,delivered,stage="owned runtime events in synchronized report")
    model=run_while_ui(window,audit.read_audit,1,stage="owned audit response")
    assert model["status"]=="online"
    assert any(row["kind"]=="policy" for row in model["audit"]["entries"])
    assert AuditPipeClient(product.pipe,os.getpid()+1000).read_audit(1)["status"]=="unavailable"


def test_paired_product_runtime_shares_quota_app_dns_and_wss(lab,endpoint,tmp_path,window,monkeypatch):
    from agent.dns.listener import listening
    from agent.tray.quota import QuotaPanel
    from dns_fixture import Resolver
    from test_dns_service import assert_closed
    from test_dashboard_policy import draft,publish
    from test_windows_quota_native import VisibleLabSignal
    from activity_pipeline_trace import trace_activity_pipeline

    dump_activity = trace_activity_pipeline(monkeypatch)
    transport=wire(endpoint,tmp_path)
    pipe="ogk-report-"+uuid.uuid4().hex
    with listening(Resolver().handle) as upstream,own_created_objects():
        product=ProductRuntime(tmp_path/"product-private",transport,pipe,caller(),b"p"*32,DOMAINS,
                               dns_upstream=upstream,initialize=True,synthetic=True)
        _,issued=issue(lab,endpoint)
        assert product.credentials.pair(issued["pairing_code"],True)["paired"]
        scope=product.credentials.scope()
        assert publish(lab,endpoint,scope,draft())[0]==201
        history=trace_leases(monkeypatch)
        with running(product):
            wait_ui(window,product.agent_ready.is_set,stage="product workers ready")
            quota=product.runtime.quota
            quota.active=lambda session:session==product.identity[1]
            panel=QuotaPanel(window,QuotaPipeClient(pipe+"-quota",os.getpid()).observe,
                             VisibleLabSignal(window.winfo_id()))
            panel.frame.pack(fill="x")
            try:
                dns,ordinary=verify_owned_gates(lab,endpoint,scope,window,product,panel)
            finally:
                dump_activity()
                print("Native command lease observations (stage, valid, age_ms, blocked, sleeping, anchor): "
                      +str(list(history)),flush=True)
                panel.frame.destroy()
        assert product.runtime.dns.endpoint is None
        assert product.runtime.lab_application_admission(ordinary).state=="not_restricted"
        assert_closed(dns)


def test_dispose_panels_with_inflight_ipc(window,monkeypatch):
    """Actual Tk teardown while plain-data worker results are still pending."""
    import tkinter as tk
    from agent.service.setup_ipc import UNAVAILABLE as SETUP
    from agent.service.ipc import UNAVAILABLE as REPORT
    from agent.sync.request_source import UNAVAILABLE as REQUEST

    errors=[]
    monkeypatch.setattr(window,"report_callback_exception",lambda *args:errors.append(args[0].__name__))
    release=threading.Event()
    entered=[threading.Event() for _ in range(3)]
    owner=threading.get_ident()

    def held(index,value):
        assert threading.get_ident()!=owner
        entered[index].set()
        if not release.wait(8):
            raise AssertionError("fixture release not received")
        return value.copy()

    child=tk.Toplevel(window)
    setup=SetupPanel(child,SimpleNamespace(status=lambda:held(0,SETUP)))
    report=ReportPanel(child,lambda _:held(1,REPORT))
    requests=RequestPanel(child,SimpleNamespace(list=lambda:held(2,REQUEST)))
    panels=(setup,report,requests)
    futures=[panel.future for panel in panels]
    try:
        wait_ui(window,lambda:all(event.is_set() for event in entered),stage="inflight IPC before UI teardown")
        child.destroy()
        assert all(panel.closed and panel.job is None and panel.future is None for panel in panels)
        assert setup.consent is None and report.period is None and requests.kind is None
    finally:
        release.set()
    wait_ui(window,lambda:all(future.done() for future in futures),stage="late worker replies after teardown")
    assert [future.result() for future in futures]==[SETUP,REPORT,REQUEST]
    gc.collect()
    window.update()
    assert not errors,errors

def test_owned_io_keeps_tk_owner_pumping_without_retry():
    """An owned I/O result must complete while the UI owner keeps observing."""
    main=threading.get_ident()
    progress=threading.Event()
    calls=[]

    def read():
        calls.append(threading.get_ident())
        assert calls[-1]!=main and progress.wait(2)
        return "actual result"

    window=SimpleNamespace(update=progress.set)
    assert run_while_ui(window,read,stage="controlled owned I/O")=="actual result"
    assert len(calls)==1
