"""T074/T075/T077. A response can predate a completed deletion or credential change."""
from contextlib import closing
from types import SimpleNamespace
from urllib.parse import urlencode
import uuid

import pytest

from agent.sync.audit_source import ChildAuditSource, UNAVAILABLE
from agent.sync.child_web_source import ChildWebSource
from agent.sync.credentials import Credentials
from agent.sync.event_sync import EventSync
from agent.sync.report_source import ChildReportSource
from agent.tray.reports import report_text
from server.db import connect
from shared.pinned_https import RemoteRejected
from test_agent_credentials import MemoryVault
from test_dashboard_policy import view
from test_enrollment import lab as base_lab, endpoint, SESSION
from test_offline_sync import queue, event
from test_report_ui import form_values, parent_path, read_page, seed
from test_requests import lab, device

STATE = "/events/state"
REPORT = "/events/report/day"
AUDIT = "/device/audit/1"
TICKET = "/auth/child/ticket"


@pytest.fixture
def family(lab, endpoint, device, tmp_path):
    device = dict(device, policy_id=view(endpoint, device)[1]["policy"]["policy_id"])
    wire, _ = seed(lab, endpoint, device, tmp_path)
    clock = [0]
    vault = MemoryVault()
    vault.value = {key: device[key] for key in ("device_id", "child_id", "refresh_token")}
    manager = Credentials(wire, vault, clock=lambda: clock[0])
    token = manager()
    assert manager.current(token)
    box = queue(tmp_path, device)
    sync = EventSync(wire, box)
    assert sync.tick(token) == "empty"
    return SimpleNamespace(wire=wire, clock=clock, credentials=manager, token=token, box=box,
                           device=device, sync=sync, endpoint=endpoint, root=tmp_path,
                           report=ChildReportSource(wire, manager, box),
                           audit=ChildAuditSource(wire, manager, box), web=ChildWebSource(wire, manager))


def delete(family):
    parent = parent_path(family.device)
    form = form_values(read_page(family.endpoint, parent)[2])
    data = urlencode({**form, "confirmation": "yes"})
    assert read_page(family.endpoint, parent + "/delete", SESSION, data)[0] == 303


def waiting(family):
    ts = family.box.estimated_now()
    assert family.box.enqueue(str(uuid.uuid4()), event(family.device, ts), ts)
    assert family.box.count() == 1


def assert_hidden(value):
    assert value["status"] != "online"
    assert all(value.get(k) is None for k in ("report", "audit", "ticket", "login_url", "local_pending"))
    assert "notepad.exe" not in report_text(value) and "school.test" not in report_text(value)


def test_report_cannot_cross_a_completed_local_deletion(family, monkeypatch):
    first = family.report.read("day")
    assert "notepad.exe" in report_text(first)
    waiting(family)
    original = family.wire.request

    def late(route, token, data=None):
        value = original(route, token, data)
        if route == REPORT:
            assert value["generation"] == 0 and value["app_duration_sec"] == 180
            delete(family)
            assert family.sync.tick(token) == "empty"
            assert family.box.generation == 1 and family.box.count() == 0
            body = read_page(family.endpoint, parent_path(family.device))[2]
            assert 'data-status="confirmed"' in body
        return value

    with monkeypatch.context() as patch:
        patch.setattr(family.wire, "request", late)
        rejected = family.report.read("day")
    assert_hidden(rejected)
    assert family.report.last_success == first["last_success"]
    fresh = family.report.read("day")
    assert fresh["status"] == "online" and fresh["report"]["generation"] == 1
    assert fresh["report"]["event_count"] == fresh["local_pending"] == 0
    assert "notepad.exe" not in report_text(fresh)


def test_consistent_pre_deletion_responses_cannot_reopen_history_after_restart(family):
    saved = {p: family.wire.request(p, family.token) for p in (STATE, REPORT)}
    delete(family)
    assert family.sync.tick(family.token) == "empty"
    reopened = queue(family.root, family.device)
    assert reopened.generation is None and reopened.anchor is None
    source = ChildReportSource(SimpleNamespace(request=lambda route, token: saved[route]),
                               family.credentials, reopened)
    assert_hidden(source.read("day"))
    assert source.last_success is None and reopened.anchor is None
    source.transport = family.wire
    assert source.read("day")["report"]["event_count"] == 0
    assert reopened.generation is None and reopened.anchor is None


def test_read_never_acks_or_counts_the_previous_generation(family):
    waiting(family)
    before = family.box.anchor
    delete(family)
    value = family.report.read("week")
    assert value["status"] == "online" and value["report"]["generation"] == 1
    assert value["local_pending"] is None
    assert family.box.generation == 0 and family.box.anchor == before and family.box.count() == 1
    body = read_page(family.endpoint, parent_path(family.device))[2]
    assert 'data-status="agent_pending"' in body
    assert family.sync.tick(family.token) == "empty"
    assert family.report.read("day")["local_pending"] == 0


def test_lost_second_get_preserves_observed_deletion_without_claiming_success(family):
    old = {p: family.wire.request(p, family.token) for p in (STATE, REPORT)}
    previous = family.report.read("day")["last_success"]
    waiting(family)
    delete(family)
    seen = []

    def interrupted(route, token):
        if route == STATE and not seen:
            seen.append(route)
            return family.wire.request(route, token)
        raise ConnectionError("synthetic loss")

    family.report.transport = SimpleNamespace(request=interrupted)
    for _ in range(2):
        reply = family.report.read("day")
        assert reply == dict(status="offline", report=None, last_success=previous, local_pending=None)
    family.report.transport = SimpleNamespace(request=lambda route, token: old[route])
    assert_hidden(family.report.read("day"))
    assert family.report.last_success == previous and family.box.count() == 1
    assert family.box.generation == 0


