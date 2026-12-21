"""Parent decision over HTTPS with a synthetic authenticated picker response."""
import http.client
import uuid
from contextlib import closing
from urllib.parse import urlencode

from server.db import connect
from test_report_ui import CHILD_SESSION, read_page
from test_requests import SESSION, lab, base_lab, endpoint, device, create, decide, payload


def app_approval_form(lab, endpoint, ident, action, **extra):
    port, context = endpoint
    headers = {"Cookie": "session="+SESSION, "Origin": f"https://localhost:{port}",
               "Content-Type": "application/x-www-form-urlencoded"}
    fields = dict(csrf=lab[1].csrf(SESSION), expected_version="1", **extra)
    with closing(http.client.HTTPSConnection("localhost", port, context=context, timeout=5)) as conn:
        conn.request("POST", f"/ui/parent/requests/{ident}/{action}", urlencode(fields), headers)
        response = conn.getresponse()
        return response.status, response.read().decode()


def test_picker_and_parent_navigation_stay_out_of_child_requests(lab, endpoint, device):
    data = payload(device, "mistaken_block", "app", "study.exe")
    assert create(lab, endpoint, data)[0] == 200
    code, _, parent = read_page(endpoint, "/ui/parent/requests", SESSION)
    assert code == 200
    assert 'data-work-link="requests" aria-current="page"' in parent
    assert '/ui/dashboard-assets/workspace.css' in parent
    assert f'/requests/{data["request_id"]}/choose-app' in parent
    code, _, child = read_page(endpoint, "/ui/child/requests", CHILD_SESSION)
    assert code == 200 and "study.exe" in child
    assert all(item not in child for item in ("workspace.css", "workspace-rail", "/choose-app", "data-decision="))


def test_missing_app_requires_verified_picker(lab, endpoint, device, monkeypatch):
    from server.app_picker import ApplicationPicker
    from server.policy import Policies
    choice = str(uuid.uuid4())
    selected = {"name": "other.exe", "sha256": "b"*64}

    async def pick(self, target, key):
        assert target == device["device_id"]
        if key is None:
            return 200, {"apps": [{"id": choice, "label": "Study & Learn"}]}
        assert key == choice
        return 200, {"app": selected.copy()}

    monkeypatch.setattr(ApplicationPicker, "request", pick)
    data = payload(device, "mistaken_block", "app", "study.exe")
    ident = data["request_id"]
    assert create(lab, endpoint, data)[0] == 200
    assert decide(lab, endpoint, ident, version=1)[0] == 409
    status, page = app_approval_form(lab, endpoint, ident, "choose-app")
    assert status == 200 and choice in page and "Study &amp; Learn" in page
    approve = lambda: app_approval_form(lab, endpoint, ident, "approve-app",
                                        choice_id=choice, confirmation="yes")[0]
    assert approve() == 409
    selected["name"] = "Study.exe"
    selected["sha256"] = "a"*64
    assert approve() == 409
    selected["sha256"] = "b"*64
    assert approve() == 303
    assert approve() == 409
    with closing(connect(lab[0])) as db:
        policies = Policies(lab[0], lambda _: b"p"*32, b"s"*32)
        before, after = [policies.read_revision(db, device["device_id"], device["child_id"], v)
                         for v in (1, 2)]
        assert after["app_rules"] == before["app_rules"] + [{**selected, "action": "allow"}]
        assert db.execute("SELECT COUNT(*) FROM policy_version").fetchone() == (2,)


def test_picker_rechecks_policy_after_device_response(lab, endpoint, device):
    from concurrent.futures import ThreadPoolExecutor
    from test_application_picker import answer, pending_job
    from test_dashboard_policy import publish, draft

    data = payload(device, "mistaken_block", "app", "study.exe")
    ident = data["request_id"]
    assert create(lab, endpoint, data)[0] == 200
    choice = str(uuid.uuid4())
    with ThreadPoolExecutor(max_workers=1) as pool:
        listing = pool.submit(app_approval_form, lab, endpoint, ident, "choose-app")
        job = pending_job(endpoint, device)
        assert job["choice_id"] is None
        options = [{"id": choice, "label": "Study"}]
        assert answer(endpoint, device, {"request_id": job["request_id"], "apps": options})[0] == 200
        assert choice in listing.result()[1]
        approval = pool.submit(app_approval_form, lab, endpoint, ident, "approve-app",
                               choice_id=choice, confirmation="yes")
        job = pending_job(endpoint, device)
        assert job["choice_id"] == choice
        assert publish(lab, endpoint, device, draft(1))[0] == 201
        app = {"name": "study.exe", "sha256": "c"*64}
        assert answer(endpoint, device, {"request_id": job["request_id"], "app": app})[0] == 200
        assert approval.result()[0] == 409
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT status FROM child_request WHERE id=?", (ident,)).fetchone() == ("pending",)
        assert db.execute("SELECT COUNT(*) FROM policy_version").fetchone() == (2,)
