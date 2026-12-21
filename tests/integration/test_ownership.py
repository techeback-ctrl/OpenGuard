"""M12: start with an empty Server, never seed child, device or session rows."""
import json
import os
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from server.app import create_app
from server.auth import provision_parent
from server.consent_crypto import ConsentCipher
from server.db import connect
from server.enrollment import Enrollment
from shared.audit import valid_entry
from test_dashboard_policy import draft, path
from test_enrollment import endpoint, enroll, post
from test_offline_sync import wire
from test_parent_auth import AUTH_KEY, LOGIN, PASSWORD, field, login, request
from tools import provision_parent as cli

CREATE = "/parent/children"
ALIAS = "Mây Xanh 27"


@pytest.fixture
def lab(tmp_path):
    db = tmp_path / "family.db"
    service = Enrollment(db, b"k"*32, ConsentCipher(b"c"*32))
    app = create_app(db_path=db, enrollment_key=service.key, consent_cipher=service.cipher,
                     parent_auth_key=AUTH_KEY, policy_keys=lambda _: b"p"*32,
                     policy_storage_key=b"s"*32, command_storage_key=b"m"*32,
                     event_storage_key=b"v"*32, event_domains=("school.test",))
    return db, service, app


def account(lab, endpoint, identifier=LOGIN):
    provision_parent(lab[0], AUTH_KEY, identifier, PASSWORD)
    cookies = {"session": login(endpoint, login=identifier).value}
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert 'action="/parent/children"' in page and 'name="creation_id"' in page
    return cookies, {"csrf": field(page, "csrf"), "alias": ALIAS,
                     "creation_id": field(page, "creation_id"), "age_band": "6-11"}


def submit(endpoint, cookies, form, **options):
    return request(endpoint, CREATE, method="POST", cookies=cookies, form=form, **options)


def inventory(endpoint, cookies):
    code, _, body, _ = request(endpoint, "/parent/dashboard", cookies=cookies)
    assert code == 200 and ALIAS not in body
    return json.loads(body)["children"]


def test_operator_can_provision_full_database(lab, endpoint, monkeypatch, capsys):
    monkeypatch.setenv("OGK_PARENT_AUTH_KEY", AUTH_KEY.hex())
    monkeypatch.setattr(sys, "argv", ["provision_parent", "--db", str(lab[0])])
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stderr, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _: LOGIN)
    monkeypatch.setattr(cli.getpass, "getpass", lambda _: PASSWORD)
    cli.main()
    output = capsys.readouterr().out
    assert "Parent created" in output and PASSWORD not in output and LOGIN not in output
    assert inventory(endpoint, {"session": login(endpoint).value}) == []


def test_first_owned_profile_pair_and_audit(lab, endpoint, tmp_path):
    cookies, form = account(lab, endpoint)
    assert inventory(endpoint, cookies) == []
    code, headers, _, _ = submit(endpoint, cookies, form, headers={"X-Forwarded-For": "192.0.2.9"})
    assert code == 303 and headers["location"] == "/ui/parent"
    child, = inventory(endpoint, cookies)
    ident = child["child_id"]
    assert child["devices"] == [] and ident != form["creation_id"]
    assert ALIAS in request(endpoint, "/ui/parent", cookies=cookies)[2]
    headers = {"Cookie": "session="+cookies["session"], "X-CSRF-Token": form["csrf"]}
    status, pair = post(endpoint, "/enroll/code", {"child_id": ident, "consent_confirmation": True}, headers)
    assert status == 200
    code, device = enroll(endpoint, pair["pairing_code"])
    assert code == 200 and device["child_id"] == ident
    assert enroll(endpoint, pair["pairing_code"])[0] == 403
    assert inventory(endpoint, cookies)[0]["devices"][0]["device_id"] == device["device_id"]
    route = f"/parent/{ident}/audit/1"
    event, = json.loads(request(endpoint, route, cookies=cookies)[2])["entries"]
    assert event["kind"] == "profile" and event["source_ip"] in ("127.0.0.1", "::1")
    assert event["old_values"] is None and event["new_values"] == {"status": "created"}
    assert valid_entry(event, ident, device["device_id"])
    assert not valid_entry({**event, "new_values": {"status": "created", "alias": ALIAS}}, ident)
    received = wire(endpoint, tmp_path).request("/device/audit/1", device["access_token"])
    assert received["entries"] == [event]
    assert post(endpoint, path(device), draft(), headers)[0] == 201
    assert request(endpoint, f"/ui/parent/{ident}/reports/day", cookies=cookies)[0] == 200
    with closing(connect(lab[0])) as db:
        parent, alias, band, zone = db.execute("SELECT parent_id, display_alias, age_band, timezone FROM child").fetchone()
        assert parent == event["actor"] and zone == "Asia/Ho_Chi_Minh"
        assert lab[1].fields.open_alias(ident, parent, alias) == ALIAS
        assert lab[1].fields.open_band(ident, band) == "6-11"
        assert ALIAS.encode() not in alias and b"6-11" not in band
        with pytest.raises(ValueError):
            lab[1].fields.open_alias(ident, "different-owner", alias)


