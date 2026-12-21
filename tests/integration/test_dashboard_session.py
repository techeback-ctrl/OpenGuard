"""M12 and Q4-A/C. Two real tabs in the same disposable Chromium profile."""
import json
import os
from contextlib import closing

import pytest

from report_browser import Browser, find_browser
from server.db import connect
from test_enrollment import guarded_endpoint as endpoint
from test_ownership import ALIAS, account, inventory, lab, submit
from test_parent_auth import LOGIN, PASSWORD, login, request
from test_parent_auth_browser import await_dashboard, held_dashboard, submit_login

OTHER = "other-synthetic-parent"
SECOND = "Sao Mai"
DRAFT = "Bản nháp"
READY = "document.querySelector('#dashboard')?.dataset.pairReady==='true'"


def prepare_family(lab, endpoint):
    result = []
    for identifier, name in ((LOGIN, ALIAS), (OTHER, SECOND)):
        cookies, form = account(lab, endpoint, identifier)
        assert submit(endpoint, cookies, {**form, "alias": name})[0] == 303
        result.append(inventory(endpoint, cookies)[0]["child_id"])
    return result


@pytest.fixture
def family(lab, endpoint):
    return prepare_family(lab, endpoint)


@pytest.fixture
def binary():
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for parent dashboard")
        pytest.skip("Chromium not installed")
    return binary


