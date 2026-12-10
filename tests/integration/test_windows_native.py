"""Actual Windows DPAPI, ACL, named pipe and visible Tk report integration.

Hosted Windows Server is a foundation target, never Windows 10/11 acceptance.
"""
import json
import os
import sqlite3
import subprocess
import sys
import threading
import time
import uuid
from contextlib import closing, contextmanager

import pytest

from agent.service.ipc import ReportPipe, ReportPipeClient, caller, report_request, UNAVAILABLE
from agent.service.runtime import ServiceRuntime
from agent.storage.acl import current_sid, private_directory, verify_private, own_created_objects
from agent.storage.crypto import protect_key, unprotect_key
from agent.storage.keys import load_key
from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox
from agent.tray.reports import ReportPanel
from test_enrollment import lab as base_lab, endpoint
from test_offline_sync import lab, device, DOMAINS, wire
from test_report_ui import seed

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1",
                               reason="explicit Windows synthetic Lab only")


@pytest.fixture(autouse=True)
def dedicated_process_owner():
    with own_created_objects():
        yield


def test_dpapi_roundtrip_restart_and_wrong_purpose(tmp_path):
    root = tmp_path/"private"
    key = load_key(root,"outbox",initialize=True)
    blob = (root/"outbox.dpapi").read_bytes()
    assert len(key)==32 and key not in blob
    assert load_key(root,"outbox")==key
    with pytest.raises(ValueError):
        unprotect_key(blob,"different")
    corrupted = blob[:-1]+bytes([blob[-1]^1])
    with pytest.raises(ValueError):
        unprotect_key(corrupted,"outbox")


def test_protected_storage_dacl_and_sqlite_wal(tmp_path):
    root = private_directory(tmp_path/"private")
    sid = current_sid()
    verify_private(root,sid,directory=True)
    key = load_key(root,"outbox",initialize=True)
    verify_private(root/"outbox.dpapi",sid)
    path = root/"activity.db"
    with closing(sqlite3.connect(path,isolation_level=None)) as db:
        assert db.execute("PRAGMA journal_mode=WAL").fetchone()[0]=="wal"
        db.execute("CREATE TABLE demo(value TEXT)")
        db.execute("INSERT INTO demo VALUES ('synthetic')")
        for name in ("activity.db","activity.db-wal","activity.db-shm"):
            verify_private(root/name,sid)
    with pytest.raises(ValueError):
        load_key(root,"missing",initialize=True)
    with pytest.raises(ValueError):
        private_directory(tmp_path)


def test_dpapi_encrypted_outbox_restart(tmp_path):
    root = tmp_path/"private"
    key = load_key(root,"activity",initialize=True)
    scope = {"device_id":"synthetic-device","child_id":"synthetic-child",
             "current_generation":0,"deleted_through":None,"server_time_utc":1796880000000000}
    stamp = scope["server_time_utc"]
    q = Outbox(root/"outbox.db",scope["device_id"],scope["child_id"],key,DOMAINS,
               synthetic=True,clock=lambda:0)
    q.reconcile(scope)
    value = {"ts":stamp,"device_id":scope["device_id"],"child_id":scope["child_id"],
             "type":"domain_query","subject":"school.test","duration_sec":None,"policy_id":"p"}
    q.enqueue(str(uuid.uuid4()),value,stamp)
    pending = q.prepare()
    q2 = Outbox(root/"outbox.db",scope["device_id"],scope["child_id"],load_key(root,"activity"),
                DOMAINS,synthetic=True,clock=lambda:0)
    q2.reconcile(scope)
    assert q2.prepare()==pending and q2.count()==1
    assert b"school.test" not in (root/"outbox.db").read_bytes()


@contextmanager
def running_pipe(server):
    stop,ready = threading.Event(),threading.Event()
    errors = []

    def serve():
        try:
            server.serve(stop,ready)
        except Exception as error:
            errors.append((type(error).__name__,getattr(error,'name',None)))
            ready.set()

    worker = threading.Thread(target=serve)
    worker.start()
    try:
        assert ready.wait(5) and not errors
        yield
    finally:
        stop.set()
        worker.join(12)
        assert not worker.is_alive() and not errors


def name():
    return "ogk-report-"+uuid.uuid4().hex


def test_pipe_cross_process_and_pid_verification():
    ident = caller()
    calls = []

    def provider(period):
        calls.append(period)
        return {**UNAVAILABLE,"status":"online"}

    pipe = name()
    with running_pipe(ReportPipe(pipe,*ident,provider)):
        assert ReportPipeClient(pipe,os.getpid()+1000).read("day")==UNAVAILABLE
        code = ("import json; from agent.service.ipc import ReportPipeClient; "
                f"print(json.dumps(ReportPipeClient({pipe!r},{os.getpid()}).read('week')))")
        proc = subprocess.run([sys.executable,"-c",code],capture_output=True,text=True,
                              timeout=15,check=True)
        assert json.loads(proc.stdout)["status"]=="online"
        assert calls==["week"]


def test_pipe_wrong_session_denied_without_provider():
    user,session = caller()
    pipe = name()

    def denied(_):
        pytest.fail("wrong Windows session reached provider")

    with running_pipe(ReportPipe(pipe,user,session+1,denied)):
        assert ReportPipeClient(pipe,os.getpid()).read("day")==UNAVAILABLE


def test_readonly_allowlist():
    ident = caller()

    def denied(_):
        pytest.fail("unauthorized operation reached provider")

    for message in ({"operation":"delete","period":"day"},
                    {"operation":"report","period":"day","child_id":"other"},
                    {"operation":"report","period":"all"}):
        assert report_request(message,ident,ident,denied)==UNAVAILABLE


def wait_widget(root,panel,expected):
    deadline = time.monotonic()+15
    while time.monotonic()<deadline:
        root.update()
        if expected in panel.text.get("1.0","end"):
            return
        time.sleep(0.03)
    pytest.fail("native report widget did not receive live model")


def test_native_service_report_window_live_api(lab,endpoint,device,tmp_path):
    import tkinter as tk

    transport,_ = seed(lab,endpoint,device,tmp_path)
    token = device["access_token"]
    key = load_key(tmp_path/"private","activity",initialize=True)
    outbox = Outbox(tmp_path/"private"/"outbox.db",device["device_id"],device["child_id"],key,
                    DOMAINS,synthetic=True)
    pipe = name()
    service = ServiceRuntime(EventSync(transport,outbox),transport,lambda:token,pipe,*caller(),0.05)
    stop,ready = threading.Event(),threading.Event()
    worker = threading.Thread(target=service.run,args=(stop,ready))
    worker.start()
    root = None
    try:
        assert ready.wait(5)
        root = tk.Tk()
        root.geometry("660x560")
        root.title("OpenGuard Kids Lab")
        panel = ReportPanel(root,ReportPipeClient(pipe,os.getpid()).read)
        panel.frame.pack(fill="both",expand=True)
        wait_widget(root,panel,"notepad.exe")
        assert root.winfo_viewable() and panel.text.cget("state")=="disabled"
        content = panel.text.get("1.0","end")
        assert "school.test" in content and token not in content
        assert "Truy vấn DNS: 2" in content
    finally:
        if root is not None:
            root.destroy()
        stop.set()
        worker.join(18)
        assert not worker.is_alive()
