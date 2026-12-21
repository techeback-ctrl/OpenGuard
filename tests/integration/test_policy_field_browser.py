"""T061/T069. Scope, field source and recovery in the authenticated policy editor."""
import pytest

from report_browser import Browser
from test_dashboard_browser import visit
from test_dashboard_policy import draft, lab, view
from test_dashboard_session import binary
from test_enrollment import endpoint, lab as base_lab
from test_family_policy import CHILD, read, save
from test_policy_inheritance import custom, setup_layers


def click(b, selector):
    b.value(f'document.querySelector("{selector}").click()')


def origin(b, selector):
    return b.value(f'document.querySelector("{selector} .origin").textContent')


@pytest.fixture
def editor(lab, endpoint, binary, tmp_path):
    device = setup_layers(lab, endpoint)
    url = f"https://localhost:{endpoint[0]}/ui/parent/policies/"
    with Browser(binary, tmp_path/"policy-origin", tmp_path/"certs"/"server.pem") as b:
        b.mobile()
        visit(b, url+CHILD, "!document.querySelector('#policy-fields').disabled")
        assert b.value("!!document.querySelector('[data-scope=child][aria-current=page]')"), "missing editing scope"
        yield b, device, url


def test_scope_restore_preview_and_publish(editor, lab, endpoint):
    b, device, url = editor
    assert b.value("document.querySelector('#profile-target option').disabled")
    assert origin(b, "[data-limit=weekday]") == "Thiết lập riêng"
    assert origin(b, "[data-limit=weekend]") == "Thiết lập riêng"
    assert origin(b, "#domains .rule") == "Thiết lập riêng"
    assert origin(b, "#removed-apps") == "Thiết lập riêng"
    click(b, "[data-limit=weekday] [data-restore]")
    assert b.value("document.querySelector('#weekday').value==='30' && document.querySelector('#weekday-rest').value==='0'")
    assert origin(b, "[data-limit=weekday]") == "Theo gia đình"
    click(b, "#domains [data-restore]")
    click(b, "#removed-apps [data-restore]")
    assert origin(b, "#apps .rule") == "Theo gia đình"
    assert origin(b, "#domains .rule") == "Theo gia đình"
    click(b, "#preview-policy")
    b.wait("document.querySelector('#policy-review').open")
    assert b.value("document.querySelector('#draft-diff').innerText.includes('Theo gia đình')")
    click(b, "#cancel-review")
    assert read(endpoint, CHILD)["policy"]["quota"] == custom()["quota"]
    b.publish_reviewed()
    b.wait("document.querySelector('#policy-status').dataset.version==='3'")
    assert view(endpoint, device)[1]["policy"]["quota"] == {"weekday_sec": 1800, "weekend_sec": 5400}
    click(b, "#family-link")
    b.wait("document.querySelector('[data-scope=family][aria-current=page]')")
    assert b.value("!document.querySelector('#inherit-all').offsetHeight")
    assert not b.value("[...document.querySelectorAll('[data-restore]')].some(el=>el.offsetHeight)")
    b.value("const picker=document.querySelector('#profile-target'); picker.selectedIndex=1;"
            "picker.dispatchEvent(new Event('change'))")
    b.wait("document.querySelector('[data-scope=child][aria-current=page]')")
    assert origin(b, "[data-limit=weekend]") == "Thiết lập riêng"


def test_equal_override_single_slot_and_day(editor, lab, endpoint):
    b, device, url = editor
    assert save(lab, endpoint, "family", custom())[0] == 201
    click(b, "[href='#schedule']")
    b.call("Page.reload")
    b.wait("document.querySelector('#policy-status')?.dataset.version==='3' && !document.querySelector('#schedule-panel').hidden")
    assert origin(b, "[data-limit=weekday]") == "Thiết lập riêng"
    assert b.value("document.querySelectorAll('[data-slot][data-private]').length") == 2
    b.value("document.querySelector('#range-start').value='0';document.querySelector('#range-end').value='1';"
            "document.querySelector('#range-end').dispatchEvent(new Event('change'))")
    click(b, "#inherit-range")
    assert b.value("document.querySelectorAll('[data-slot][data-private]').length") == 1
    assert origin(b, "#range-origin") == "Theo gia đình"
    b.publish_reviewed()
    b.wait("document.querySelector('#policy-status').dataset.version==='4'")
    assert read(endpoint, CHILD)["overrides"]["slots"] == {"1": "0"}
    click(b, "#inherit-day")
    b.publish_reviewed()
    b.wait("document.querySelector('#policy-status').dataset.version==='5'")
    assert not read(endpoint, CHILD)["overrides"]["slots"]
    assert save(lab, endpoint, "family", draft())[0] == 201
    policy = view(endpoint, device)[1]["policy"]
    assert policy["schedule"] == "1"*336 and policy["quota"] == custom()["quota"]


