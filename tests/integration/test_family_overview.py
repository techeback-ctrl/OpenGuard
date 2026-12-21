"""P02 and quiet refresh on real HTTPS pages. Synthetic accounts only."""
from contextlib import closing
import json

import pytest

from report_browser import Browser
from server.db import connect
from test_dashboard_browser import visit
from test_dashboard_countdown import confirm
from test_dashboard_policy import draft, publish
from test_dashboard_session import binary
from test_enrollment import SESSION, guarded_endpoint as endpoint, issue, lab as base_lab, post
from test_report_ui import CHILD_SESSION, parent_path
from test_requests import create, decide, device, lab, payload
from test_requests_browser import visit as request_page


@pytest.fixture
def page(binary, tmp_path, endpoint):
    with Browser(binary, tmp_path/"family", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        yield browser, f"https://localhost:{endpoint[0]}"


def add_sibling(lab):
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO child VALUES (?,?,?,?,?)",
                   ("sibling", "p1", bytes(29), lab[1].fields.seal_band("sibling", "lab"), "Asia/Ho_Chi_Minh"))


def test_four_parent_links_keep_requests_on_overview_and_bell(page, lab, endpoint, device):
    browser, origin = page
    item = payload(device)
    assert create(lab, endpoint, item)[0] == 200
    visit(browser, origin+"/ui/parent", "document.querySelector('#dashboard')")
    browser.wait("document.querySelector('#unread-requests').textContent==='1'")
    keys = "Array.from(document.querySelectorAll('.workspace-rail nav a'),a=>a.dataset.workLink)"
    assert browser.value(keys) == ["overview", "profiles", "policy", "reports"]
    assert browser.value("!document.querySelector('#queue-badge')")
    assert browser.value("""(() => {
        const nav = document.querySelector('.workspace-rail nav');
        return Math.abs(nav.lastElementChild.getBoundingClientRect().right-nav.getBoundingClientRect().right)<1;
    })()""")
    browser.wait("document.querySelector('#family-pending').innerText.includes('1 yêu cầu')")
    browser.value("document.querySelector('#family-pending').click()")
    browser.wait("document.querySelector('#request-content .request-card[data-status=pending]')")
    assert browser.value(keys) == ["overview", "profiles", "policy", "reports"]
    assert browser.value("!document.querySelector('.workspace-rail nav [aria-current]')")
    browser.call("Emulation.setDeviceMetricsOverride", width=1366, height=850, deviceScaleFactor=1, mobile=False)
    visit(browser, origin+"/ui/parent#profiles", "document.querySelector('#profile-list')?.offsetHeight")
    assert browser.value(keys) == ["overview", "profiles", "policy", "reports"]
    browser.value("document.querySelector('#request-notifications summary').click()")
    browser.wait("document.querySelector('#notification-list a')")
    browser.value("document.querySelector('#notification-list a').click()")
    browser.wait("document.querySelector('#request-content .request-card:target [data-decision=grant]')")
    assert browser.value("location.hash") == "#request-" + item["request_id"]


def test_disabled_requests_have_no_links_or_fetches_on_overview_and_device(page, lab, device, monkeypatch):
    browser, origin = page
    monkeypatch.setattr(lab[2].state, "child_requests_enabled", False)
    visit(browser, origin+"/ui/parent", "document.querySelector('#dashboard')")
    assert browser.value("!document.querySelector('#request-notifications') && document.querySelector('#family-pending').hidden")
    browser.expand_family_devices()
    browser.value("document.querySelector('[data-family-open]').click()")
    browser.wait("document.querySelector('#device-panel').offsetHeight && document.querySelector('#today-schedule').textContent.includes('Lịch v')")
    assert browser.value("document.querySelector('#queue-panel').hidden")
    assert browser.value("!performance.getEntriesByType('resource').some(r=>r.name.includes('/parent/requests'))")


