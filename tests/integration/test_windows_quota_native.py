"""Actual Win32 APIs, Tk UI, authenticated IPC and real-time synthetic Lab accounting."""
import os
import sys
import threading
import time
import uuid
from collections import deque
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor

import pytest

from agent.service.ipc import caller
from agent.service.quota_ipc import QuotaPipeClient
from agent.service.runtime import ServiceRuntime
from agent.storage.acl import own_created_objects,private_directory
from agent.storage.keys import load_key
from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox
from agent.time.windows_session import WindowsSampler,read_idle,visible_window,foreground_in_scope,session_active
from agent.tray.quota import QuotaPanel,quota_text
from tools.scm_lab.quota_runtime import build_quota
from test_enrollment import lab as base_lab,endpoint,enrolled
from test_quota_live import lab,SIGN,SERVER_STORAGE
from test_propagation import candidate,transport
from server.policy import Policies
from test_commands import payload,submit,status
from agent.sync.commands import CommandClient
from tools.lab_tls import certificate_pin
from quota_timing import read_counter, stopwatch_error, Latency

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1",
                               reason="explicit Windows synthetic Lab only")


@pytest.fixture
def window():
    import tkinter as tk

    root = tk.Tk()
    root.title("OpenGuard Kids - visible authorized Lab")
    root.geometry("660x320")
    root.update()
    try:
        yield root
    finally:
        root.destroy()


def test_native_foreground_idle_and_hidden_window(window):
    sampler = WindowsSampler(window.winfo_id())
    assert type(foreground_in_scope(caller())) is bool
    assert type(session_active(caller()[1])) is bool
    assert 0<=read_idle()<=300
    first = sampler.read()
    assert first["visible"] is True
    assert 0<=first["idle_sec"]<=300
    window.withdraw()
    window.update()
    hidden = sampler.read()
    assert hidden["visible"] is False and not hidden["foreground"]


class VisibleLabSignal:
    """Deterministic active fixture with real window visibility; no injected input."""
    def __init__(self,hwnd):
        self.hwnd = hwnd

    def read(self):
        visible = visible_window(self.hwnd)
        return {"visible":visible,"foreground":visible,"locked":False,"idle_sec":0,
                "sampled_ns":time.monotonic_ns()}


def wait_ui(window,predicate,timeout=15,*,stage="unspecified",diagnostic=None):
    deadline = time.monotonic()+timeout
    while time.monotonic()<deadline:
        window.update()
        if predicate():
            print("Native quota stage PASS: "+stage,flush=True)
            return
        time.sleep(0.02)
    if diagnostic is not None:
        try:
            diagnostic()
        except Exception as error:
            print("Native diagnostic unavailable: "+type(error).__name__,flush=True)
    pytest.fail("native quota stage timeout: "+stage,pytrace=False)


@contextmanager
def running(service):
    stop,ready = threading.Event(),threading.Event()
    errors = []

    def run():
        try:
            service.run(stop,ready)
        except Exception as error:
            errors.append((type(error).__name__,str(error)))
            ready.set()

    worker = threading.Thread(target=run)
    worker.start()
    try:
        assert ready.wait(10) and not errors
        yield
    finally:
        stop.set()
        worker.join(22)
        assert not worker.is_alive() and not errors, errors


def compose_service(lab,endpoint,tmp_path,*,app_rules=None,domain_rules=None,dns_upstream=None):
    device = enrolled(lab,endpoint)
    policy = candidate(device,1)
    policy["quota"] = {"weekday_sec":61,"weekend_sec":61}
    if app_rules is not None:
        policy["app_rules"] = app_rules
    if domain_rules is not None:
        policy["domain_rules"] = domain_rules
    Policies(lab[0],lambda _:SIGN,SERVER_STORAGE).publish(policy)
    wire = transport(endpoint,tmp_path)
    state = private_directory(tmp_path/"private")
    key = load_key(state,"activity",initialize=True)
    outbox = Outbox(state/"outbox.db",device["device_id"],device["child_id"],key,
                    ("school.test",),synthetic=True)
    sid,session = caller()
    quota = build_quota(state,device,wire,session,True)
    # Synthetic active signal acceptance is not native desktop/user activity.
    quota.active = lambda value:value==session
    root = tmp_path/"certs"
    commands = CommandClient(f"wss://localhost:{endpoint[0]}/commands",root/"ca.pem",
                             certificate_pin(root).hex(),quota.runtime.engine.journal)
    name = "ogk-report-"+uuid.uuid4().hex
    from agent.dns.service import DnsService
    dns = DnsService(dns_upstream,quota.domain_state,synthetic=True) if dns_upstream else None
    service = ServiceRuntime(EventSync(wire,outbox),wire,lambda:device["access_token"],
                             name,sid,session,0.1,quota=quota,command_client=commands,dns=dns)
    return device,name,quota,service


