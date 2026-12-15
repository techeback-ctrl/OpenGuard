"""T044/T049: native owned-window blocking and WSS/Quota integration.

Only disposable applications created by the test may receive a cooperative
close. Safety and out-of-scope controls are separate fixture processes.
"""
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

import pytest

from agent.policy.app_controller import AppController
from agent.policy.app_rules import AppIdentity,evaluate
from agent.service.quota_ipc import QuotaPipeClient
from agent.storage.acl import own_created_objects
from agent.tray.quota import QuotaPanel
from agent.tray.explanations import ExplanationPanel
from tools.app_lab.owned import fixture_identity,owned_window,executable_hash,foreground_owned,admitted_window
from test_enrollment import lab as base_lab,endpoint
from test_quota_live import lab
from test_windows_quota_native import window,compose_service,running,VisibleLabSignal,wait_ui,issue_command

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1"
    or os.getenv("GITHUB_ACTIONS")!="true",reason="explicit hosted Windows application Lab only")


def policy_rule(action):
    app = fixture_identity()
    return {"name":app.name,"sha256":app.sha256,"action":action}


def wait_admission(window,controller,identity,state):
    wait_ui(window,lambda:controller.admission(identity).state==state,stage="app admission "+state)


@contextmanager
def live_controller(lab,endpoint,tmp_path,window,action):
    with own_created_objects():
        device,name,quota,service = compose_service(lab,endpoint,tmp_path,app_rules=[policy_rule(action)])
        with running(service):
            client = QuotaPipeClient(name+"-quota",os.getpid())
            panel = QuotaPanel(window,client.observe,VisibleLabSignal(window.winfo_id()))
            panel.frame.pack(fill="x")
            notice = ExplanationPanel(window)
            notice.frame.pack(fill="x")
            try:
                wait_ui(window,lambda:panel.timer.cget("text")!="--:--" and quota.eligible(),
                        stage="app policy confirmed")
                yield device,quota,panel,notice,AppController(quota.application_decision,synthetic=True)
            finally:
                notice.frame.destroy()
                panel.frame.destroy()


def close_target(window,controller,target,notice,reason):
    wait_admission(window,controller,target.identity,"launch_denied")
    # Reconcile only the registered Lab child, with Tk event pumping intact.
    def attempt():
        result = controller.reconcile(target.identity,target)
        if result.state=="not_restricted":
            return None
        return result

    with ThreadPoolExecutor(max_workers=1) as worker:
        future = worker.submit(attempt)
        wait_ui(window,future.done,stage="owned application close")
        result = future.result()
        if result is None:
            wait_admission(window,controller,target.identity,"launch_denied")
            future = worker.submit(attempt)
            wait_ui(window,future.done,stage="fresh app decision")
            result = future.result()
    assert result is not None and result.state=="closed" and result.reason==reason
    assert target.process.poll()==0 and not target.running()
    notice.show(result)
    assert "đã đóng" in notice.heading.cget("text") and "phụ huynh" in notice.author.cget("text")
    print("Owned application exit verified: "+reason,flush=True)


def test_renamed_executable_hash_and_foreground_scope(tmp_path):
    renamed = tmp_path/"renamed-lab.exe"
    shutil.copyfile(sys.executable,renamed)
    identity = AppIdentity(renamed.name,executable_hash(renamed),"ordinary")
    assert identity.sha256==fixture_identity().sha256
    assert evaluate(identity,[policy_rule("block")],{"mode":"allowed"},authorized=True).mode=="block"
    with owned_window() as target:
        observed = foreground_owned([target])
        # Hosted desktop can legitimately focus another window; never claim
        # a positive match for an unregistered process.
        assert observed is None or observed==target.identity
        assert foreground_owned([]) is None
        assert target.running()
        print("Foreground owned-target observation: "+("matched" if observed else "outside registry"),flush=True)


