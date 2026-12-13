"""M12 and Q4-I. Exercise revocation through the parent surface and live device channels."""
import json
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from websockets.exceptions import ConnectionClosed

from server.db import connect
from shared.audit import valid_entry
from shared.deletion import deletion_ack
from test_child_consent import lose_consent, open_session
from test_child_web_session import issue_ticket, redeem
from test_commands import make_client, payload, submit
from test_consent_reconnect import REFRESH, refresh_data
from test_dashboard_policy import draft, publish
from test_deletion import request_id, status, submit as erase
from test_enrollment import SESSION, endpoint, enrolled, guarded_endpoint, lab as base_lab, post, wss
from test_heartbeat import heartbeat
from test_parent_auth import lab, login, request
from test_product_journey import journey
from test_product_lan import lan


def route(device):
    return "/parent/devices/" + device["device_id"] + "/revoke"


def revoke(lab, endpoint, device, *, session=SESSION, fields=None, **options):
    form = {"csrf": lab[1].csrf(session), "confirmation": "revoke"}
    form.update(fields or {})
    return request(endpoint, route(device), method="POST", cookies={"session": session}, form=form, **options)


def audit(endpoint, device):
    path = "/parent/" + device["child_id"] + "/audit/1"
    code, _, body, _ = request(endpoint, path, cookies={"session": SESSION})
    assert code == 200
    return [row for row in json.loads(body)["entries"] if row["kind"] == "revocation"]


def read_state(lab, device):
    with closing(connect(lab[0])) as db:
        return db.execute("""SELECT d.status,k.revoked_at,a.digest IS NOT NULL
            FROM device d LEFT JOIN device_credential k USING(device_id)
            LEFT JOIN device_access a USING(device_id) WHERE d.device_id=?""",
                          (device["device_id"],)).fetchone()


def test_page_requires_confirmation_and_stops_offering_revoked_controls(lab, endpoint):
    device = enrolled(lab, endpoint)
    cookies = {"session": SESSION}
    page = request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert f'action="{route(device)}"' in page
    assert 'name="confirmation" value="revoke" required' in page
    assert "72 giờ" in page and "xóa" in page
    code, headers, _, _ = revoke(lab, endpoint, device)
    assert code == 303 and headers["location"] == "/ui/parent"
    after = request(endpoint, "/ui/parent", cookies=cookies)[2]
    assert route(device) not in after and "Đã thu hồi" in after
    assert device["device_id"] + "/commands" not in after
    assert device["device_id"] + "/policy" not in after


def test_revoke_one_device_disconnects_wss_credentials_tickets_and_child_session(lab, endpoint, tmp_path):
    device, other = enrolled(lab, endpoint), enrolled(lab, endpoint)
    child, sibling = open_session(endpoint, device), open_session(endpoint, other)
    ticket = issue_ticket(endpoint, device)[1]["ticket"]
    client, journal = make_client(device, endpoint, tmp_path)
    with client.session(device["access_token"]) as channel:
        assert revoke(lab, endpoint, device)[0] == 303
        with pytest.raises(ConnectionClosed):
            channel.receive(eligible=True, timeout=3)
        assert channel.ws.close_code == 1008
    assert not journal.pending()
    assert read_state(lab, other) == ("active", None, 1)
    assert heartbeat(endpoint, other)[0] == 200 and heartbeat(endpoint, device)[0] == 401
    wss(endpoint, device["access_token"], False)
    assert post(endpoint, REFRESH, refresh_data(device))[0] == 401
    assert submit(lab, endpoint, payload(device))[0] == 403
    assert publish(lab, endpoint, device, draft())[0] == 403
    assert redeem(endpoint, ticket)[0] == 403
    assert request(endpoint, "/child/requests", cookies={"session": child})[0] == 403
    assert request(endpoint, "/child/requests", cookies={"session": sibling})[0] == 200
    assert publish(lab, endpoint, other, draft())[0] == 201
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM child_web_ticket").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM session WHERE child_id IS NOT NULL AND revoked_at IS NULL"
                          ).fetchone() == (1,)


