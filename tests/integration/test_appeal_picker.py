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
    assert 'data-work-link="requests"' not in parent and 'id="queue-badge"' not in parent
    assert all(f'data-work-link="{key}"' in parent for key in ("overview", "profiles", "policy", "reports"))
    assert 'id="request-notifications"' in parent and 'id="request-content"' in parent
    assert '/ui/dashboard-assets/workspace.css' in parent
    assert "/choose-app" not in parent and "SHA-256" not in parent
    assert 'data-decision="grant"' not in parent and 'data-decision="deny"' in parent
    assert "Cần gửi lại từ thiết bị" in parent and "Đang chờ phụ huynh" not in parent
    assert "Giữ chặn" in parent and "mở lại ứng dụng" in parent
    code, _, child = read_page(endpoint, "/ui/child/requests", CHILD_SESSION)
    assert code == 200 and "study.exe" in child
    assert "Cần gửi lại từ thiết bị" in child and "Đang chờ phụ huynh" not in child
    assert all(item not in child for item in ("workspace.css", "workspace-rail", "/choose-app", "data-decision="))


def test_existing_policy_still_allows_app_approval_without_attachment(lab, endpoint, device):
    data = payload(device, "mistaken_block", "app", "game.exe")
    assert create(lab, endpoint, data)[0] == 200
    code, _, parent = read_page(endpoint, "/ui/parent/requests", SESSION)
    assert code == 200 and 'data-decision="grant"' in parent
    assert "Cần gửi lại từ thiết bị" not in parent
    code, _, child = read_page(endpoint, "/ui/child/requests", CHILD_SESSION)
    assert code == 200 and "Đang chờ phụ huynh" in child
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
    code, error = app_approval_form(lab, endpoint, ident, "decision", decision="grant",
                                    confirmation="yes", appeal="app")
    assert code == 409 and "gửi yêu cầu từ thông báo mới" in error and "choose-app" not in error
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


def test_automatic_app_grant(lab, endpoint, device, tmp_path):
    from agent.sync.outbox import Outbox
    from agent.sync.request_source import ChildRequestSource
    from server.policy import Policies
    from test_offline_sync import wire
    name = "cloudsetupchecks.exe"
    data = payload(device, "mistaken_block", "app", name)
    assert create(lab, endpoint, dict(data, app_sha256="c"*64))[0] == 400
    scope = Outbox(tmp_path/"app.db", device["device_id"], device["child_id"], b"o"*32, (), synthetic=True)
    source = ChildRequestSource(wire(endpoint, tmp_path), lambda: device["access_token"], scope)
    from agent.policy.app_rules import AppIdentity, AppDecision
    from agent.service.runtime import ServiceRuntime
    from agent.sync.appeal_identity import RecentBlocks
    from unittest.mock import Mock
    runtime = Mock(recent_blocks=RecentBlocks())
    runtime._application_scope.return_value = 1
    runtime._stop.is_set.return_value = False
    runtime.quota.parent_application_decision.return_value = AppDecision("block", "quota_exhausted")
    ServiceRuntime._parent_app_decision(runtime, AppIdentity(name, "c"*64, "ordinary"))
    source.app_digest = lambda subject: runtime.recent_blocks.lookup(subject, 1)
    data.pop("device_id")
    receipt = source.submit(data)
    assert receipt["status"] == "accepted" and "c"*64 not in str(receipt)
    assert source.submit(data) == receipt
    source.app_digest = lambda _: "d"*64
    assert source.submit(data)["status"] == "rejected"
    ident = data["request_id"]
    assert app_approval_form(lab, endpoint, ident, "decision", decision="grant", confirmation="yes", appeal="app")[0] == 303
    with closing(connect(lab[0])) as db:
        policies = Policies(lab[0], lambda _: b"p"*32, b"s"*32)
        after = policies.read_revision(db, device["device_id"], device["child_id"], 2)
        from server.request_views import request_key, row_for, subject_value
        from server.events import Events
        key = request_key(Events(lab[0], b"v"*32, ("game.test", "school.test")))
        assert subject_value(row_for(db, ident), key) == {"type": "app", "value": name}
        assert after["app_rules"][-1] == dict(name=name, sha256="c"*64, action="allow")


def test_simple_parent_controls():
    from server.request_pages import parent_actions
    html = parent_actions(dict(request_id="a", device_id="d", current_version=1,
                               kind="mistaken_block", subject_type="app", subject="cloudsetupchecks.exe"), "csrf")
    assert "choose-app" not in html and "SHA-256" not in html
    assert "Cho phép ứng dụng" in html and "Giữ chặn" in html


def test_recent_block_scope():
    from agent.sync.appeal_identity import RecentBlocks
    from agent.policy.app_rules import AppIdentity
    now = [0]
    cache = RecentBlocks(lambda: now[0])
    app = AppIdentity("Example.exe", "c"*64, "ordinary")
    cache.remember(app, 1)
    assert cache.lookup("example.exe", 1) == app.sha256
    cache.remember(AppIdentity(app.name, "d"*64, "ordinary"), 1)
    assert cache.lookup("example.exe", 1) is None
    cache.remember(AppIdentity("other.exe", "e"*64, "ordinary"), 1)
    now[0] = 31
    assert cache.lookup("other.exe", 1) is None
    assert cache.lookup("example.exe", 1) is None
    cache.remember(app, 1)
    assert cache.lookup("example.exe", 2) is None