@pytest.fixture
def page(family, tmp_path, endpoint, binary):
    with Browser(binary, tmp_path/"tabs", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        submit_login(browser, f"https://localhost:{endpoint[0]}")
        await_dashboard(browser)
        assert has_family(browser, ALIAS, family[0])
        browser.value("document.querySelector('[data-work-link=profiles]').click()")
        browser.wait("document.querySelector('#profile-list').offsetHeight")
        browser.value("window.draft=document.querySelector('[name=alias]');draft.value=" + json.dumps(DRAFT))
        browser.value("document.querySelector('[data-pair-child]').click()")
        browser.name_device()
        browser.value("document.querySelector('#pair-consent').click()")
        yield browser


def has_family(page, name, ident):
    return page.value("document.querySelector('[data-profile-label]')?.textContent===" + json.dumps(name)
                      + " && document.querySelector('[data-pair-child]')?.dataset.pairChild===" + json.dumps(ident))


def open_tab(page):
    result = page.call("Runtime.evaluate", userGesture=True, returnByValue=True,
                       expression="window.other=window.open('/ui/parent','_blank');!!window.other")
    assert result["result"]["value"]
    page.wait("document.hidden && other." + READY)


def check_suspended(page, ident):
    assert not has_family(page, ALIAS, ident)
    assert page.value("document.querySelector('#dashboard').hidden")
    assert page.value("!document.querySelector('#dashboard').dataset.csrf")
    assert page.value("!document.querySelector('#dashboard').querySelector('form,[data-pair-child]')")
    assert page.value("!window.draft || (!draft.isConnected && !draft.value && !draft.defaultValue)")
    assert page.value("document.querySelector('#dashboard-paused a').getBoundingClientRect().height>0")
    assert page.value("document.documentElement.scrollWidth<=innerWidth+1")
    for text in (ALIAS, ident, DRAFT):
        assert page.value("!document.body.innerHTML.includes(" + json.dumps(text) + ")")


def switch_account(page):
    page.value("other.document.querySelector('form[action=\"/auth/logout-all\"] button').click()")
    page.wait("other.location.pathname==='/ui/login' && other.document.querySelector('#login-form')")
    page.value("other.document.querySelector('[name=identifier]').value=" + json.dumps(OTHER))
    page.value("other.document.querySelector('[name=password]').value=" + json.dumps(PASSWORD))
    page.value("other.document.querySelector('#login-form button').click()")
    page.wait("other.location.pathname==='/ui/parent' && other." + READY)


@pytest.mark.parametrize("outcome", ["same", "logout", "switch"])
def test_resume_uses_current_parent_only(page, family, lab, outcome):
    page.value("document.querySelector('#pair-submit').click()")
    page.wait("document.querySelector('#pair-result').dataset.state==='issued'")
    open_tab(page)
    if outcome == "switch":
        switch_account(page)
    if outcome == "logout":
        page.value("other.document.querySelector('form[action=\"/auth/logout\"] button').click()")
        page.wait("other.location.pathname==='/ui/login' && other.document.querySelector('#login-form')")
    check_suspended(page, family[0])
    page.call("Page.bringToFront")
    if outcome == "logout":
        page.wait("location.pathname==='/ui/login' && document.querySelector('#login-form')")
    else:
        await_dashboard(page)
        changed = outcome == "switch"
        assert has_family(page, SECOND if changed else ALIAS, family[int(changed)])
        assert page.value("!document.querySelector('[name=alias]').value")
        assert page.value("document.querySelector('#pair-panel').hidden && !document.querySelector('#pair-consent').checked")
        assert page.value("!document.querySelector('#pair-result').textContent")
    if outcome != "same":
        for text in (ALIAS, family[0]):
            assert page.value("!document.body.innerHTML.includes(" + json.dumps(text) + ")")
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM enrollment").fetchone() == (1,)
        assert db.execute("SELECT count(*) FROM child").fetchone() == (2,)


def test_pairing_refusal_retires_the_old_view(page, lab, family):
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET revoked_at=0")
    page.value("document.querySelector('#pair-submit').click()")
    page.wait("document.querySelector('#dashboard').hidden || document.querySelector('#pair-result')?.dataset.state==='error'")
    check_suspended(page, family[0])
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM enrollment").fetchone() == (0,)


def test_offline_tab_discards_form_until_online(page, family):
    page.value("window.profileModal = document.querySelector('#profile-dialog');"
               "document.querySelector('#add-profile').click()")
    page.wait("profileModal.matches(':modal')")
    page.value("window.dispatchEvent(new Event('offline'))")
    check_suspended(page, family[0])
    assert page.value("!profileModal.open")
    page.value("window.dispatchEvent(new Event('online'))")
    await_dashboard(page)
    assert has_family(page, ALIAS, family[0])
    assert page.value("!document.querySelector('[name=alias]').value")
    assert page.value("!document.querySelector('#pair-consent').checked")


def test_code_committed_before_tab_change_stays_hidden(page, family, lab):
    # Hold the real, already committed HTTPS response at the JSON read.
    page.value("""const read = Response.prototype.json;
        const result = document.querySelector('#pair-result');
        const pending = new Promise(resolve => window.release = resolve);
        Response.prototype.json = async function () {
          const data = await read.call(this);
          if (this.url.endsWith('/enroll/code') && data.pairing_code) {
            window.received = true;
            await pending;
          }
          return data;
        };
        document.querySelector('#pair-submit').click()""")
    page.wait("window.received && result.dataset.state==='sending'")
    open_tab(page)
    check_suspended(page, family[0])
    page.value("window.release()")
    assert page.value("result.dataset.state==='idle' && !result.textContent && !result.isConnected")
    page.call("Page.bringToFront")
    await_dashboard(page)
    assert page.value("!document.querySelector('#pair-result').textContent")
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM enrollment").fetchone() == (1,)


def test_restored_page_never_reuses_previous_controls(page, family):
    page.value("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
    check_suspended(page, family[0])
    page.value("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
    await_dashboard(page)
    assert has_family(page, ALIAS, family[0])
    assert page.value("!document.querySelector('[name=alias]').value")
    assert page.value("document.querySelector('#pair-panel').hidden && !document.querySelector('#pair-consent').checked")


def test_close_pairing_before_refusal_does_not_restore_access(page, lab, family):
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET revoked_at=0")
    page.value("""const send = window.fetch;
        const held = new Promise(resolve => window.finish = resolve);
        window.fetch = async (...args) => {
          const reply = await send(...args);
          if (reply.status === 403) {
            window.refused = true;
            await held;
          }
          return reply;
        };
        document.querySelector('#pair-submit').click()""")
    page.wait("window.refused && document.querySelector('#pair-result').dataset.state==='sending'")
    page.value("document.querySelector('#pair-close').click()")
    assert page.value("document.querySelector('#pair-panel').hidden")
    page.value("window.finish()")
    page.wait("document.querySelector('#dashboard').hidden || !document.querySelector('[data-pair-child]').disabled")
    check_suspended(page, family[0])


def test_initial_check_is_empty_and_bound_to_the_page_session(lab, endpoint):
    first, form = account(lab, endpoint)
    second, other = account(lab, endpoint, OTHER)

    def check(cookies, token, expected, path="/ui/parent"):
        headers = {} if token is None else {"X-CSRF-Token": token}
        code, _, body, issued = request(endpoint, path, method="HEAD", cookies=cookies, headers=headers)
        assert code == expected and not body and not issued

    check(first, form["csrf"], 204)
    check(first, form["csrf"], 403, "/ui/parent?test=1")
    check(first, None, 403)
    check(second, form["csrf"], 403)
    check(second, other["csrf"], 204)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE session SET expires_at=0")
    check(first, form["csrf"], 403)
    check(second, other["csrf"], 403)


def test_account_change_while_loading_script(lab, held_dashboard, tmp_path, binary):
    wire, entered, release = held_dashboard
    first, second = prepare_family(lab, wire)
    origin = f"https://localhost:{wire[0]}"
    with Browser(binary, tmp_path/"loading", tmp_path/"certs"/"server.pem") as browser:
        try:
            submit_login(browser, origin)
            browser.wait("location.pathname==='/ui/parent' && document.querySelector('[data-pair-child]')")
            assert entered.wait(2)
            assert has_family(browser, ALIAS, first)
            assert browser.value("document.querySelector('#dashboard').hidden")
            session = login(wire, login=OTHER).value
            installed = browser.call("Network.setCookie", name="session", value=session, url=origin,
                                     secure=True, httpOnly=True, sameSite="Lax", path="/")
            assert installed["success"]
        finally:
            release.set()
        browser.wait("document.readyState==='complete' && !document.querySelector('#dashboard-paused').hidden")
        check_suspended(browser, first)
        browser.value("document.querySelector('#dashboard-paused a').click()")
        await_dashboard(browser)
        assert has_family(browser, SECOND, second)