def test_profile_rejects_forgery_and_invalid_fields(lab, endpoint):
    cookies, form = account(lab, endpoint)
    for bad in ({"alias": ""}, {"alias": " "}, {"alias": "a"*41}, {"alias": "a\nb"},
                {"alias": "https://example.test"}, {"alias": "a@b.test"}, {"age_band": "other"},
                {"creation_id": "foreign"}, {"parent_id": "other"}, {"child_id": "other"}):
        assert submit(endpoint, cookies, {**form, **bad})[0] == 400
    assert submit(endpoint, cookies, {**form, "csrf": "bad"})[0] == 403
    assert submit(endpoint, cookies, form, origin=False)[0] == 403
    assert submit(endpoint, cookies, form, headers={"Origin": "https://foreign.test"})[0] == 403
    assert submit(endpoint, {}, form)[0] == 403
    assert inventory(endpoint, cookies) == []
    assert request(endpoint, "/auth/logout", method="POST", cookies=cookies, form={"csrf": form["csrf"]})[0] == 303
    assert submit(endpoint, cookies, form)[0] == 403


def test_profile_rename_uses_only_owned_child(lab, endpoint):
    cookies, form = account(lab, endpoint)
    assert submit(endpoint, cookies, form)[0] == 303
    child, = inventory(endpoint, cookies)
    route = "/parent/children/" + child["child_id"] + "/rename"
    changed = {"csrf": form["csrf"], "alias": "Mây Trắng"}
    other, other_form = account(lab, endpoint, identifier="other-family")
    assert request(endpoint, route, method="POST", cookies=other,
                   form={**changed, "csrf": other_form["csrf"]})[0] == 403
    assert request(endpoint, route, method="POST", cookies=cookies, form=changed, origin=False)[0] == 403
    assert request(endpoint, route, method="POST", cookies=cookies, form=changed)[0] == 303
    assert inventory(endpoint, cookies) == [child]
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert "Mây Trắng" in page and ALIAS not in page
    assert "Mây Trắng" not in request(endpoint, "/ui/parent", cookies=other)[2]


def test_multiple_children_repeat_conflict_and_isolation(lab, endpoint):
    cookies, form = account(lab, endpoint)
    with ThreadPoolExecutor(2) as pool:
        assert list(pool.map(lambda _: submit(endpoint, cookies, form)[0], range(2))) == [303, 303]
    assert submit(endpoint, cookies, {**form, "alias": "Other"})[0] == 409
    child, = inventory(endpoint, cookies)
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    second = {**form, "creation_id": field(page, "creation_id"), "alias": "Sao Mai"}
    assert submit(endpoint, cookies, second)[0] == 303
    assert len(inventory(endpoint, cookies)) == 2
    other, own = account(lab, endpoint, "second-parent")
    assert inventory(endpoint, other) == []
    assert ALIAS not in request(endpoint, "/ui/parent", cookies=other)[2]
    ident = child["child_id"]
    assert request(endpoint, f"/parent/{ident}/audit/1", cookies=other)[0] == 403
    headers = {"Cookie": "session="+other["session"], "X-CSRF-Token": own["csrf"]}
    assert post(endpoint, "/enroll/code", {"child_id": ident, "consent_confirmation": True}, headers)[0] == 403
    assert submit(endpoint, other, form)[0] == 403
    assert submit(endpoint, other, {**own, "creation_id": form["creation_id"]})[0] == 303
    assert inventory(endpoint, other)[0]["child_id"] != ident
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM audit_entry").fetchone() == (3,)


