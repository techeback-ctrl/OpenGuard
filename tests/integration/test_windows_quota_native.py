"""Actual Win32 APIs, Tk UI, authenticated IPC and real-time synthetic Lab accounting."""
import os
import sys
import threading
import time
import uuid
from contextlib import contextmanager

import pytest

from agent.service.ipc import caller
from agent.service.quota_ipc import QuotaPipeClient
from agent.service.runtime import ServiceRuntime
from agent.storage.acl import own_created_objects,private_directory
from agent.storage.keys import load_key
from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox
from agent.time.windows_session import WindowsSampler,read_idle,visible_window,foreground_in_scope,session_active
from agent.tray.quota import QuotaPanel
from tools.scm_lab.quota_runtime import build_quota
from test_enrollment import lab as base_lab,endpoint,enrolled
from test_quota_live import lab,SIGN,SERVER_STORAGE
from test_propagation import candidate,transport
from server.policy import Policies
from test_commands import payload,submit,status
from agent.sync.commands import CommandClient
from tools.lab_tls import certificate_pin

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


def wait_ui(window,predicate,timeout=15):
    deadline = time.monotonic()+timeout
    while time.monotonic()<deadline:
        window.update()
        if predicate():
            return
        time.sleep(0.02)
    pytest.fail("native quota UI/IPC state not reached",pytrace=False)


@contextmanager
def running(service):
    stop,ready = threading.Event(),threading.Event()
    errors = []

    def run():
        try:
            service.run(stop,ready)
        except Exception as error:
            errors.append(type(error).__name__)
            ready.set()

    worker = threading.Thread(target=run)
    worker.start()
    try:
        assert ready.wait(10) and not errors
        yield
    finally:
        stop.set()
        worker.join(22)
        assert not worker.is_alive() and not errors


def compose_service(lab,endpoint,tmp_path):
    device = enrolled(lab,endpoint)
    policy = candidate(device,1)
    policy["quota"] = {"weekday_sec":61,"weekend_sec":61}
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
    service = ServiceRuntime(EventSync(wire,outbox),wire,lambda:device["access_token"],
                             name,sid,session,0.1,quota=quota,command_client=commands)
    return device,name,quota,service


def issue_command(lab,endpoint,device,window,quota,kind,reason):
    data = payload(device,kind)
    assert submit(lab,endpoint,data)[0]==202
    wait_ui(window,lambda:quota.status()["reason"]==reason)
    wait_ui(window,lambda:status(endpoint,data["command_id"])[1]["status"]=="applied")


def exercise(window,panel,quota,lab,endpoint,device):
    wait_ui(window,lambda:panel.timer.cget("text")!="--:--")
    wait_ui(window,lambda:"1 phút" in panel.warning.cget("text"))
    issue_command(lab,endpoint,device,window,quota,"lock","manual")
    issue_command(lab,endpoint,device,window,quota,"add15","manual")
    assert quota.runtime.engine.journal.state()["bonus_sec"]==900
    issue_command(lab,endpoint,device,window,quota,"unlock","quota_available")
    start = time.monotonic()
    used = quota.runtime.engine.store.snapshot()["used_sec"]
    wait_ui(window,lambda:time.monotonic()-start>=20,timeout=24)
    measured = quota.runtime.engine.store.snapshot()["used_sec"]-used
    elapsed = time.monotonic()-start
    print(f"Real stopwatch, synthetic active signal: elapsed={elapsed:.3f}s measured={measured}s")
    assert abs(measured-elapsed)<=2
    window.withdraw()
    wait_ui(window,lambda:panel.timer.cget("text")=="--:--")
    previous = quota.runtime.engine.store.snapshot()["used_sec"]
    deadline = time.monotonic()+1.3
    wait_ui(window,lambda:time.monotonic()>=deadline,timeout=3)
    assert quota.runtime.engine.store.snapshot()["used_sec"]==previous


def test_native_service_quota_panel_and_real_stopwatch(lab,endpoint,tmp_path,window):
    with own_created_objects():
        device,name,quota,service = compose_service(lab,endpoint,tmp_path)
        with running(service):
            client = QuotaPipeClient(name+"-quota",os.getpid())
            panel = QuotaPanel(window,client.observe,VisibleLabSignal(window.winfo_id()))
            panel.frame.pack(fill="x")
            try:
                exercise(window,panel,quota,lab,endpoint,device)
            finally:
                panel.frame.destroy()
