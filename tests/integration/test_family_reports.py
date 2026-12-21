"""T073/T080. Family and per-device trends over the same authorized, retained events."""
from contextlib import closing
import http.client
import json
from urllib.parse import urlencode

import pytest

from server.db import connect
from shared.events import DAY_US
from test_enrollment import SESSION, enroll, guarded_endpoint as endpoint, issue, lab as base_lab
from test_offline_sync import batch, event, publish_initial
from test_report_parity import activity, family, lab
from test_report_ui import CHILD_SESSION, form_values, parent_api, parent_path, read_page


def report(endpoint, lab, scope="week", session=SESSION, csrf=None):
    headers = {"Cookie": "session=" + session,
               "X-CSRF-Token": lab[1].csrf(session) if csrf is None else csrf}
    with closing(http.client.HTTPSConnection("localhost", endpoint[0], context=endpoint[1], timeout=5)) as con:
        con.request("GET", "/parent/reports/" + scope, headers=headers)
        response = con.getresponse()
        assert response.status != 404, "family reporting route is missing"
        assert response.getheader("Cache-Control") == "no-store"
        return response.status, json.loads(response.read())


def another(lab, endpoint, child, session=SESSION):
    status, code = issue(lab, endpoint, child, session=session)
    assert status == 200
    return publish_initial(lab, enroll(endpoint, code["pairing_code"])[1])


@pytest.fixture
def household(family, endpoint, lab):
    first, second, wire = family
    sibling = another(lab, endpoint, "sibling")
    outsider = another(lab, endpoint, "p2-child", "second-parent")
    now = lab[1].clock()
    lab[2].state.child_web.events.clock = lambda: now
    activity(wire, sibling, now, "paint.exe", 75, "school.test", 3)
    activity(wire, outsider, now, "private.exe", 999, "museum.test", 10)
    return first, second, sibling, wire


@pytest.mark.parametrize("period", ["day", "week"])
def test_family_totals_and_scoped_parity(household, endpoint, lab, period):
    first, second, sibling, _ = household
    status, data = report(endpoint, lab, period)
    assert status == 200 and data["timezone"] == "Asia/Ho_Chi_Minh"
    assert data["app_duration_sec"] == 210 and data["domain_query_count"] == 6
    assert data["blocked_app_count"] == data["blocked_domain_count"] == 3
    assert data["top_apps"] == [{"subject": "paint.exe", "duration_sec": 165},
                                {"subject": "notes.exe", "duration_sec": 45}]
    assert "private.exe" not in str(data) and "p2-child" not in str(data)
    assert {r["device_id"]: sum(r["seconds"]) for r in data["usage"]} == {
        d["device_id"]: seconds for d, seconds in zip((first, second, sibling), (90, 45, 75))}
    assert [sum(row["seconds"][i] for row in data["usage"]) for i, day in enumerate(data["days"])] == [
        d["app_duration_sec"] for d in data["days"]]
    for suffix in ("", "/" + first["device_id"]):
        path = parent_api(first, period) + suffix
        expected = json.loads(read_page(endpoint, path)[2])
        code, scoped = report(endpoint, lab, period + "/p1-child" + suffix)
        assert code == 200
        assert {k: v for k, v in scoped.items() if k != "usage"} == {
            k: expected[k] for k in scoped if k != "usage"}
        assert "deletion" not in scoped and len(scoped["usage"]) == (1 if suffix else 2)


def test_family_ranks_before_limiting_to_ten(household, endpoint, lab):
    first, _, sibling, wire = household
    now = lab[2].state.child_web.events.clock()
    for device, prefix in [(first, "one"), (sibling, "two")]:
        rows = [event(device, now, "app_stop", f"{prefix}{i}.exe", 110) for i in range(10)]
        rows.append(event(device, now, "app_stop", "shared.exe", 100))
        starts = [now - r["duration_sec"] * 1_000_000 for r in rows]
        assert wire.request("/events", device["access_token"], batch(rows, starts))["accepted_count"] == 11
        assert "shared.exe" not in str(report(endpoint, lab, "day/" + device["child_id"])[1]["top_apps"])
    data = report(endpoint, lab)[1]
    assert data["top_apps"][0] == {"subject": "shared.exe", "duration_sec": 200}
    assert len(data["top_apps"]) == 10 and data["app_duration_sec"] == 2610


def test_family_report_guard_and_empty_scope(household, endpoint, lab):
    first = household[0]
    for session in (CHILD_SESSION, "admin-session", "no-session"):
        assert report(endpoint, lab, session=session)[0] == 403
    assert report(endpoint, lab, csrf="invalid")[0] == 403
    for path in ("week/p2-child", "week?extra=1", "week/sibling/" + first["device_id"]):
        status, error = report(endpoint, lab, path)
        assert status == 403 and "paint.exe" not in str(error)
    assert report(endpoint, lab, "month")[0] == 400
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO child SELECT 'empty',parent_id,display_alias,age_band,timezone "
                   "FROM child WHERE id='sibling'")
    status, empty = report(endpoint, lab, "day/empty")
    assert status == 200 and empty["usage"] == [] and empty["event_count"] == 0


def test_deletion_removes_only_target_and_corruption_never_shows_partial_totals(household, endpoint, lab):
    first = household[0]
    path = parent_path(first)
    form = form_values(read_page(endpoint, path)[2])
    assert read_page(endpoint, path + "/delete", payload=urlencode({**form, "confirmation": "yes"}))[0] == 303
    now = lab[1].clock()
    lab[2].state.child_web.events.clock = lambda: now
    status, data = report(endpoint, lab)
    assert status == 200 and data["app_duration_sec"] == 75
    assert len(data["usage"]) == 1 and data["usage"][0]["child_id"] == "sibling"
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE activity_event SET subject=zeroblob(length(subject)) WHERE child_id='sibling'")
    assert report(endpoint, lab)[0] == 503
    assert report(endpoint, lab, "week/p1-child")[1]["app_duration_sec"] == 0


def test_report_starts_new_day_and_week_in_vietnam(household, endpoint, lab):
    events = lab[2].state.child_web.events
    now = events.clock()
    tomorrow = ((now + 7 * 3600_000_000) // DAY_US + 1) * DAY_US - 7 * 3600_000_000
    events.clock = lambda: tomorrow
    assert report(endpoint, lab, "day")[1]["app_duration_sec"] == 0
    data = report(endpoint, lab)[1]
    assert data["days"][-1]["app_duration_sec"] == 0
    assert data["app_duration_sec"] == (210 if len(data["days"]) > 1 else 0)