def test_no_unauthorized_or_ambiguous_revoke(lab, endpoint):
    device = enrolled(lab, endpoint)
    elsewhere = login(endpoint).value
    child = open_session(endpoint, device)
    for session in ("unknown", "admin-session", elsewhere, child):
        assert revoke(lab, endpoint, device, session=session)[0] == 403
    assert revoke(lab, endpoint, device, fields={"csrf": "incorrect"})[0] == 403
    assert request(endpoint, route(device), method="POST", cookies={"session": SESSION},
                   form={"csrf": lab[1].csrf(SESSION)})[0] == 400
    assert revoke(lab, endpoint, device, origin=False)[0] == 403
    assert revoke(lab, endpoint, device, origin=False, headers={"Origin": "https://other.test"})[0] == 403
    for changes in ({"confirmation": "no"}, {"child_id": device["child_id"]}, {"actor": "p1"}):
        assert revoke(lab, endpoint, device, fields=changes)[0] == 400
    assert revoke(lab, endpoint, {"device_id": "unknown"})[0] == 400
    unknown = {"device_id": request_id()}
    assert revoke(lab, endpoint, unknown)[0] == 403
    assert read_state(lab, device) == ("active", None, 1) and not audit(endpoint, device)


def test_concurrent_retry_has_one_encrypted_audit_and_no_activity(lab, endpoint):
    device = enrolled(lab, endpoint)
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(lambda _: revoke(lab, endpoint, device,
                       headers={"X-Forwarded-For": "192.0.2.77"})[0], range(3)))
    assert results == [303] * 3
    event, = audit(endpoint, device)
    did, child = device["device_id"], device["child_id"]
    assert valid_entry(event, child, did) and not valid_entry(event, child, "foreign")
    assert event["actor"] == "p1" and event["source_ip"] in ("127.0.0.1", "::1")
    assert event["target_scope"] == {"device_id": did, "child_id": child}
    assert event["old_values"] == {"status": "active"} and event["new_values"] == {"status": "revoked"}
    assert not valid_entry({**event, "new_values": {"status": "active"}}, child)
    assert not valid_entry({**event, "old_values": {"status": "active", "token": "x"}}, child)
    assert read_state(lab, device) == ("revoked", event["timestamp"], 0)
    with closing(connect(lab[0])) as db:
        row, = db.execute("SELECT actor,source_ip,old_values,new_values FROM audit_entry").fetchall()
        assert all(isinstance(field, bytes) and len(field) >= 29 for field in row)
        assert db.execute("SELECT count(*) FROM activity_event").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM enrollment_binding WHERE device_id=?", (did,)).fetchone() == (1,)


def test_failed_audit_preserves_original_state_and_ticket(lab, endpoint):
    device = enrolled(lab, endpoint)
    child = open_session(endpoint, device)
    ticket = issue_ticket(endpoint, device)[1]["ticket"]
    with closing(connect(lab[0])) as db:
        db.execute("""CREATE TRIGGER stop_revoke BEFORE INSERT ON audit_entry
                      BEGIN SELECT RAISE(ABORT,'controlled failure'); END""")
    assert revoke(lab, endpoint, device)[0] == 503
    assert read_state(lab, device) == ("active", None, 1)
    assert heartbeat(endpoint, device)[0] == 200
    assert request(endpoint, "/child/requests", cookies={"session": child})[0] == 200
    assert redeem(endpoint, ticket)[0] == 303 and not audit(endpoint, device)


@pytest.mark.parametrize("mode", ["expired", "missing", "tamper"])
def test_owner_can_stop_management_even_if_regular_controls_are_unavailable(lab, endpoint, mode):
    device = enrolled(lab, endpoint)
    if mode == "expired":
        with closing(connect(lab[0])) as db:
            db.execute("UPDATE device_credential SET expiry=0")
    else:
        lose_consent(lab, device, mode)
    assert heartbeat(endpoint, device)[0] == 401
    assert revoke(lab, endpoint, device)[0] == 303
    assert read_state(lab, device)[0] == "revoked" and len(audit(endpoint, device)) == 1


def test_rotation_cannot_restore_revoked_device(lab, endpoint):
    device = enrolled(lab, endpoint)
    with ThreadPoolExecutor(2) as pool:
        renewal = pool.submit(post, endpoint, REFRESH, refresh_data(device))
        stop = pool.submit(revoke, lab, endpoint, device)
        assert stop.result()[0] == 303
        code, result = renewal.result()
    assert code in (200, 401)
    if code == 200:
        assert heartbeat(endpoint, result)[0] == 401
        assert post(endpoint, REFRESH, refresh_data(result))[0] == 401
    assert read_state(lab, device)[::2] == ("revoked", 0)
    assert post(endpoint, REFRESH, refresh_data(device))[0] == 401