def test_compact_overview_counts_and_independent_disclosure(page, lab, endpoint, device):
    browser, origin = page
    add_sibling(lab)
    status, code = issue(lab, endpoint, "sibling")
    assert status == 200
    status, other = post(endpoint, "/enroll", {"pairing_code": code["pairing_code"], "device_fingerprint": "b"*64})
    assert status == 200
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET last_seen=NULL WHERE device_id=?", (other["device_id"],))
    confirm(lab, endpoint, device, 300, "idle")
    visit(browser, origin+"/ui/parent#overview", "document.querySelector('#family-overview')?.offsetHeight")
    assert browser.value("Array.from(document.querySelectorAll('[data-family-open]')).every(link=>!link.offsetHeight)")
    assert browser.value("['total','online','offline'].map(id=>document.getElementById('family-'+id).innerText)") == ["2","1","1"]
    browser.value("""
        window.first=document.querySelector('[data-family-child="p1-child"]');
        window.second=document.querySelector('[data-family-child=sibling]');
        window.toggle=first.querySelector('[data-family-toggle]');
        window.rows=document.getElementById(toggle.getAttribute('aria-controls'));
        toggle.focus();
    """)
    assert browser.value("rows.hidden && first.contains(rows) && toggle.getAttribute('aria-expanded')==='false'")
    assert "1 trực tuyến" in browser.value("first.innerText") and "1 ngoại tuyến" in browser.value("second.innerText")
    assert browser.value("document.activeElement === toggle")
    browser.call("Input.dispatchKeyEvent", type="keyDown", key="Enter", code="Enter", text="\r", windowsVirtualKeyCode=13)
    browser.call("Input.dispatchKeyEvent", type="keyUp", key="Enter", code="Enter", windowsVirtualKeyCode=13)
    browser.wait("rows.offsetHeight && toggle.getAttribute('aria-expanded')==='true'")
    assert browser.value("!second.querySelector('[data-family-open]').offsetHeight")
    browser.value("second.querySelector('[data-family-toggle]').click();toggle.click()")
    assert browser.value("rows.hidden && second.querySelector('[data-family-open]').offsetHeight>0")
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET last_seen=? WHERE device_id=?", (lab[1].clock(), other["device_id"]))
    browser.value("document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-refresh'))")
    browser.wait("document.querySelector('#family-online').innerText==='2'")
    assert browser.value("rows.hidden && document.activeElement===toggle && document.querySelector('#family-offline').innerText==='0'")
    assert browser.value("second.querySelector('[data-family-open]').offsetHeight && second.innerText.includes('1 trực tuyến')")


def test_waiting_and_revoked_are_not_counted_as_offline(page, lab, endpoint, device):
    browser, origin = page
    assert issue(lab, endpoint)[0] == 200
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET status='revoked' WHERE device_id=?", (device["device_id"],))
    visit(browser, origin+"/ui/parent", "document.querySelector('#dashboard')")
    assert browser.value("document.querySelector('#family-offline')?.innerText") == "0"
    assert browser.value("document.querySelector('#family-total').innerText") == "0"
    assert browser.value("document.querySelector('#family-online').innerText") == "0"
    assert "1 chờ ghép nối" in browser.value("document.querySelector('[data-family-child]').innerText")
    browser.expand_family_devices()
    assert browser.value("document.querySelector('[data-family-open]').hash==='#profiles'")
    assert browser.value("document.querySelectorAll('[data-family-device]').length===1")
    browser.value("location.hash='#reports'")
    browser.wait("document.querySelector('[data-work-link=reports]').hasAttribute('aria-current')")
    browser.wait("document.querySelector('#report-data').offsetHeight")
    assert browser.value("document.querySelector('#report-people').innerText.includes('0 thiết bị')")
    assert browser.value("!document.querySelector('#family-overview').offsetHeight")
    browser.value("location.hash='#policy'")
    browser.wait("document.querySelector('[data-work-link=policy]').hasAttribute('aria-current')")
    assert browser.value("!!document.querySelector('[data-family-open]').offsetHeight")
    browser.value("location.hash='#overview'")
    browser.wait("document.querySelector('[data-work-link=overview]').hasAttribute('aria-current')")
    assert browser.value("!document.querySelector('[data-family-open]').offsetHeight")