def parent_receipt(lab,endpoint,data):
    assert submit(lab,endpoint,data)[0]==202
    deadline = time.monotonic()+8
    while time.monotonic()<deadline:
        code,value = status(endpoint,data["command_id"])
        assert code==200
        if value["status"]!="queued":
            assert value["status"]=="applied", ("command terminal status",data["kind"],value["status"])
            assert value["receipt"]["mode"]=="synthetic"
            return value["receipt"]
        time.sleep(0.1)
    pytest.fail("command ACK missing: "+data["kind"],pytrace=False)


def command_diagnostic(panel,quota):
    # Synthetic test-only fields; no activity subjects, tokens or raw samples.
    service=quota.status()
    tray=panel.view
    with quota.runtime.lock:
        stamp=quota.runtime.engine.clock.read()
        journal=quota.runtime.engine.journal.state()
        lag=None if stamp is None else max(0,journal["last_time"]-stamp[0])
    print(f"Native command timeout: service={service['mode']}/{service['reason']} "
          f"tray={tray['mode']}/{tray['reason']} trusted_clock_behind_us={lag} "
          f"bonus_sec={journal['bonus_sec']} panel_inflight={panel.future is not None}",flush=True)


def wait_command_view(window,panel,quota,kind,reason):
    """Keep Tk responsive while observing the real service and Tray agreement."""
    history=deque(maxlen=16)
    deadline=time.monotonic()+5
    future=None
    next_read=0

    def read_service():
        view=quota.status()
        return time.monotonic(),view

    def agreed():
        nonlocal future,next_read
        now=time.monotonic()
        if future is None:
            if now>=next_read:
                future=worker.submit(read_service)
            return False
        if not future.done():
            return False
        observed,service=future.result()
        future=None
        now=time.monotonic()
        next_read=now+0.1
        tray=panel.view
        history.append((service["mode"],service["reason"],tray["mode"],tray["reason"],
                        round(now-observed,3)))
        return (now<deadline and 0<=now-observed<0.9 and service["reason"]==reason
                and tray["reason"]==reason and panel.timer.cget("text")!="--:--")

    def diagnostic():
        # No DB or lock wait on the UI owner, even on timeout.
        print("Command convergence (service mode/reason, Tray mode/reason, read age s): "
              +str(list(history)),flush=True)
        print(f"Command convergence final: tray={panel.view['mode']}/{panel.view['reason']} "
              f"service_read_pending={future is not None and not future.done()}",flush=True)

    with ThreadPoolExecutor(max_workers=1) as worker:
        wait_ui(window,agreed,timeout=5,stage=kind+" service and Tray",diagnostic=diagnostic)


def issue_command(lab,endpoint,device,window,panel,quota,kind,reason):
    data = payload(device,kind)
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=1) as worker:
        future = worker.submit(parent_receipt,lab,endpoint,data)
        wait_ui(window,future.done,timeout=10,stage=kind+" parent receipt")
        receipt = future.result()
    assert receipt["manual_locked"]==(reason=="manual")
    assert receipt["added_sec"]==(900 if kind=="add15" else 0)
    wait_command_view(window,panel,quota,kind,reason)
    assert panel.status.cget("text")==quota_text(panel.view)[1]
    assert panel.timer.cget("text")==quota_text(panel.view)[0]
    print(f"Native quota command {kind}: ACK and UI in {time.monotonic()-start:.3f}s",flush=True)


def stopwatch(window,quota,metrics):
    store = quota.runtime.engine.store
    before = read_counter(store)
    wait_ui(window,lambda:time.monotonic()-before.midpoint>=20,
            timeout=24,stage="20s stopwatch")
    after = read_counter(store)
    elapsed,measured,worst_error = stopwatch_error(before,after)
    print(f"Real stopwatch, synthetic active signal: elapsed={elapsed:.3f}s measured={measured}s absolute_error={abs(measured-elapsed):.3f}s upper_error={worst_error:.3f}s",flush=True)
    for label,reading in (("start",before),("end",after)):
        print(label+" counter read: "+reading.latencies(),flush=True)
    for label,metric in metrics.items():
        print(label+" timing (whole exercise): "+metric.summary(),flush=True)
    assert elapsed>=20
    assert worst_error<=2