def test_revoke_neither_erases_data_nor_confirms_pending_erasure(lab, endpoint):
    device = enrolled(lab, endpoint)
    ident = request_id()
    assert publish(lab, endpoint, device, draft())[0] == 201
    assert erase(lab, endpoint, device["child_id"], ident)[0] == 200
    headers = {"Authorization": "Bearer " + device["access_token"]}
    ack = deletion_ack(json.loads(request(endpoint, "/events/state", headers=headers)[2]))
    assert revoke(lab, endpoint, device)[0] == 303
    assert post(endpoint, "/deletion/ack", ack, headers)[0] == 401
    receipt = status(endpoint, ident)[1]
    assert receipt["server_status"] == "agent_pending"
    assert receipt["devices"][0]["device_status"] == "revoked"
    assert receipt["devices"][0]["ack_at"] is None
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM policy_version").fetchone() == (1,)
        assert db.execute("SELECT count(*) FROM child").fetchone()[0] > 0


def test_mobile_parent_confirms_the_exact_device_and_audit(lab, guarded_endpoint, tmp_path):
    import os
    from report_browser import Browser, find_browser
    from test_parent_auth_browser import login_browser, pair_browser, navigate

    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium required for parent dashboard")
        pytest.skip("Chromium not installed")
    origin = f"https://localhost:{guarded_endpoint[0]}"
    with Browser(binary, tmp_path/"revocation-browser", tmp_path/"certs"/"server.pem") as browser:
        browser.mobile()
        login_browser(browser, origin)
        device = pair_browser(browser, guarded_endpoint, origin)
        browser.value("document.querySelector('.revoke summary').click()")
        assert browser.value("document.documentElement.scrollWidth<=innerWidth+1")
        assert browser.value("document.querySelector('.revoke form').checkValidity()") is False
        browser.value("document.querySelector('.revoke button').click()")
        assert read_state(lab, device)[0] == "active"
        check_consent_reset(browser)
        browser.value("document.querySelector('.revoke [name=confirmation]').click()")
        browser.value("document.querySelector('.revoke button').click()")
        browser.wait("location.pathname==='/ui/parent' && document.querySelector('.status.revoked')")
        assert not browser.value("!!document.querySelector('.revoke')")
        assert browser.value("document.querySelector('[data-device]').dataset.device") == device["device_id"]
        assert heartbeat(guarded_endpoint, device)[0] == 401
        navigate(browser, origin + "/ui/parent/login-child/audit/1", ".panel h2")
        assert browser.value("document.querySelector('.panel h2').textContent") == "Thu hồi thiết bị"


def check_consent_reset(browser):
    box = "document.querySelector('.revoke [name=confirmation]')"
    browser.value(box + ".click()")
    assert browser.value(box + ".checked")
    browser.value("document.querySelector('.revoke summary').click()")
    browser.wait("!document.querySelector('.revoke').open && !" + box + ".checked")
    assert not browser.value(box + ".checked")
    browser.value("document.querySelector('.revoke summary').click()")
    browser.value(box + ".click()")
    assert browser.value("(() => {"
                  "const panel=document.querySelector('.revoke'),box=panel.querySelector('[name=confirmation]');"
                  "Object.defineProperty(document,'hidden',{value:true,configurable:true});"
                  "document.dispatchEvent(new Event('visibilitychange'));delete document.hidden;"
                  "return !box.checked && !panel.open && !panel.isConnected;})()")
    browser.value("document.dispatchEvent(new Event('visibilitychange'))")
    browser.wait("document.querySelector('#dashboard')?.dataset.pairReady==='true' && document.querySelector('.revoke')")
    assert not browser.value(box + ".checked")
    assert not browser.value("document.querySelector('.revoke').open")
    browser.value("document.querySelector('.revoke summary').click()")


