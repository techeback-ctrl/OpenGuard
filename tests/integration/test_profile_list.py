"""P03 / M12. Manage named Windows devices under their own child, with real HTTPS and Chrome."""
from contextlib import closing

import pytest

from report_browser import Browser
from server.db import connect
from test_dashboard_session import binary
from test_enrollment import guarded_endpoint as endpoint, enroll
from test_named_device_browser import click, save
from test_named_devices import issue_for, reserve
from test_ownership import account, inventory, lab, submit
from test_parent_auth import field, request
from test_parent_auth_browser import await_dashboard, submit_login


def add_family(lab, endpoint):
    cookies, form = account(lab, endpoint)
    for alias in ("An Nhi", "Minh Khôi"):
        form["creation_id"] = field(request(endpoint, "/ui/parent", cookies=cookies)[2], "creation_id")
        assert submit(endpoint, cookies, {**form, "alias": alias})[0] == 303
    first, second = [c["child_id"] for c in inventory(endpoint, cookies)]
    headers = {"Cookie": "session=" + cookies["session"], "X-CSRF-Token": form["csrf"]}
    for child, name in [(first, "Laptop học tập"), (first, "Máy cũ"), (second, "Máy tính gia đình")]:
        slot = reserve(endpoint, child, headers, name)
        code = issue_for(endpoint, child, headers, slot)[1]["pairing_code"]
        assert enroll(endpoint, code)[0] == 200
        if name == "Máy cũ":
            with closing(connect(lab[0])) as db:
                db.execute("UPDATE device SET status='revoked' WHERE device_id=?", (slot,))
    reserve(endpoint, first, headers, "Máy bàn phòng học")
    return first, second


