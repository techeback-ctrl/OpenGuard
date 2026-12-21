"""Family, child precedence and signed device delivery over loopback HTTPS."""
from contextlib import closing
import json

from server.db import connect
from test_dashboard_policy import lab, draft, view, publish
from test_enrollment import lab as base_lab, endpoint, enrolled, post, SESSION, issue, enroll
from test_report_ui import read_page

ROOT = "/parent/policies/"
CHILD = "child-p1-child"


def read(endpoint, key="family", session=SESSION):
    code, _, body = read_page(endpoint, ROOT + key, session)
    assert code == 200
    return json.loads(body)


def save(lab, endpoint, key, data, model=None, preview=False, csrf=None):
    model = model or read(endpoint, key)
    payload = dict(data, expected_version=model["version"], stamp=model["stamp"])
    return post(endpoint, ROOT + key + ("/preview" if preview else ""), payload,
                {"Cookie": "session="+SESSION, "X-CSRF-Token": csrf or lab[1].csrf(SESSION)})


def sibling(lab, endpoint):
    svc = lab[1]
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO child VALUES (?,?,?,?,?)", ("sibling", "p1",
                   svc.fields.seal_alias("sibling", "p1", "An"), svc.fields.seal_band("sibling", "lab"), "UTC"))
    return enroll(endpoint, issue(lab, endpoint, "sibling")[1]["pairing_code"])[1]


def test_family_inheritance_and_new_devices(lab, endpoint):
    first, other = enrolled(lab, endpoint), sibling(lab, endpoint)
    assert save(lab, endpoint, "family", draft(), preview=True)[0] == 200
    assert view(endpoint, first)[1]["policy"] is None
    assert save(lab, endpoint, "family", draft())[0] == 201
    old = read(endpoint, CHILD)
    private = draft()
    private["quota"]["weekday_sec"] = 900
    private["domain_rules"][0]["action"] = "allow"
    private["app_rules"] = []
    assert save(lab, endpoint, CHILD, private, old)[0] == 201
    assert save(lab, endpoint, CHILD, private, old)[0] == 409
    common = draft()
    common["quota"]["weekend_sec"] = 600
    common["domain_rules"].append(dict(domain="other.test", include_subdomains=False, action="block"))
    assert save(lab, endpoint, "family", common)[0] == 201
    second = enrolled(lab, endpoint)
    for device in first, second:
        policy = view(endpoint, device)[1]["policy"]
        assert policy["quota"] == dict(weekday_sec=900, weekend_sec=600)
        assert policy["app_rules"] == []
        assert {r["domain"]:r["action"] for r in policy["domain_rules"]} == {"game.test":"allow","other.test":"block"}
    assert view(endpoint, other)[1]["policy"]["app_rules"] == common["app_rules"]
    assert view(endpoint, other)[1]["policy"]["domain_rules"] == common["domain_rules"]
    assert save(lab, endpoint, CHILD, common)[0] == 201
    assert view(endpoint, first)[1]["policy"]["quota"] == common["quota"]


def test_scope_ownership_and_legacy_guard(lab, endpoint):
    device = enrolled(lab, endpoint)
    assert read_page(endpoint, ROOT+"child-p2-child", SESSION)[0] == 403
    assert read_page(endpoint, ROOT+"family", "admin-session")[0] == 403
    assert save(lab, endpoint, "family", draft(), csrf="bad")[0] == 403
    assert save(lab, endpoint, "family", draft())[0] == 201
    assert publish(lab, endpoint, device, draft(1))[0] == 409
    with closing(connect(lab[0])) as db:
        assert all(b"game.test" not in value for value, in db.execute("SELECT sealed FROM policy_layer"))


def test_latest_saved_template_not_largest_device_revision(lab, endpoint):
    older, newer = enrolled(lab, endpoint), enrolled(lab, endpoint)
    for version in (0, 1):
        assert publish(lab, endpoint, older, draft(version))[0] == 201
    fresh = draft()
    fresh["quota"]["weekday_sec"] = 300
    assert publish(lab, endpoint, newer, fresh)[0] == 201
    assert read(endpoint, CHILD)["source"] == newer["device_id"]
    assert save(lab, endpoint, "family", draft())[0] == 201
    for machine in older, newer:
        assert view(endpoint, machine)[1]["policy"]["quota"] == fresh["quota"]


