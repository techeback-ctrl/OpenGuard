"""Named device enrollment over the real HTTPS adapter with synthetic parents."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json

import pytest

from server.app import create_app
from server.db import connect
from test_enrollment import endpoint, enroll, post
from test_ownership import account, inventory, lab, submit
from test_parent_auth import AUTH_KEY, request

NAME = "Máy học ở nhà"
CREATE = "/parent/devices"
RENAME = CREATE + "/rename"
CANCEL = CREATE + "/cancel"


@pytest.fixture
def owner(lab, endpoint):
    cookies, form = account(lab, endpoint)
    assert submit(endpoint, cookies, form)[0] == 303
    child = inventory(endpoint, cookies)[0]["child_id"]
    headers = {"Cookie": "session=" + cookies["session"], "X-CSRF-Token": form["csrf"]}
    return child, headers, cookies


def reserve(endpoint, child, headers, name=NAME):
    code, result = post(endpoint, CREATE, {"child_id": child, "name": name}, headers)
    assert code == 201 and set(result) == {"registration_id"}
    return result["registration_id"]


def issue_for(endpoint, child, headers, registration, consent=True):
    return post(endpoint, "/enroll/code", {"child_id": child, "registration_id": registration,
                                         "consent_confirmation": consent}, headers)


def test_must_save_device_before_issuing_code(lab, endpoint, owner):
    child, headers, cookies = owner
    assert post(endpoint, "/enroll/code", {"child_id": child, "consent_confirmation": True}, headers)[0] == 400
    registration = reserve(endpoint, child, headers)
    assert inventory(endpoint, cookies)[0]["devices"] == []
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert NAME in page and "Chờ ghép nối" in page and registration in page
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM enrollment").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM device").fetchone() == (0,)
        assert NAME.encode() not in db.execute("SELECT display_name FROM device_registration").fetchone()[0]
    assert issue_for(endpoint, child, headers, registration, False)[0] == 403
    first, second = [issue_for(endpoint, child, headers, registration)[1]["pairing_code"] for _ in range(2)]
    assert enroll(endpoint, first)[0] == 403
    with ThreadPoolExecutor(2) as pool:
        replies = list(pool.map(lambda _: enroll(endpoint, second), range(2)))
    assert sorted(status for status, _ in replies) == [200, 403]
    assert issue_for(endpoint, child, headers, registration)[0] == 409
    assert post(endpoint, CANCEL, {"registration_id": registration}, headers)[0] == 409
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert NAME in page and "Chờ ghép nối" not in page
    assert len(inventory(endpoint, cookies)[0]["devices"]) == 1


def test_isolation_cancel_and_duplicate_name(lab, endpoint, owner):
    child, headers, cookies = owner
    other, form = account(lab, endpoint, "another-parent")
    assert submit(endpoint, other, form)[0] == 303
    foreign = {"Cookie": "session=" + other["session"], "X-CSRF-Token": form["csrf"]}
    registration = reserve(endpoint, child, headers)
    new = {"child_id": child, "name": NAME}
    assert post(endpoint, CREATE, new, foreign)[0] == 403
    assert post(endpoint, CREATE, new, dict(headers, **{"X-CSRF-Token": "bad"}))[0] == 403
    wrong_origin = dict(headers, Origin="https://other.test")
    assert post(endpoint, CREATE, new, wrong_origin)[0] == 403
    assert issue_for(endpoint, child, wrong_origin, registration)[0] == 403
    assert post(endpoint, CREATE, dict(new, name="  " + NAME.upper()), headers)[0] == 409
    for bad in ("", " ", "<img onerror=x>", "a"*41, "PC\n1", False):
        assert post(endpoint, CREATE, dict(new, name=bad), headers)[0] == 400
    assert issue_for(endpoint, child, foreign, registration)[0] == 403
    assert issue_for(endpoint, inventory(endpoint, other)[0]["child_id"], foreign, registration)[0] == 409
    assert post(endpoint, CANCEL, {"registration_id": registration}, foreign)[0] == 409
    assert NAME not in request(endpoint, "/ui/parent", cookies=other)[2]
    code = issue_for(endpoint, child, headers, registration)[1]["pairing_code"]
    assert post(endpoint, CANCEL, {"registration_id": registration}, headers)[0] == 200
    assert enroll(endpoint, code)[0] == 403
    assert NAME not in request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert reserve(endpoint, child, headers) != registration


def test_two_devices_rename_and_parent_pages(lab, endpoint, owner):
    child, headers, cookies = owner
    ids = [reserve(endpoint, child, headers, name) for name in (NAME, "Máy phòng khách")]
    codes = [issue_for(endpoint, child, headers, slot)[1]["pairing_code"] for slot in ids]
    devices = [enroll(endpoint, code)[1]["device_id"] for code in reversed(codes)]
    assert devices == ids[::-1]
    target = devices[1]
    name = "Laptop của An"
    data = {"name": name, "device_id": target}
    assert post(endpoint, RENAME, dict(data, name="Máy phòng khách"), headers)[0] == 409
    assert post(endpoint, RENAME, data, headers)[0] == 200
    assert name not in json.dumps(inventory(endpoint, cookies), ensure_ascii=False)
    for path in ("/ui/parent", f"/ui/parent/{child}/reports/day",
                 f"/ui/parent/{child}/devices/{target}/reports/day",
                 *(f"/ui/parent/devices/{target}/" + leaf for leaf in ("policy", "commands", "policy/history/1"))):
        status, _, page, _ = request(endpoint, path, cookies=cookies)
        assert status == 200 and name in page and NAME not in page, path
    assert name not in request(endpoint, f"/ui/parent/devices/{devices[0]}/commands", cookies=cookies)[2]
    foreign, form = account(lab, endpoint, "foreign-parent")
    denied = {"Cookie": "session=" + foreign["session"], "X-CSRF-Token": form["csrf"]}
    assert post(endpoint, RENAME, data, denied)[0] == 403


def test_previous_device_can_be_named_without_reenrollment(lab, endpoint, owner):
    child, headers, cookies = owner
    svc = lab[1]
    code = svc.issue(cookies["session"], headers["X-CSRF-Token"], child, True)["pairing_code"]
    device = enroll(endpoint, code)[1]["device_id"]
    with closing(connect(lab[0])) as db:
        # Reproduce the previous schema in this isolated test database only.
        assert db.execute("SELECT count(*) FROM device_registration").fetchone() == (0,)
        db.execute("DROP TABLE device_registration")
    old_code = svc.issue(cookies["session"], headers["X-CSRF-Token"], child, True)["pairing_code"]
    restart(lab)
    assert "Máy Windows 01" in request(endpoint, "/ui/parent", cookies=cookies)[2]
    data = {"device_id": device, "name": NAME}
    assert post(endpoint, RENAME, data, headers)[0] == 200
    restart(lab)
    assert inventory(endpoint, cookies)[0]["devices"][0]["device_id"] == device
    assert NAME in request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert enroll(endpoint, old_code)[0] == 200
    assert "Máy Windows 02" in request(endpoint, "/ui/parent", cookies=cookies)[2]
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM enrollment").fetchone() == (2,)
        assert svc.has_consent(db, device, child, svc.clock())
        assert not db.execute("PRAGMA foreign_key_check").fetchall()


def restart(lab):
    create_app(db_path=lab[0], enrollment_key=lab[1].key, consent_cipher=lab[1].cipher,
               parent_auth_key=AUTH_KEY, policy_keys=lambda _: b"p"*32,
               policy_storage_key=b"s"*32, command_storage_key=b"m"*32,
               event_storage_key=b"v"*32, event_domains=("school.test",))


def test_registration_table_mismatch_is_not_silently_rebuilt(lab):
    with closing(connect(lab[0])) as db:
        db.execute("ALTER TABLE device_registration ADD COLUMN extra TEXT")
    with pytest.raises(ValueError, match="unrecognized Lab table schema"):
        restart(lab)
    with closing(connect(lab[0])) as db:
        assert "extra" in {r[1] for r in db.execute("PRAGMA table_info(device_registration)")}


def test_named_device_keeps_direct_app_decision_and_scoped_history(lab, endpoint, owner):
    from test_dashboard_policy import draft, path
    from test_report_ui import CHILD_SESSION, child_session
    from test_requests import payload

    child, headers, parent = owner
    slot = reserve(endpoint, child, headers)
    code = issue_for(endpoint, child, headers, slot)[1]["pairing_code"]
    device = enroll(endpoint, code)[1]
    child_session(lab, device)
    assert post(endpoint, path(device), draft(), headers)[0] == 201
    app = payload(device, "mistaken_block", "app", "study.exe")
    data = dict(app, app_sha256="c" * 64)
    auth = {"Authorization": "Bearer " + device["access_token"]}
    assert post(endpoint, "/device/requests", data, auth)[0] == 200
    page = request(endpoint, "/ui/parent/requests", cookies=parent)[2]
    assert NAME in page and "Cho phép ứng dụng" in page and "Giữ chặn" in page
    assert "/choose-app" not in page and data["app_sha256"] not in page
    form = {"csrf": headers["X-CSRF-Token"], "expected_version": "1", "decision": "grant",
            "confirmation": "yes", "appeal": "app"}
    route = "/ui/parent/requests/" + app["request_id"] + "/decision"
    assert request(endpoint, route, method="POST", cookies=parent, form=form)[0] == 303
    assert post(endpoint, RENAME, {"device_id": slot, "name": "Laptop học"}, headers)[0] == 200
    for role, cookies in (("parent", parent), ("child", {"session": CHILD_SESSION})):
        requests = request(endpoint, f"/ui/{role}/requests", cookies=cookies)[2]
        assert "Laptop học" in requests and NAME not in requests and "Đã chấp thuận" in requests
        scope = f"parent/{child}" if role == "parent" else "child"
        assert "Laptop học" in request(endpoint, f"/ui/{scope}/audit/1", cookies=cookies)[2]
        assert "Laptop học" not in request(endpoint, f"/{role}/requests", cookies=cookies)[2]