def test_revocation_keeps_encrypted_activity_and_blocks_new_upload(lab, endpoint, tmp_path):
    from test_offline_sync import batch, event, wire

    device = enrolled(lab, endpoint)
    saved = publish(lab, endpoint, device, draft())[1]
    device["policy_id"] = saved["policy"]["policy_id"]
    first = batch([event(device, lab[1].clock())])
    transport = wire(endpoint, tmp_path)
    assert transport.request("/events", device["access_token"], first)["accepted_count"] == 1
    with closing(connect(lab[0])) as db:
        before = db.execute("SELECT * FROM activity_event").fetchall()
        assert len(before) == 1
        assert revoke(lab, endpoint, device)[0] == 303
        headers = {"Authorization": "Bearer " + device["access_token"]}
        assert post(endpoint, "/events", first, headers)[0] == 401
        assert post(endpoint, "/events", batch([event(device, lab[1].clock())]), headers)[0] == 401
        assert db.execute("SELECT * FROM activity_event").fetchall() == before


def test_stop_targets_only_the_original_device_and_audit_is_bound(lab, endpoint, tmp_path):
    from test_offline_sync import wire

    device, other = enrolled(lab, endpoint), enrolled(lab, endpoint)
    session = open_session(endpoint, other)
    assert revoke(lab, endpoint, device)[0] == 303
    history = audit(endpoint, device)
    assert len(history) == 1
    sibling = wire(endpoint, tmp_path).request("/device/audit/1", other["access_token"])
    assert not sibling["entries"]
    child = request(endpoint, "/child/audit/1", cookies={"session": session})
    assert json.loads(child[2])["entries"] == history
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE audit_entry SET old_values=new_values")
    assert request(endpoint, "/parent/p1-child/audit/1", cookies={"session": SESSION})[0] == 503
    assert read_state(lab, device)[0] == "revoked"


def test_managed_core_stops_using_a_lock_after_parent_revokes(journey, monkeypatch):
    from agent.dns.listener import listening
    from agent.time.managed_quota import ManagedQuota
    from dns_fixture import Resolver
    from test_dns_service import wait_until
    from test_product_journey import configure_workers, enroll, manual, sample
    from test_quota_recovery import APP
    from test_windows_quota_native import running

    sync = ManagedQuota.sync
    configure_workers(monkeypatch, journey.clock)
    monkeypatch.setattr(ManagedQuota, "sync", sync)
    with listening(Resolver().handle) as upstream:
        core = enroll(journey, upstream)
        with running(core):
            assert core.agent_ready.wait(5)
            service = core.runtime
            quota = service.quota
            with quota.runtime.sampling_session():
                wait_until(lambda: quota.runtime.engine.clock.read() is not None)
                assert sample(journey, .5)["mode"] == "allowed"
                assert manual(journey, "lock")["manual_locked"]
                assert sample(journey, 1)["reason"] == "manual"
                assert quota.domain_state().mode == "restricted"
                assert service.lab_application_admission(APP).state == "launch_denied"
                pending = service.sync.sync.outbox.count()
                form = {"csrf": journey.headers["X-CSRF-Token"], "confirmation": "revoke"}
                journey.parent.send(route(core.credentials.scope()), form=form, expected=303)
                wait_until(lambda: core.status()["state"] == "reauthorize")
                assert sample(journey, 1.5)["mode"] == "safe_stop"
                assert not quota.status()["collection"] and not quota.eligible()
                assert quota.domain_state().mode == "safe_stop"
                assert service.lab_application_admission(APP).state == "not_restricted"
                assert service.sync.sync.outbox.count() == pending
                assert core.status()["policy_version"] is None
                assert journey.visits.count(("http", "/auth/device/refresh")) == 1


def test_audit_expiry_does_not_reactivate_or_reaudit_a_revoked_device(lab, endpoint):
    from server.events import Events
    from shared.events import RETENTION_US

    device = enrolled(lab, endpoint)
    assert revoke(lab, endpoint, device)[0] == 303
    state = read_state(lab, device)
    events = Events(lab[0], b"v"*32, ("school.test",))
    events.cleanup(now=state[1] + RETENTION_US - 1)
    assert len(audit(endpoint, device)) == 1
    events.cleanup(now=state[1] + RETENTION_US)
    assert revoke(lab, endpoint, device)[0] == 303
    assert read_state(lab, device) == state and not audit(endpoint, device)