def test_scope_without_device_and_weekly_slot_reset(lab, endpoint):
    assert save(lab, endpoint, "family", draft())[0] == 201
    custom = dict(draft(), schedule="0"+"1"*335)
    assert save(lab, endpoint, CHILD, custom)[0] == 201
    common = dict(draft(), schedule="10"+"1"*334)
    assert save(lab, endpoint, "family", common)[0] == 201
    device = enrolled(lab, endpoint)
    assert view(endpoint, device)[1]["policy"]["schedule"] == "00"+"1"*334
    assert save(lab, endpoint, CHILD, dict(common, reset=True))[0] == 201
    assert view(endpoint, device)[1]["policy"]["schedule"] == common["schedule"]


def test_approval_follows_profile_and_not_siblings(lab, endpoint):
    from test_report_ui import child_session
    from test_requests import payload, create, decide
    a, b, other = enrolled(lab, endpoint), enrolled(lab, endpoint), sibling(lab, endpoint)
    child_session(lab, a)
    assert save(lab, endpoint, "family", draft())[0] == 201
    request = payload(a, "mistaken_block", "app", "game.exe")
    assert create(lab, endpoint, request)[0] == 200
    assert decide(lab, endpoint, request["request_id"], version=1)[0] == 200
    assert save(lab, endpoint, "family", dict(draft(), schedule="0"*336))[0] == 201
    for machine, expected in ((a, "allow"), (b, "allow"), (other, "block")):
        assert view(endpoint, machine)[1]["policy"]["app_rules"][0]["action"] == expected


def test_scope_editor_in_browser(lab, endpoint, tmp_path):
    from report_browser import Browser, find_browser
    from test_dashboard_browser import visit
    device = enrolled(lab, endpoint)
    url = f"https://localhost:{endpoint[0]}/ui/parent/policies/"
    with Browser(find_browser(), tmp_path/"family", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        visit(browser, url+"family", "!document.querySelector('#policy-fields').disabled")
        assert browser.value("document.querySelector('#builtin-list').textContent.includes('github.com')")
        browser.value("document.querySelector('#builtins').open=true;document.querySelector('#builtin-list button').click()")
        browser.value("document.querySelector('#weekday').value=30;document.querySelector('#weekend').value=60")
        browser.publish_reviewed()
        browser.wait("document.querySelector('#policy-status').dataset.version==='1'")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        visit(browser, url+CHILD, "!document.querySelector('#policy-fields').disabled")
        assert browser.value("document.querySelector('#domains .origin').innerText.includes('Theo gia đình')")
        browser.value("document.querySelector('[name=domain-action]').value='allow'")
        browser.publish_reviewed()
        browser.wait("document.querySelector('#policy-status').dataset.version==='2'")
        assert view(endpoint, device)[1]["policy"]["domain_rules"][0]["action"] == "allow"
        browser.value("document.querySelector('#inherit-all').click()")
        browser.publish_reviewed()
        browser.wait("document.querySelector('#policy-status').dataset.version==='3'")
        assert view(endpoint, device)[1]["policy"]["domain_rules"][0]["action"] == "block"


def test_atomic_target_set_and_concurrent_edit(lab, endpoint):
    a, b = enrolled(lab, endpoint), enrolled(lab, endpoint)
    current = read(endpoint)
    assert save(lab, endpoint, CHILD, draft())[0] == 201
    assert save(lab, endpoint, "family", draft(), current)[0] == 409
    with closing(connect(lab[0])) as db:
        db.execute("""CREATE TRIGGER fail_second BEFORE INSERT ON policy_version
            WHEN (SELECT COUNT(*) FROM policy_version) > 2
            BEGIN SELECT RAISE(ABORT,'synthetic failure'); END""")
    assert save(lab, endpoint, "family", draft())[0] == 503
    assert read(endpoint)["version"] == 0
    assert all(view(endpoint, device)[1]["version"] == 1 for device in (a, b))


def test_expired_machine_is_excluded_from_family_write(lab, endpoint):
    a, b = enrolled(lab, endpoint), enrolled(lab, endpoint)
    stale = read(endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_credential SET expiry=1 WHERE device_id=?", (b["device_id"],))
    assert save(lab, endpoint, "family", draft(), stale)[0] == 409
    assert save(lab, endpoint, "family", draft())[0] == 201
    assert view(endpoint, a)[1]["version"] == 1
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT policy_version FROM device WHERE device_id=?", (b["device_id"],)).fetchone() == (0,)