def test_profile_and_audit_commit_together(lab, endpoint):
    cookies, form = account(lab, endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("CREATE TRIGGER abort_audit BEFORE INSERT ON audit_entry BEGIN SELECT RAISE(ABORT,'fixture'); END")
    assert submit(endpoint, cookies, form)[0] == 503
    assert inventory(endpoint, cookies) == []
    with closing(connect(lab[0])) as db:
        db.execute("DROP TRIGGER abort_audit")
        with pytest.raises(sqlite3.IntegrityError, match="role is immutable"):
            db.execute("UPDATE parent SET role='admin'")
        db.execute("UPDATE session SET revoked_at=0")
    assert submit(endpoint, cookies, form)[0] == 403
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child").fetchone() == (0,)


def test_profile_limit_and_unreadable_alias(lab, endpoint, monkeypatch):
    from server import dashboard
    monkeypatch.setattr(dashboard, "MAX_CHILDREN", 1)
    cookies, form = account(lab, endpoint)
    assert submit(endpoint, cookies, form)[0] == 303
    assert submit(endpoint, cookies, form)[0] == 303
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert submit(endpoint, cookies, {**form, "creation_id": field(page, "creation_id")})[0] == 409
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE child SET display_alias=zeroblob(42)")
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert ALIAS not in page and inventory(endpoint, cookies)[0]["child_id"] in page


def create_profile_in_dialog(browser, alias):
    browser.value("document.querySelector('#add-profile').click()")
    browser.wait("document.querySelector('#profile-dialog').matches(':modal')")
    browser.value("document.querySelector('#profile-alias').value=" + json.dumps(alias))
    browser.value("document.querySelector('#profile-dialog button[type=submit]').click()")


def test_new_family_mobile_browser(lab, endpoint, tmp_path):
    from report_browser import Browser, find_browser
    from test_parent_auth_browser import submit_login, await_dashboard
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for dashboard CI")
        pytest.skip("Chromium unavailable")
    provision_parent(lab[0], AUTH_KEY, LOGIN, PASSWORD)
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(binary, tmp_path/"new-family", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        submit_login(browser, origin)
        browser.wait("location.pathname==='/ui/parent' && document.readyState==='complete' && "
                     "document.querySelector('#dashboard')?.dataset.pairReady==='true'")
        assert browser.value("document.querySelector('#profile-dialog')?.open===false")
        create_profile_in_dialog(browser, ALIAS)
        browser.wait("document.querySelector('[data-pair-child]')")
        await_dashboard(browser)
        assert browser.value("document.body.textContent.includes(" + json.dumps(ALIAS) + ")")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        create_profile_in_dialog(browser, "Sao Mai")
        browser.wait("document.querySelectorAll('[data-pair-child]').length===2")
        await_dashboard(browser)
        selected = verify_selection(browser)
        browser.value("document.querySelector('#pair-submit').click()")
        browser.wait("document.querySelector('#pair-result').dataset.state==='issued'")
        code = browser.value("document.querySelector('#pair-result').textContent.split(' ')[1]")
        status, device = enroll(endpoint, code)
        assert status == 200 and device["child_id"] == selected
        browser.value("window.dispatchEvent(new Event('pagehide'))")
        assert browser.value("!document.querySelector('#dashboard').textContent.includes(" + json.dumps(ALIAS) + ")")


def verify_selection(browser):
    for index in (0, 1):
        button = f"document.querySelectorAll('[data-pair-child]')[{index}]"
        browser.value(button + ".click()")
        ident = browser.value(button + ".dataset.pairChild")
        label = browser.value(button + ".closest('section').querySelector('h2').textContent")
        text = browser.value("document.querySelector('#pair-panel').textContent")
        assert ident in text and label in text
        assert browser.value("!document.querySelector('#pair-consent').checked")
        browser.value("document.querySelector('#pair-consent').click()")
    return ident