def test_same_generation_sync_between_gets_does_not_hide_fresh_report(family):
    def advance(route, token):
        value = family.wire.request(route, token)
        if route == STATE:
            assert family.sync.tick(token) == "empty"
            assert family.box.anchor[0] > value["server_time_utc"]
        return value

    family.report.transport = SimpleNamespace(request=advance)
    result = family.report.read("day")
    assert result["report"]["app_duration_sec"] == 180 and result["status"] == "online"


@pytest.mark.parametrize("mutation", ["older", "cutoff", "generation", "type", "missing"])
def test_new_response_pair_cannot_regress_from_previous_view(family, mutation):
    old = {p: family.wire.request(p, family.token) for p in (STATE, REPORT)}
    delete(family)
    recent = {p: family.wire.request(p, family.token) for p in (STATE, REPORT)}
    shown = family.report.read("day")
    assert shown["report"]["generation"] == 1 and family.box.generation == 0
    now = shown["last_success"]
    reply = old if mutation == "generation" else recent
    if mutation != "older":
        for row in reply.values():
            row["server_time_utc"] = now + 100
    if mutation == "cutoff":
        for row in reply.values():
            row["deleted_through"] -= 1
    if mutation == "type":
        reply[REPORT]["generation"] = True
    if mutation == "missing":
        del reply[REPORT]["deleted_through"]
    family.report.transport = SimpleNamespace(request=lambda route, token: reply[route])
    assert_hidden(family.report.read("day"))
    assert family.report.last_success == now


def test_unreadable_sync_marker_hides_the_result_without_repair(family):
    with closing(family.box._connect()) as db:
        db.execute("UPDATE sync_state SET sealed=zeroblob(40)")
        db.commit()
    assert_hidden(family.report.read("day"))
    with closing(family.box._connect()) as db:
        assert db.execute("SELECT sealed FROM sync_state").fetchone() == (bytes(40),)


def read(family, route):
    if route == AUDIT:
        return family.audit.read(1)
    if route == TICKET:
        return family.web.issue(True)
    return family.report.read("day")


@pytest.mark.parametrize("route", [STATE, REPORT, AUDIT, TICKET])
@pytest.mark.parametrize("change", ["reject", "rotate"])
def test_response_cannot_outlive_its_credential(family, monkeypatch, route, change):
    original, visits = family.wire.request, []

    def interrupt(path, token, data=None):
        result = original(path, token, data)
        visits.append(path)
        if path == route:
            if change == "reject":
                family.credentials.reject(token)
            else:
                family.clock[0] += 780
                assert family.credentials() != token
        return result

    monkeypatch.setattr(family.wire, "request", interrupt)
    result = read(family, route)
    assert_hidden(result)
    assert visits == ([STATE, REPORT] if route == REPORT else [route])
    assert family.audit.last_success is None and family.report.last_success is None
    assert not family.credentials.current(family.token)
    if change == "rotate":
        assert family.credentials.current(family.credentials.token)


@pytest.mark.parametrize("change", ["reject", "rotate", "expire"])
def test_oversized_result_cannot_outlive_its_credential(family, monkeypatch, change):
    def interrupt(path, token, data=None):
        assert path == AUDIT and token == family.token
        if change == "reject":
            family.credentials.reject(token)
        else:
            family.clock[0] += 780
            if change == "rotate":
                assert family.credentials() != token
        raise RemoteRejected(413)

    monkeypatch.setattr(family.wire, "request", interrupt)
    assert family.audit.read(1) == UNAVAILABLE
    assert family.audit.last_success is None and not family.credentials.current(family.token)
    if change == "rotate":
        assert family.credentials.current(family.credentials.token)


@pytest.mark.parametrize("route", [STATE, REPORT, AUDIT, TICKET])
@pytest.mark.parametrize("status", [401, 403, 503])
def test_only_the_rejected_credential_loses_authority(family, monkeypatch, route, status):
    original = family.wire.request
    fresh = []

    def refuse(path, token, data=None):
        if path != route:
            return original(path, token, data)
        if fresh:
            family.clock[0] += 780
            fresh.append(family.credentials())
        raise RemoteRejected(status)

    monkeypatch.setattr(family.wire, "request", refuse)
    assert_hidden(read(family, route))
    assert family.credentials.current(family.token) == (status == 503)
    fresh.append(family.credentials())
    assert_hidden(read(family, route))
    assert len(fresh) == 2 and fresh[0] != fresh[1] and family.credentials.current(fresh[1])


def test_real_server_revocation_clears_online_status_without_disclosing_counts(family, lab):
    first = family.report.read("day")
    assert first["status"] == "online"
    waiting(family)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_credential SET revoked_at=0 WHERE device_id=?", (family.device["device_id"],))
    rejected = family.report.read("day")
    assert_hidden(rejected)
    assert rejected["status"] == "unauthorized" and rejected["last_success"] is None
    assert not family.credentials.current(family.token)
    assert family.report.last_success == first["last_success"]
    assert_hidden(family.report.read("day"))
    assert family.credentials.status()["state"] == "reauthorize"


def test_offline_view_preserves_metadata_only_for_a_current_session(family, monkeypatch):
    first = family.report.read("day")
    waiting(family)
    transition = []

    def fail(route, token, data=None):
        if transition:
            family.credentials.reject(token)
        raise ConnectionError("synthetic loss")

    monkeypatch.setattr(family.wire, "request", fail)
    value = family.report.read("day")
    assert value == dict(status="offline", report=None, last_success=first["last_success"], local_pending=1)
    transition.append(True)
    assert_hidden(family.report.read("day"))