def test_whole_family_first_and_only_explicit_detail(page, lab, endpoint, device):
    browser, origin = page
    add_sibling(lab)
    code, pairing = issue(lab, endpoint)
    assert code == 200
    code, other = post(endpoint, "/enroll", {"pairing_code": pairing["pairing_code"], "device_fingerprint": "b"*64})
    assert code == 200 and other["child_id"] == device["child_id"]
    confirm(lab, endpoint, device, 506, "idle")
    data = payload(device)
    assert create(lab, endpoint, data)[0] == 200
    visit(browser, origin+"/ui/parent", "document.querySelector('#dashboard')")
    assert browser.value("document.querySelectorAll('[data-family-child]').length") == 2
    assert browser.value("document.querySelectorAll('[data-family-device]').length") == 2
    assert browser.value("!document.querySelector('#child-select').offsetHeight && !document.querySelector('#device-select').offsetHeight")
    assert browser.value("!document.querySelector('#device-panel').offsetHeight && !document.querySelector('#today-web table')")
    assert browser.value("!performance.getEntriesByType('resource').some(r=>/\\/(reports|policy)\\//.test(r.name))")
    assert browser.value("document.querySelector('[data-family-child=sibling]').innerText.includes('Chưa có thiết bị')")
    assert not browser.value("document.querySelector('[data-family-child=sibling] [data-family-toggle]').offsetHeight")
    browser.expand_family_devices()
    check_rows(browser, device, other, data)
    browser.value("document.querySelector('[data-family-open]').click()")
    browser.wait("document.querySelector('#device-panel').offsetHeight")
    assert browser.value("document.querySelector('#device-select').value === location.hash.split('/')[1]")
    browser.value("document.querySelector('[data-work-link=overview]').click()")
    browser.wait("document.querySelector('#family-overview').offsetHeight")
    browser.value("location.hash='#overview/missing-machine'")
    browser.wait("location.hash.endsWith('missing-machine') && !document.querySelector('#device-panel').offsetHeight")
    assert browser.value("!document.querySelector('[data-target=lock]').hasAttribute('href')")


def check_rows(browser, device, other, data):
    row = "document.querySelector('[data-family-device=" + json.dumps(device["device_id"]) + "]')"
    sibling = "document.querySelector('[data-family-device=" + json.dumps(other["device_id"]) + "]')"
    browser.wait(row + ".querySelector('[data-family-request]').offsetHeight")
    assert browser.value(row + ".querySelector('[data-family-request]').hash") == "#request-" + data["request_id"]
    assert browser.value("!" + sibling + ".querySelector('[data-family-request]').offsetHeight")
    assert "Còn 00:08:26" in browser.value(row + ".innerText")
    assert "Tạm dừng" in browser.value(row + ".innerText")
    assert "Chưa có tín hiệu" in browser.value(sibling + ".innerText")
    assert "00:00:00" not in browser.value(sibling + ".innerText")
    assert browser.value(row + ".closest('[data-family-child]').querySelector('h2 a').pathname") == parent_path(device)
    assert browser.value("document.querySelector('#family-pending').innerText.includes('1 yêu cầu')")
    assert browser.value("!document.querySelector('[data-family-device] .machine-status.waiting')")
    for width in (320, 390, 768, 1024, 1366):
        browser.call("Emulation.setDeviceMetricsOverride", width=width, height=740, deviceScaleFactor=1, mobile=width < 768)
        assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")


def test_live_rows_keep_focus_and_update_pending(page, lab, endpoint, device):
    browser, origin = page
    data = payload(device)
    assert create(lab, endpoint, data)[0] == 200
    visit(browser, origin+"/ui/parent", "document.querySelector('#dashboard')")
    assert browser.value("!!document.querySelector('[data-family-open]')")
    browser.expand_family_devices()
    browser.wait("document.querySelector('[data-family-request]').offsetHeight")
    browser.value("window.row = document.querySelector('[data-family-open]'); row.focus()")
    assert decide(lab, endpoint, data["request_id"], "deny")[0] == 200
    confirm(lab, endpoint, device, 0)
    browser.value("document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-refresh'))")
    browser.wait("!document.querySelector('[data-family-request]').offsetHeight")
    assert browser.value("row === document.activeElement && row.innerText.includes('Hết giờ')")
    assert browser.value("row.querySelector('.machine-status.online:not(.waiting)') !== null")
    browser.value("window.dispatchEvent(new Event('offline'))")
    assert browser.value("!document.querySelector('[data-family-child]')")


