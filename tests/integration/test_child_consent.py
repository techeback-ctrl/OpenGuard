"""A child browser and the enrolled device must retain authority to read family data."""
import json
from contextlib import closing

import pytest

from server.db import connect
from server.device_auth import digest
from test_child_web_session import issue_ticket, redeem
from test_consent_reconnect import replace_receipt
from test_enrollment import SESSION, endpoint, enrolled, lab as base_lab
from test_parent_auth import request
from test_requests import create, device, lab, payload

CHILD_ROUTES = ("/ui/child/session", "/child/reports/day", "/ui/child/reports/week",
                "/child/audit/1", "/ui/child/audit/1", "/child/requests", "/ui/child/requests")
DEVICE_ROUTES = ("/events/report", "/events/report/day", "/events/report/week",
                 "/device/requests", "/device/audit/1")


def lose_consent(lab, device, cause):
    if cause == "tamper":
        replace_receipt(lab, device, "swapped")
        return
    with closing(connect(lab[0])) as db:
        if cause == "owner":
            db.execute("UPDATE child SET parent_id='p2' WHERE id=?", (device["child_id"],))
        else:
            db.execute("DELETE FROM enrollment_binding WHERE device_id=?", (device["device_id"],))


def open_session(endpoint, device):
    status, value = issue_ticket(endpoint, device)
    assert status == 200
    status, _, _, cookies = redeem(endpoint, value["ticket"])
    assert status == 303
    return cookies["session"].value


@pytest.mark.parametrize("cause", ["owner", "tamper", "missing"])
def test_no_new_ticket_without_current_enrollment(lab, endpoint, device, cause):
    lose_consent(lab, device, cause)
    code, body = issue_ticket(endpoint, device)
    assert code == 401
    assert body == {"error": "request rejected"}
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_web_ticket").fetchone() == (0,)


@pytest.mark.parametrize("cause", ["owner", "tamper", "missing"])
def test_recheck_at_redeem_without_rotating_session(lab, endpoint, device, cause):
    active = open_session(endpoint, device)
    status, issued = issue_ticket(endpoint, device)
    assert status == 200
    lose_consent(lab, device, cause)
    status, _, _, cookies = redeem(endpoint, issued["ticket"], previous=active)
    assert status == 403 and "session" not in cookies
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT session_id_digest,revoked_at FROM session WHERE child_id IS NOT NULL"
                          " AND revoked_at IS NULL").fetchall() == [(digest(active), None)]


@pytest.mark.parametrize("route", CHILD_ROUTES)
def test_recheck_before_each_child_read(lab, endpoint, device, route):
    session = {"session": open_session(endpoint, device)}
    assert request(endpoint, route, cookies=session)[0] == 200
    lose_consent(lab, device, "tamper")
    status, _, body, _ = request(endpoint, route, cookies=session)
    assert status == 403 and device["child_id"] not in body


@pytest.mark.parametrize("route", DEVICE_ROUTES)
def test_recheck_before_each_device_read(lab, endpoint, device, route):
    headers = {"Authorization": "Bearer " + device["access_token"]}
    assert request(endpoint, route, headers=headers)[0] == 200
    lose_consent(lab, device, "owner")
    status, _, body, _ = request(endpoint, route, headers=headers)
    assert status == 401
    assert json.loads(body) == {"error": "request rejected"}


def test_other_valid_device_does_not_authorize_the_original_browser(lab, endpoint, device):
    session = open_session(endpoint, device)
    other = enrolled(lab, endpoint)
    lose_consent(lab, device, "missing")
    assert create(lab, endpoint, payload(other), session=session)[0] == 403
    assert request(endpoint, "/parent/requests", cookies={"session": SESSION})[0] == 200
    other_session = open_session(endpoint, other)
    assert request(endpoint, "/child/requests", cookies={"session": other_session})[0] == 200
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_request").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM activity_event").fetchone() == (0,)


def test_session_can_still_logout_after_consent_loss(lab, endpoint, device):
    session = open_session(endpoint, device)
    lose_consent(lab, device, "missing")
    form = {"csrf": lab[1].csrf(session)}
    assert request(endpoint, "/auth/child/logout", method="POST", cookies={"session": session}, form=form)[0] == 303
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT revoked_at IS NOT NULL FROM session WHERE session_id_digest=?",
                          (digest(session),)).fetchone() == (1,)


def test_missing_verifier_denies_ticket_exchange_and_reads(lab, endpoint, device, monkeypatch):
    session = {"session": open_session(endpoint, device)}
    status, issued = issue_ticket(endpoint, device)
    assert status == 200
    monkeypatch.setattr(lab[2].state.child_web.events, "consent", None)
    assert redeem(endpoint, issued["ticket"])[0] == 403
    assert issue_ticket(endpoint, device)[0] == 401
    for route in CHILD_ROUTES:
        assert request(endpoint, route, cookies=session)[0] == 403
    for route in DEVICE_ROUTES:
        headers = {"Authorization": "Bearer " + device["access_token"]}
        assert request(endpoint, route, headers=headers)[0] == 401


def observe_decryption(module, opened, monkeypatch):
    original = module.open_json

    def decode(*args):
        opened.append(module.__name__)
        return original(*args)

    monkeypatch.setattr(module, "open_json", decode)


def test_denial_precedes_decryption_of_stored_subjects_and_audit(lab, endpoint, device, monkeypatch, tmp_path):
    from server import audit, report_details, request_views
    from test_offline_sync import batch, event, wire

    opened = []
    with closing(connect(lab[0])) as db:
        policy_id, = db.execute("SELECT policy_id FROM policy_version WHERE device_id=? AND version=1",
                                (device["device_id"],)).fetchone()
    query = event({**device, "policy_id": policy_id}, lab[1].clock(), "domain_query", "school.test")
    assert wire(endpoint, tmp_path).request("/events", device["access_token"], batch([query]))["accepted_count"] == 1
    data = payload(device, "mistaken_block", "domain", "game.test")
    assert create(lab, endpoint, data)[0] == 200
    session = {"session": open_session(endpoint, device)}
    modules = (audit, report_details, request_views)
    for module in modules:
        observe_decryption(module, opened, monkeypatch)
    for status in (200, 403):
        for route in ("/child/reports/day", "/child/audit/1", "/child/requests"):
            assert request(endpoint, route, cookies=session)[0] == status
        if status == 200:
            assert set(opened) == {module.__name__ for module in modules}
            opened.clear()
            lose_consent(lab, device, "tamper")
    assert not opened