def test_signed_app_block_and_safe_roles(lab,endpoint,tmp_path,window):
    # Ordinary fixture predates the activation of the signed blocking rule.
    with owned_window() as ordinary,owned_window("school") as school,owned_window("unknown") as outside:
        with live_controller(lab,endpoint,tmp_path,window,"block") as (_,quota,panel,notice,controller):
            close_target(window,controller,ordinary,notice,"app_rule")
            wait_admission(window,controller,ordinary.identity,"launch_denied")
            with admitted_window(controller) as (outcome,target):
                assert outcome.state=="launch_denied" and target is None
            assert controller.reconcile(school.identity,school).state=="not_restricted"
            assert controller.reconcile(outside.identity,outside).state=="not_restricted"
            assert school.running() and outside.running()
            window.withdraw()
            wait_ui(window,lambda:not quota.eligible(),stage="visibility lost")
            assert controller.admission(ordinary.identity).state=="not_restricted"
            assert school.running() and outside.running()


def test_wss_safe_lock_and_unlock_owned_apps(lab,endpoint,tmp_path,window):
    with live_controller(lab,endpoint,tmp_path,window,"allow") as (device,quota,panel,notice,controller):
        with owned_window("emergency") as safe,owned_window("unknown") as outside:
            with owned_window() as ordinary:
                wait_ui(window,lambda:quota.eligible() and quota.application_decision(ordinary.identity).mode=="allow",
                        stage="fresh active application scope")
                issue_command(lab,endpoint,device,window,panel,quota,"lock","manual")
                close_target(window,controller,ordinary,notice,"manual")
                wait_admission(window,controller,ordinary.identity,"launch_denied")
                with admitted_window(controller) as (outcome,target):
                    assert outcome.state=="launch_denied" and target is None
                assert controller.reconcile(safe.identity,safe).state=="not_restricted"
                assert safe.running() and outside.running()
            issue_command(lab,endpoint,device,window,panel,quota,"unlock","quota_available")
            wait_ui(window,lambda:quota.application_decision(fixture_identity()).mode=="allow",
                    stage="unlock restores ordinary admission")
            with admitted_window(controller) as (outcome,reopened):
                assert outcome.state=="not_restricted" and reopened is not None
                assert reopened.running() and safe.running() and outside.running()


def test_service_supervises_owned_windows_and_keeps_nt6(lab, endpoint, tmp_path, window):
    with own_created_objects():
        device, name, quota, service = compose_service(lab, endpoint, tmp_path)
        with running(service), owned_window() as ordinary, owned_window("school") as school, owned_window("unknown") as outside:
            client = QuotaPipeClient(name + "-quota", os.getpid())
            panel = QuotaPanel(window, client.observe, VisibleLabSignal(window.winfo_id()))
            notice = ExplanationPanel(window)
            panel.frame.pack(fill="x")
            notice.frame.pack(fill="x")
            try:
                wait_ui(window, lambda: quota.eligible() and panel.view["mode"] == "allowed",
                        stage="owned supervisor ready")
                with service.lab_watch_application(ordinary.identity, ordinary) as watched, service.lab_watch_application(school.identity, school):
                    assert ordinary.running() and school.running() and outside.running()
                    issue_command(lab, endpoint, device, window, panel, quota, "lock", "manual")
                    wait_ui(window, lambda: watched.outcome is not None,
                            stage="automatic registered app close")
                    assert watched.outcome.state == "closed" and watched.outcome.reason == "manual"
                    assert ordinary.process.poll() == 0 and school.running() and outside.running()
                    notice.show(watched.outcome)
                    assert "đã đóng" in notice.heading.cget("text")
                    assert "phụ huynh" in notice.author.cget("text")
                    issue_command(lab, endpoint, device, window, panel, quota, "add15", "manual")
                    assert quota.runtime.engine.journal.state()["bonus_sec"] == 900
                    wait_admission(window, service.app_controller, ordinary.identity, "launch_denied")
                    issue_command(lab, endpoint, device, window, panel, quota, "unlock", "quota_available")
                    wait_admission(window, service.app_controller, ordinary.identity, "not_restricted")
                    with admitted_window(service.app_controller) as (outcome, fresh):
                        assert outcome.state == "not_restricted" and fresh is not None and fresh.running()
                    assert school.running() and outside.running()
                print("Owned native supervision: LOCK exit, ADD15, UNLOCK launch and NT6 PASS", flush=True)
            finally:
                notice.frame.destroy()
                panel.frame.destroy()