@pytest.fixture
def page(lab, endpoint, tmp_path, binary):
    add_family(lab, endpoint)
    with Browser(binary, tmp_path/"profiles", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        submit_login(browser, f"https://localhost:{endpoint[0]}")
        await_dashboard(browser)
        click(browser, "[data-work-link=profiles]")
        browser.wait("document.querySelector('#profile-list').offsetHeight")
        browser.value("window.cards = Array.from(document.querySelectorAll('[data-dashboard-child]'))")
        yield browser


def test_cards_disclose_independently_and_preserve_focus_across_sync(page, lab):
    assert page.value("document.querySelectorAll('[data-profile-toggle]').length") == 2
    assert page.value("document.querySelector('#device-count').textContent") == "2"
    assert page.value("document.querySelector('#pending-count').textContent") == "1"
    assert page.value("cards[0].querySelector('[data-resume-pair]').offsetHeight > 0")
    assert page.value("!cards[1].querySelector('[data-device]').offsetHeight")
    assert page.value("!cards[0].querySelector('.revoked-group').open && !cards[0].innerText.includes('Máy cũ')")
    assert page.value("cards.every(c=>!c.innerText.includes(c.dataset.dashboardChild))")
    assert page.value("!document.querySelector('[data-rename-device]').offsetHeight")
    page.value("""
        window.fold = cards[0].querySelector('[data-profile-toggle]');
        cards[1].querySelector('[data-profile-toggle]').click();
        fold.click(); fold.focus();
    """)
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET last_seen=?", (lab[1].clock(),))
    click_refresh(page)
    page.wait("document.querySelector('#online-count').textContent==='2'")
    assert page.value("fold.getAttribute('aria-expanded')==='false' && document.activeElement===fold")
    assert page.value("!document.getElementById(fold.getAttribute('aria-controls')).offsetHeight")
    assert page.value("cards[1].querySelector('[data-device]').offsetHeight>0")
    page.value("window.row=cards[1].querySelector('[data-device]');row.querySelector('[data-profile-detail]').click()")
    page.wait("document.querySelector('#workspace-overview').offsetHeight")
    assert page.value("document.querySelector('#device-select').value===row.dataset.device")
    assert page.value("document.querySelector('#selected-device').textContent") == "Máy tính gia đình"
    assert page.value("document.querySelector('#child-select').value===cards[1].dataset.dashboardChild")


def click_refresh(page):
    page.value("document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-refresh'))")


def test_menus_keep_rename_and_revoke_scoped_and_reset_confirmation(page):
    assert page.value("!!document.querySelector('.profile-more > summary')")
    click(page, ".profile-heading .profile-more > summary")
    assert page.value("cards[0].querySelector('.rename summary').offsetHeight>0")
    assert page.value("cards[0].querySelector('[data-route=profile-report]').offsetHeight>0")
    click(page, ".active-devices .profile-more > summary")
    assert page.value("!cards[0].querySelector('.profile-heading .profile-more').open")
    assert page.value("cards[0].querySelector('[data-rename-device]').offsetHeight>0")
    click(page, ".active-devices .revoke summary")
    click(page, ".active-devices [name=confirmation]")
    assert page.value("document.querySelector('.revoke form').checkValidity()")
    page.call("Input.dispatchKeyEvent", type="keyDown", key="Escape", code="Escape", windowsVirtualKeyCode=27)
    page.wait("!document.querySelector('.profile-more[open]')")
    assert page.value("!document.querySelector('.revoke form').checkValidity()")
    assert page.value("document.activeElement===document.querySelector('.active-devices .profile-more > summary')")
    click(page, ".revoked-group > summary")
    assert "Máy cũ" in page.value("cards[0].innerText")
    assert page.value("!document.querySelector('.revoked-group :is(.revoke,[data-route=commands],[data-route=policy])')")
    click(page, ".active-devices .profile-more > summary")
    click(page, ".active-devices [data-rename-device]")
    assert page.value("document.querySelector('#device-name').value") == "Laptop học tập"
    assert page.value("!document.querySelector('.profile-more[open]')")


def test_save_on_collapsed_child_then_defer_and_issue_code(page, endpoint):
    assert page.value("!!document.querySelector('[data-profile-toggle]')")
    page.value("cards[1].querySelector('[data-pair-child]').click()")
    assert not page.value("document.querySelector('#pair-submit').offsetHeight")
    save(page, "Máy mới ở nhà")
    page.wait("cards[1].querySelector('[data-registration]') && document.querySelector('#pair-consent').offsetHeight")
    assert page.value("document.querySelector('#pair-done').innerText") == "Để sau"
    click(page, "#pair-done")
    assert page.value("cards[1].innerText.includes('Máy mới ở nhà') && cards[1].innerText.includes('1 chờ ghép nối')")
    assert page.value("document.querySelector('#pending-count').textContent") == "2"
    page.value("cards[1].querySelector('[data-resume-pair]').click()")
    assert page.value("document.querySelector('#pair-submit').disabled")
    assert page.value("document.querySelector('#pair-target').innerText.includes('Mã hồ sơ '+cards[1].dataset.dashboardChild)")
    click(page, "#pair-consent")
    click(page, "#pair-submit")
    page.wait("document.querySelector('#pair-result').dataset.state==='issued'")
    assert page.value("document.querySelector('#pair-expiry')?.innerText.includes('Còn')")
    code = page.value("document.querySelector('#pair-result').textContent.split(' ')[1]")
    status, device = enroll(endpoint, code)
    assert status == 200 and device["child_id"] == page.value("cards[1].dataset.dashboardChild")
    click_refresh(page)
    page.wait("!cards[1].querySelector('[data-registration]')")
    assert page.value("document.querySelector('#device-count').textContent") == "3"
    assert page.value("document.querySelector('#pending-count').textContent") == "1"
    assert page.value("!document.querySelector('#pair-result').textContent && !document.querySelector('#pair-expiry').textContent")
    assert page.value("cards[0].querySelector('[data-registration] [data-device-name]').innerText") == "Máy bàn phòng học"


def test_keyboard_menu_and_unsaved_profile_survive_refresh(page):
    click(page, ".profile-heading .profile-more > summary")
    click(page, ".profile-heading .rename summary")
    page.value("""
        window.draft = cards[0].querySelector('.rename input[name=alias]');
        draft.focus(); draft.value='Bản nháp'; draft.setSelectionRange(2, 4);
        window.updated=false;
        document.querySelector('#dashboard').addEventListener('dashboard-updated',()=>window.updated=true,{once:true});
    """)
    click_refresh(page)
    page.wait("window.updated")
    assert page.value("draft.isConnected && document.activeElement===draft && draft.value==='Bản nháp'")
    assert page.value("draft.selectionStart===2 && draft.selectionEnd===4")
    page.value("cards[1].querySelector('[data-profile-toggle]').click()")
    assert page.value("!document.querySelector('.profile-more[open]') && !draft.value")
    click(page, ".active-devices .profile-more > summary")
    click(page, ".active-devices .revoke summary")
    assert page.value("""(() => {
        const panel=document.querySelector('.active-devices .profile-options');
        return panel.scrollHeight <= panel.clientHeight+1 && !panel.querySelector('a').offsetHeight;
    })()""")


def test_menu_coverage_and_long_names_at_phone_and_desktop_widths(page):
    page.value("""
        cards[0].querySelector('h2').textContent="A".repeat(40);
        cards[0].querySelector('[data-device-name]').textContent="W".repeat(40);
        document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-updated'));
    """)
    for width in (320, 390, 650, 768, 920, 1366):
        page.call("Emulation.setDeviceMetricsOverride", width=width, height=820,
                  deviceScaleFactor=1, mobile=width<768)
        assert page.value("document.documentElement.scrollWidth <= innerWidth+1")
        assert page.value("""[...document.querySelectorAll(
            '.profile-heading [data-pair-child],.profile-heading .profile-more>summary,[data-profile-toggle],'
            +'[data-resume-pair],.active-devices [data-profile-detail],.active-devices .profile-more>summary'
        )].filter(n=>n.offsetHeight).every(n=>{
            n.scrollIntoView({block:'center'});
            const r=n.getBoundingClientRect();
            return document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('a,summary,button')===n;
        })""")
        click(page, ".profile-heading .profile-more > summary")
        assert page.value("""(() => {
          const box = document.querySelector('.profile-options').getBoundingClientRect();
          return box.width>0 && box.left>=0 && box.right<=innerWidth+1;
        })()""")
        click(page, ".profile-heading .profile-more > summary")


def test_menu_hides_ids_but_distinguishes_same_names_and_expires_code(page):
    page.value("""
        cards[1].querySelector('h2').textContent=cards[0].querySelector('h2').textContent;
        document.querySelector('#dashboard').dispatchEvent(new Event('dashboard-updated'));
    """)
    assert page.value("""cards.every(c=>c.querySelector('[data-profile-summary]').innerText
        .includes(c.dataset.dashboardChild.slice(0,6)) && !c.innerText.includes(c.dataset.dashboardChild))""")
    click(page, "[data-resume-pair]")
    assert page.value("document.querySelector('#pair-target').innerText.includes(cards[0].dataset.dashboardChild)")
    click(page, "#pair-consent")
    click(page, "#pair-submit")
    page.wait("document.querySelector('#pair-result').dataset.state==='issued'")
    page.value("const now=performance.now.bind(performance); performance.now=()=>now()+601000")
    page.wait("document.querySelector('#pair-result').dataset.state==='expired'")
    assert page.value("document.querySelector('#pair-expiry').hidden && document.querySelector('#pair-submit').disabled")
    assert page.value("!document.querySelector('#pair-result').textContent.includes('Mã: ')")


def test_machine_name_opens_its_action_and_revoke_returns_to_profiles(page):
    for group, target in [(".pending-devices", "[data-resume-pair]"), (".active-devices", "[data-profile-detail]")]:
        assert page.value(f"""(() => {{
            const row=cards[0].querySelector('{group} .device');
            row.scrollIntoView({{block:'center'}});
            const r=row.querySelector('[data-device-name]').getBoundingClientRect();
            return document.elementFromPoint(r.x+3,r.y+r.height/2)?.closest('{target}')===row.querySelector('{target}');
        }})()""")
    click(page, ".active-devices .profile-more > summary")
    click(page, ".active-devices .revoke summary")
    click(page, ".active-devices [name=confirmation]")
    click(page, ".active-devices .revoke button")
    page.wait("document.querySelector('#dashboard')?.dataset.pairReady==='true' && "
              "document.querySelectorAll('.revoked-devices [data-device]').length===2")
    assert page.value("location.hash==='#profiles' && document.querySelector('#profile-list').offsetHeight>0")
    assert page.value("document.querySelector('#device-count').textContent") == "1"
    assert page.value("document.querySelector('.active-devices [data-device-name]').textContent") == "Máy tính gia đình"


def test_return_to_correct_profile_and_clear_detached_inventory_on_suspend(page):
    page.value("cards[1].querySelector('[data-profile-toggle]').click()")
    page.value("cards[1].querySelector('[data-profile-detail]').click()")
    page.wait("document.querySelector('#workspace-overview').offsetHeight")
    click(page, "#manage-profile")
    page.wait("cards[1].querySelector('[data-profile-detail]').offsetHeight")
    click(page, ".profile-heading .profile-more > summary")
    page.value("""
        window.inventoryList=document.querySelector('#dashboard-children');
        window.dispatchEvent(new Event('offline'));
    """)
    assert page.value("!inventoryList.isConnected && !inventoryList.childElementCount")
    assert page.value("!document.querySelector('#dashboard').dataset.csrf && !document.querySelector('#pair-panel')")
