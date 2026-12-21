"""The parent saves one pending machine, then pairs and renames it, on mobile and desktop."""
import json
from contextlib import closing

from report_browser import Browser
from server.db import connect
from test_dashboard_session import binary, READY
from test_enrollment import guarded_endpoint as endpoint, enroll
from test_named_devices import issue_for, reserve
from test_ownership import account, inventory, lab, submit
from test_parent_auth_browser import await_dashboard, submit_login

NAME = "Laptop phòng học"


def click(browser, selector):
    browser.value(f"document.querySelector({json.dumps(selector)}).click()")


def save(browser, name):
    browser.value("document.querySelector('#device-name').value=" + json.dumps(name))
    click(browser, "#device-save")


def reload_page(browser):
    browser.value("window.oldDocument = true")
    browser.call("Page.reload")
    browser.wait("!window.oldDocument && " + READY)


def test_long_name_and_pending_pairing_leave_room_for_report_and_toggle(lab, endpoint, tmp_path, binary):
    name = "Nguyễn Minh Anh Hoàng Phúc"
    cookies, form = account(lab, endpoint)
    assert submit(endpoint, cookies, {**form, "alias": name})[0] == 303
    child = inventory(endpoint, cookies)[0]["child_id"]
    headers = {"Cookie": "session=" + cookies["session"], "X-CSRF-Token": form["csrf"]}
    slot = reserve(endpoint, child, headers, NAME)
    code = issue_for(endpoint, child, headers, slot)[1]["pairing_code"]
    assert enroll(endpoint, code)[0] == 200
    reserve(endpoint, child, headers, "Máy chờ ghép")
    with Browser(binary, tmp_path/"overview", tmp_path/"certs"/"server.pem") as browser:
        submit_login(browser, f"https://localhost:{endpoint[0]}")
        await_dashboard(browser)
        check_compact_layout(browser, name)


def check_compact_layout(browser, name):
    assert name == browser.value("document.querySelector('.family-heading h2 a').textContent")
    assert "1 chờ ghép nối" in browser.value("document.querySelector('.family-stats').innerText")
    for width in (320, 390, 768, 920, 1366):
        browser.call("Emulation.setDeviceMetricsOverride", width=width, height=820, deviceScaleFactor=1, mobile=width<768)
        assert browser.value("document.documentElement.scrollWidth <= innerWidth+1")
        assert browser.value("""[...document.querySelectorAll('.family-heading a')].every(link=>{
            const r=link.getBoundingClientRect();
            return document.elementFromPoint(r.x+5,r.y+r.height/2)?.closest('a')===link;
        })""")
        if width >= 768:
            assert browser.value("""(() => {
                const name=document.querySelector('.family-heading h2');
                return name.clientHeight <= 4*parseFloat(getComputedStyle(name).lineHeight);
            })()""")
    x, y = browser.value("(()=>{const r=document.querySelector('.family-stats').getBoundingClientRect();"
                         "return [r.x+6,r.y+r.height/2]})()")
    for action in ("mousePressed", "mouseReleased"):
        browser.call("Input.dispatchMouseEvent", type=action, x=x, y=y, button="left", clickCount=1)
    browser.wait("document.querySelector('.machine-status.waiting').offsetHeight")
    assert browser.value("document.querySelector('#family-total').innerText") == "1"


def test_add_then_pair_then_rename(lab, endpoint, tmp_path, binary):
    cookies, form = account(lab, endpoint)
    assert submit(endpoint, cookies, form)[0] == 303
    with Browser(binary, tmp_path/"devices", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        submit_login(browser, f"https://localhost:{endpoint[0]}")
        await_dashboard(browser)
        click(browser, "[data-work-link=profiles]")
        browser.wait("document.querySelector('#profile-list').offsetHeight")
        assert "Thêm thiết bị" in browser.value("document.querySelector('[data-pair-child]').innerText")
        click(browser, "[data-pair-child]")
        assert browser.value("document.activeElement.id==='device-name' && !document.querySelector('#pair-submit').offsetWidth")
        save(browser, NAME)
        browser.wait("document.querySelector('#pair-consent').offsetWidth && document.querySelector('[data-registration]')")
        assert NAME in browser.value("document.querySelector('#pair-panel').innerText")
        assert browser.value("document.querySelector('#pair-submit').disabled")
        with closing(connect(lab[0])) as db:
            assert not db.execute("SELECT 1 FROM enrollment").fetchone()
        click(browser, "#pair-close")
        reload_page(browser)
        assert NAME in browser.value("document.querySelector('[data-registration]').innerText")
        assert browser.value("!document.querySelector('#device-select').offsetHeight && !document.querySelector('[data-device]')")
        click(browser, "[data-resume-pair]")
        click(browser, "#pair-consent")
        click(browser, "#pair-submit")
        browser.wait("document.querySelector('#pair-result').dataset.state==='issued'")
        code = browser.value("document.querySelector('#pair-result').textContent.split(' ')[1]")
        status, device = enroll(endpoint, code)
        assert status == 200
        verify_paired(browser, device["device_id"])


def verify_paired(browser, device):
    browser.value("document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-refresh'))")
    browser.wait("!document.querySelector('[data-registration]') && document.querySelector('[data-device]')")
    assert browser.value("!document.querySelector('#pair-result').textContent")
    click(browser, "#pair-close")
    click(browser, "[data-open-child]")
    assert NAME == browser.value("document.querySelector('#device-select').selectedOptions[0].text")
    assert NAME == browser.value("document.querySelector('#selected-device').textContent")
    assert device not in browser.value("document.body.innerText")
    click(browser, "#selected-rename")
    assert NAME == browser.value("document.querySelector('#device-name').value")
    click(browser, "#pair-close")
    click(browser, "#manage-profile")
    browser.wait("!document.querySelector('#profile-list').hidden")
    click(browser, "[data-rename-device]")
    save(browser, "Máy ở nhà")
    browser.wait("document.querySelector('[data-device-name]').textContent==='Máy ở nhà'")
    reload_page(browser)
    click(browser, "[data-work-link=overview]")
    browser.expand_family_devices()
    browser.wait("document.querySelector('[data-family-open]')?.innerText.includes('Máy ở nhà')")
    click(browser, "[data-family-open]")
    browser.wait("document.querySelector('#device-select').offsetHeight")
    assert browser.value("document.querySelector('#device-select').value") == device
    assert browser.value("document.querySelector('#device-select').selectedOptions[0].text") == "Máy ở nhà"
    for width in (320, 390, 1366):
        browser.call("Emulation.setDeviceMetricsOverride", width=width, height=760,
                     deviceScaleFactor=1, mobile=width < 768)
        assert browser.value("document.documentElement.scrollWidth <= innerWidth+1")
        assert device not in browser.value("document.body.innerText")