def exercise(window,panel,quota,lab,endpoint,device,metrics):
    wait_ui(window,lambda:panel.timer.cget("text")!="--:--" and quota.eligible(),stage="first confirmed visible quota")
    wait_ui(window,lambda:"1 phút" in panel.warning.cget("text"),stage="one-minute warning")
    issue_command(lab,endpoint,device,window,panel,quota,"lock","manual")
    locked_remaining = panel.view["remaining_sec"]
    issue_command(lab,endpoint,device,window,panel,quota,"add15","manual")
    wait_ui(window,lambda:panel.view["remaining_sec"]==locked_remaining+900,stage="ADD15 countdown",diagnostic=lambda:command_diagnostic(panel,quota))
    assert quota.runtime.engine.journal.state()["bonus_sec"]==900
    issue_command(lab,endpoint,device,window,panel,quota,"unlock","quota_available")
    stopwatch(window,quota,metrics)
    window.withdraw()
    wait_ui(window,lambda:panel.timer.cget("text")=="--:--" and not quota.eligible(),stage="hidden UI and expired lease")
    previous = quota.runtime.engine.store.snapshot()["used_sec"]
    deadline = time.monotonic()+1.3
    wait_ui(window,lambda:time.monotonic()>=deadline,timeout=3,stage="hidden session no charge")
    assert quota.runtime.engine.store.snapshot()["used_sec"]==previous


def test_native_service_quota_panel_and_real_stopwatch(lab,endpoint,tmp_path,window):
    with own_created_objects():
        device,name,quota,service = compose_service(lab,endpoint,tmp_path)
        metrics = {"sampler":Latency(),"quota IPC":Latency()}
        quota.tick = metrics["sampler"].wrap(quota.tick)
        with running(service):
            client = QuotaPipeClient(name+"-quota",os.getpid())
            panel = QuotaPanel(window,metrics["quota IPC"].wrap(client.observe),
                               VisibleLabSignal(window.winfo_id()))
            panel.frame.pack(fill="x")
            try:
                exercise(window,panel,quota,lab,endpoint,device,metrics)
            finally:
                panel.frame.destroy()

def test_command_convergence_keeps_ui_pumping_during_service_read(monkeypatch):
    """The acceptance observer itself must never stop the session heartbeat."""
    from types import SimpleNamespace
    from agent.time.quota import safe_stop

    owner=threading.get_ident()
    reading,progress=threading.Event(),threading.Event()
    calls=[]
    view={**safe_stop("manual"),"mode":"restricted","restricted":True,"remaining_sec":123}

    def status_read():
        reading.set()
        if not progress.wait(1):
            pytest.fail("RED: command convergence blocked the UI owner",pytrace=False)
        assert threading.get_ident()!=owner
        return view.copy()

    def update():
        if reading.is_set():
            progress.set()

    def receipt(*args):
        calls.append("one command")
        return {"manual_locked":True,"added_sec":0}

    monkeypatch.setitem(globals(),"payload",lambda *args:{"kind":"lock"})
    monkeypatch.setitem(globals(),"parent_receipt",receipt)
    timer,status_text,_=quota_text(view)
    panel=SimpleNamespace(view=view,timer=SimpleNamespace(cget=lambda _:timer),
                          status=SimpleNamespace(cget=lambda _:status_text))
    issue_command(None,None,None,SimpleNamespace(update=update),panel,
                  SimpleNamespace(status=status_read),"lock","manual")
    assert calls==["one command"] and progress.is_set()

@pytest.mark.parametrize("service_reason,tray_reason",[
    ("quota_available","manual"),("manual","quota_available"),
])
def test_command_convergence_requires_both_service_and_tray(monkeypatch,service_reason,tray_reason):
    from types import SimpleNamespace
    from agent.time.quota import safe_stop

    # An accelerated monotonic deadline here only tests the observer's negative
    # path; the actual Windows command acceptance retains its original five seconds.
    view={**safe_stop(service_reason),"mode":"restricted","remaining_sec":123}
    tray={**view,"reason":tray_reason}
    panel=SimpleNamespace(view=tray,timer=SimpleNamespace(cget=lambda _:"02:03"))
    quota=SimpleNamespace(status=lambda:view)
    real_wait=wait_ui
    observed=[]
    def short_wait(window,predicate,timeout=15,**kwargs):
        observed.append(timeout)
        return real_wait(window,predicate,timeout=0.3,**kwargs)
    monkeypatch.setitem(globals(),"wait_ui",short_wait)
    with pytest.raises(pytest.fail.Exception,match="lock service and Tray"):
        wait_command_view(SimpleNamespace(update=lambda:None),panel,quota,"lock","manual")
    assert observed==[5]