def test_expanded_machine_clock_tracks_agent_and_pauses(page, lab, endpoint, device):
    browser, origin = page
    confirm(lab, endpoint, device, 3750)
    visit(browser, origin+"/ui/parent", "document.querySelector('#dashboard')")
    browser.expand_family_devices()
    clock = "document.querySelector('.machine-time').innerText"
    initial = browser.value(clock)
    assert initial.startswith("Còn 01:02:")
    browser.wait(clock + " !== " + json.dumps(initial))
    assert browser.value(clock) < initial
    browser.value("window.toggle=document.querySelector('[data-family-toggle]');toggle.click()")
    confirm(lab, endpoint, device, 506, "locked")
    browser.value("document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-refresh'))")
    browser.wait("document.querySelector('[data-device-balance]').dataset.seconds==='506'")
    assert browser.value("!document.querySelector('.machine-time').offsetHeight")
    browser.value("toggle.click()")
    assert "Còn 00:08:26" in browser.value(clock) and "Tạm dừng" in browser.value(clock)
    browser.value("window.elapsed=performance.now.bind(performance);performance.now=()=>elapsed()+3000;"
                  "document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-tick'))")
    assert "Còn 00:08:26" in browser.value(clock)
    browser.value("performance.now=()=>elapsed()+181000;"
                  "document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-tick'))")
    assert browser.value(clock) == "Chờ xác nhận"


def accelerate(browser):
    # Shorten just the polling delay, leaving UI, fetch, session and server clocks real.
    browser.call("Page.addScriptToEvaluateOnNewDocument", source="""
        for (const name of ['setInterval','setTimeout']) {
          const original = window[name].bind(window);
          window[name] = (cb,delay,...args) => original(cb,delay>=10000 && delay<=15000 ? delay/10 : delay,...args);
        }
        window.reads = 0;
        const realFetch = window.fetch;
        window.fetch = async (...args) => {
          const result = await realFetch(...args);
          if (new URL(result.url).pathname === location.pathname) window.reads++;
          return result;
        };
    """)


@pytest.mark.parametrize("kind", ["requests", "audit", "parent", "child"])
def test_periodic_checks_keep_page_and_interaction(page, lab, endpoint, device, kind):
    browser, origin = page
    accelerate(browser)
    if kind == "requests":
        assert create(lab, endpoint, payload(device))[0] == 200
        visit(browser, origin+"/ui/parent/requests", "document.querySelector('[name=minutes]')")
        browser.value("window.control=document.querySelector('[name=minutes]');control.value='30';control.focus();"
                      "control.dispatchEvent(new Event('change',{bubbles:true}))")
    elif kind == "audit":
        assert publish(lab, endpoint, device, draft(1))[0] == 201
        path = "/ui/parent/devices/" + device["device_id"] + "/policy/history/1"
        visit(browser, origin + path, "document.querySelector('#v2')")
        browser.value("window.control=document.querySelector('[href=\"#v1\"]');control.click();control.focus()")
    else:
        if kind == "parent":
            browser.visit(origin+parent_path(device), SESSION)
            browser.value("document.querySelector('#delete-form [name=confirmation]').click()")
        else:
            browser.visit(origin+"/ui/child/reports/day", CHILD_SESSION)
        browser.value("window.control=document.querySelector('[data-web-filter=blocked]');control.click();control.focus()")
    browser.value("window.original=document; window.jump=scrollY; window.removed=false;"
                  "new MutationObserver(()=>{if(!control.isConnected) window.removed=true})"
                  ".observe(document.body,{childList:true,subtree:true})")
    if kind == "requests":
        assert create(lab, endpoint, payload(device))[0] == 200
    browser.wait("!window.original || window.reads >= 2")
    assert browser.value("window.original===document && !window.removed && window.control===document.activeElement")
    if kind == "requests":
        assert browser.value("control.value==='30' && document.querySelectorAll('[data-request-id]').length===2")
    elif kind == "audit":
        assert browser.value("!document.querySelector('#v1').hidden && document.querySelector('#v2').hidden")
    else:
        assert browser.value("control.getAttribute('aria-pressed')==='true' && Math.abs(scrollY-window.jump)<=1")
        if kind == "parent":
            assert browser.value("document.querySelector('#delete-form [name=confirmation]').checked")


