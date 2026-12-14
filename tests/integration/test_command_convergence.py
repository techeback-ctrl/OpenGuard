"""Synthetic acceptance-observer tests, independent of the Windows desktop."""
import threading

import pytest

import test_windows_quota_native as native
from agent.tray.quota import quota_text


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

    monkeypatch.setattr(native,"payload",lambda *args:{"kind":"lock"})
    monkeypatch.setattr(native,"parent_receipt",receipt)
    timer,status_text,_=quota_text(view)
    panel=SimpleNamespace(view=view,timer=SimpleNamespace(cget=lambda _:timer),
                          status=SimpleNamespace(cget=lambda _:status_text))
    native.issue_command(None,None,None,SimpleNamespace(update=update),panel,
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
    real_wait=native.wait_ui
    observed=[]
    def short_wait(window,predicate,timeout=15,**kwargs):
        observed.append(timeout)
        return real_wait(window,predicate,timeout=0.3,**kwargs)
    monkeypatch.setattr(native,"wait_ui",short_wait)
    with pytest.raises(pytest.fail.Exception,match="lock service and Tray"):
        native.wait_command_view(SimpleNamespace(update=lambda:None),panel,quota,"lock","manual")
    assert observed==[5]