def test_rule_removal_and_draft_edits(editor, endpoint):
    b, _, _ = editor
    click(b, "#inherit-all")
    click(b, "#domains [data-remove]")
    assert origin(b, "#removed-domains") == "Thiết lập riêng"
    click(b, "#removed-domains [data-restore]")
    click(b, "#add-domain")
    assert origin(b, "#domains .rule:last-child") == "Thiết lập riêng"
    click(b, "#domains .rule:last-child [data-restore]")
    assert b.value("document.querySelectorAll('#domains .rule').length") == 1
    b.value("const num=document.querySelector('#weekend');num.value=75;num.dispatchEvent(new Event('input',{bubbles:true}))")
    assert origin(b, "[data-limit=weekend]") == "Thiết lập riêng"
    b.publish_reviewed()
    b.wait("document.querySelector('#policy-status').dataset.version==='3'")
    assert read(endpoint, CHILD)["overrides"] == dict(quota={"weekend_sec":4500}, slots={},
                                                       app_rules={}, domain_rules={})


def test_restore_renamed_domain_and_switch_sync_machine(editor, lab, endpoint):
    b, first, url = editor
    from test_enrollment import enrolled
    other = enrolled(lab, endpoint)
    b.call("Page.reload")
    b.wait("document.querySelector('#policy-machine')?.options.length===2")
    click(b, "#sync-options summary")
    b.value("const m=document.querySelector('#policy-machine');m.selectedIndex=1-m.selectedIndex;"
            "m.dispatchEvent(new Event('change'))")
    assert b.value("document.querySelector('#policy-editor').dataset.target") == CHILD
    b.value("const domain=document.querySelector('#domains [name=domain]');domain.value='modified.test';"
            "domain.dispatchEvent(new Event('input',{bubbles:true}))")
    click(b, "#domains [data-restore]")
    assert b.value("document.querySelector('#domains [name=domain]')?.value") == "game.test"
    assert origin(b, "#domains .rule") == "Theo gia đình"
    assert not b.value("document.querySelector('#removed-domains').children.length")
    b.publish_reviewed()
    b.wait("document.querySelector('#domains .origin')?.textContent==='Theo gia đình' && "
           "document.querySelector('#draft-state').textContent.includes('Chưa có thay đổi')")
    for machine in first, other:
        assert view(endpoint, machine)[1]["policy"]["domain_rules"] == draft()["domain_rules"]
    assert read(endpoint, CHILD)["overrides"]["quota"] == custom()["quota"]


def test_no_family_template_does_not_offer_false_restore(lab, endpoint, binary, tmp_path):
    assert save(lab, endpoint, CHILD, draft())[0] == 201
    url = f"https://localhost:{endpoint[0]}/ui/parent/policies/"
    with Browser(binary, tmp_path/"no-template", tmp_path/"certs"/"server.pem") as b:
        visit(b, url+CHILD, "!document.querySelector('#policy-fields').disabled")
        assert origin(b, "[data-limit=weekday]") == "Thiết lập riêng"
        assert b.value("document.querySelector('#scope-note').textContent.includes('xuất bản chính sách chung')")
        assert not b.value("document.querySelector('[data-restore]')")
        assert b.value("document.querySelector('#inherit-all').hidden")
        assert b.value("document.querySelector('#receipt-box').hidden")


@pytest.mark.parametrize("width", [320, 390, 768, 1366])
def test_browser_width_and_controls(editor, width):
    b, _, _ = editor
    b.call("Emulation.setDeviceMetricsOverride", width=width, height=900, deviceScaleFactor=1, mobile=width<768)
    for tab in ("setup", "schedule"):
        click(b, f"[href='#{tab}']")
        assert b.value("document.documentElement.scrollWidth <= innerWidth+1")
        assert b.value("""[...document.querySelectorAll('[data-restore], #inherit-day, #inherit-all, #preview-policy')]
            .filter(el=>el.offsetHeight).every(el=>{el.scrollIntoView({block:'center'});const r=el.getBoundingClientRect();
            return document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('button')===el;})""")