def test_child_draft_keeps_native_request_id_during_update(page, lab, endpoint, device):
    browser, origin = page
    accelerate(browser)
    request_page(browser, origin, "child", CHILD_SESSION)
    browser.value("""
        window.form=document.querySelector('form[data-kind=mistaken_block]');
        window.input=form.elements.subject; window.originalId=form.elements.request_id.value;
        input.focus();input.value='school.test';input.setSelectionRange(2,6);
        input.dispatchEvent(new Event('input',{bubbles:true}));
    """)
    assert create(lab, endpoint, payload(device))[0] == 200
    browser.wait("document.querySelector('.request-card[data-status=pending]')")
    assert browser.value("document.activeElement===input && input.value==='school.test' && input.selectionStart===2"
                         " && input.selectionEnd===6 && form.elements.request_id.value===originalId && form.isConnected")
    browser.value("window.dispatchEvent(new Event('offline'))")
    assert browser.value("!input.isConnected && !document.querySelector('.request-card')")


def test_late_request_read_cannot_restore_content_after_offline(page, lab, endpoint, device):
    browser, origin = page
    accelerate(browser)
    assert create(lab, endpoint, payload(device))[0] == 200
    request_page(browser, origin, "parent", SESSION)
    browser.value("""
        const read = Response.prototype.text;
        Response.prototype.text = async function () {
            const text = await read.call(this);
            if (this.url.endsWith('/ui/parent/requests')) {
                await new Promise(resolve=>window.release=resolve);
                window.completed=true;
            }
            return text;
        };
    """)
    browser.wait("window.release")
    browser.value("window.dispatchEvent(new Event('offline'));window.release()")
    browser.wait("window.completed")
    assert browser.value("document.querySelector('#request-content').hidden && !document.querySelector('.request-card')")
    browser.value("Response.prototype.text=read;window.dispatchEvent(new Event('online'))")
    browser.wait("document.querySelector('.request-card')?.offsetHeight")


def test_unchanged_device_activity_never_blanks_during_poll(page, lab, endpoint, device, tmp_path):
    from test_dashboard_policy import view
    from test_offline_sync import batch, event, wire
    browser, origin = page
    value = {**device, "policy_id":view(endpoint, device)[1]["policy"]["policy_id"]}
    result = wire(endpoint, tmp_path).request("/events", device["access_token"], batch([event(value,lab[1].clock())]))
    assert result["accepted_count"] == 1
    visit(browser, origin + "/ui/parent", "document.querySelector('#dashboard')")
    browser.expand_family_devices()
    browser.value("document.querySelector('[data-family-open]').click()")
    browser.wait("document.querySelector('#today-web bdi')")
    browser.value("""
        window.first=document.querySelector('#today-web bdi');
        const read=Response.prototype.text;
        Response.prototype.text = async function () {
            const body = await read.call(this);
            if (this.url.endsWith('/reports/day')) {
                await new Promise(resolve=>window.release=resolve);
                window.completed=true;
            }
            return body;
        };
        document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-refresh'));
    """)
    browser.wait("window.release")
    assert browser.value("first.isConnected && first.offsetHeight")
    browser.value("window.release()")
    browser.wait("window.completed")
    assert browser.value("document.querySelector('#today-web bdi')===first")
