"""M03/M12. Pair two same-named synthetic profiles without confusing labels with IDs."""
import json
from contextlib import closing

import pytest

from report_browser import Browser
from server.db import connect
from test_dashboard_session import binary
from test_enrollment import guarded_endpoint as endpoint, enroll
from test_ownership import ALIAS, account, inventory, lab, submit
from test_parent_auth import field, request
from test_parent_auth_browser import await_dashboard, submit_login


def family(lab, endpoint):
    cookies, form = account(lab, endpoint)
    for _ in range(2):
        assert submit(endpoint, cookies, form)[0] == 303
        page = request(endpoint, "/ui/parent", cookies=cookies)[2]
        form["creation_id"] = field(page, "creation_id")
    first, second = inventory(endpoint, cookies)
    return cookies, first["child_id"], second["child_id"]


def legacy_rows(lab):
    fields = lab[1].fields
    with closing(connect(lab[0])) as db:
        owner, = db.execute("SELECT id FROM parent").fetchone()
        for ident, alias in (("27", ALIAS), ("unreadable", None)):
            label = fields.seal_alias(ident, owner, alias) if alias else bytes(29)
            db.execute("INSERT INTO child VALUES (?,?,?,?,?)",
                       (ident, owner, label, fields.seal_band(ident, "6-11"), "Asia/Ho_Chi_Minh"))


@pytest.fixture
def dashboard(lab, endpoint, tmp_path, binary):
    cookies, first, second = family(lab, endpoint)
    legacy_rows(lab)
    with Browser(binary, tmp_path/"pairing-labels", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        submit_login(browser, f"https://localhost:{endpoint[0]}")
        await_dashboard(browser)
        yield browser, cookies, first, second


def select(browser, ident):
    button = f'[data-pair-child="{ident}"]'
    browser.value("document.querySelector(" + json.dumps(button) + ").click()")
    assert browser.value("!document.querySelector('#pair-panel').hidden")
    assert browser.value("!document.querySelector('#pair-consent').checked")
    assert browser.value("document.querySelector('#pair-submit').disabled")
    return browser.value("document.querySelector('#pair-target').innerText")


def test_creation_explains_display_name_without_offering_rename(dashboard):
    browser, *_ = dashboard
    browser.value("document.querySelector('[name=alias]').closest('details').open=true")
    help_text = browser.value("document.querySelector('#alias-help').innerText")
    assert "tên hiển thị" in help_text and "mã hồ sơ" in help_text
    assert "Không nhập tên thật" in help_text
    assert browser.value("document.querySelector('[name=alias]').getAttribute('aria-describedby')==='alias-help'")
    assert browser.value("document.querySelectorAll('[name=alias]').length===1")
    assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")


def test_code_inside_alias_still_has_a_separate_label_and_missing_alias_is_not_invented(dashboard):
    browser, *_ = dashboard
    assert "27" in ALIAS
    text = select(browser, "27")
    assert ALIAS in text and "Mã hồ sơ 27" in text
    assert select(browser, "unreadable") == "Mã hồ sơ unreadable"
    assert browser.value("document.querySelector('#pair-consent').getAttribute('aria-describedby')"
                         ".split(' ').includes('pair-target')")


def test_same_alias_requires_new_consent_and_pairs_only_selected_device(dashboard, endpoint):
    browser, cookies, first, second = dashboard
    assert first != second
    for ident in (first, second):
        text = select(browser, ident)
        assert ALIAS in text and "Mã hồ sơ " + ident in text
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        assert browser.value("document.querySelector('#pair-target').querySelector('bdi')?.textContent") == ALIAS
        browser.value("document.querySelector('#pair-consent').click()")
    browser.value("document.querySelector('#pair-submit').click()")
    browser.wait("document.querySelector('#pair-result').dataset.state==='issued'")
    code = browser.value("document.querySelector('#pair-result').textContent.split(' ')[1]")
    status, device = enroll(endpoint, code)
    assert status == 200 and device["child_id"] == second
    assert enroll(endpoint, code)[0] == 403
    children = inventory(endpoint, cookies)
    assert ALIAS not in json.dumps(children, ensure_ascii=False)
    assert [child["child_id"] for child in children if child["devices"]] == [second]
    for ident in (first, second):
        status, _, raw, _ = request(endpoint, f"/parent/{ident}/audit/1", cookies=cookies)
        assert status == 200 and ALIAS not in json.dumps(json.loads(raw), ensure_ascii=False)
        event, = json.loads(raw)["entries"]
        assert event["new_values"] == {"status": "created"}
    select(browser, first)
    assert not browser.value("document.querySelector('#pair-result').textContent")
    assert second not in browser.value("document.querySelector('#pair-target').textContent")


def test_full_identifier_visible_at_narrow_and_desktop_widths(dashboard):
    browser, _, ident, _ = dashboard
    for width, height in ((320, 640), (1366, 768)):
        browser.call("Emulation.setDeviceMetricsOverride", width=width, height=height,
                     deviceScaleFactor=1, mobile=width < 768)
        text = select(browser, ident)
        assert text.splitlines() == [ALIAS, "Mã hồ sơ " + ident]
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        assert browser.value("document.activeElement.id==='pair-consent'")
        browser.value("document.querySelector('#pair-close').click()")
        assert browser.value("!document.querySelector('#pair-target').textContent")
