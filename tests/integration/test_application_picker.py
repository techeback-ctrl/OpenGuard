"""Parent application selection over HTTPS and the existing signed policy route."""
import hashlib
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from uuid import uuid4

import pytest

from agent.service.app_picker_ipc import ApplicationPickerPipe
from agent.sync.app_picker import AgentApplicationPicker
from agent.tray.app_catalog import AppCatalog
from agent.tray.start_menu_apps import StartMenuApp, executable_identity
from report_browser import Browser, find_browser
from server.db import connect
from server.device_auth import digest
from test_dashboard_browser import visit
from test_dashboard_policy import draft, lab, path, publish, view
from test_enrollment import SESSION, endpoint, enrolled, issue, lab as base_lab, post
from test_parent_auth import request
from test_propagation import transport

DEVICE_ROUTE = "/device/app-picker"


def parent_request(lab, endpoint, device, data, session=SESSION, csrf=None):
    return post(endpoint, f"/parent/devices/{device['device_id']}/app-picker", data,
                {"Cookie": "session=" + session, "Origin": f"https://localhost:{endpoint[0]}",
                 "X-CSRF-Token": lab[1].csrf(session) if csrf is None else csrf})


def device_request(endpoint, device):
    status, _, body, _ = request(endpoint, DEVICE_ROUTE,
                                 headers={"Authorization": "Bearer " + device["access_token"]})
    return status, json.loads(body)


def pending_job(endpoint, device):
    for _ in range(30):
        status, value = device_request(endpoint, device)
        assert status == 200
        if value["job"] is not None:
            return value["job"]
        time.sleep(0.03)
    pytest.fail("device did not receive the application request")


def answer(endpoint, device, value):
    return post(endpoint, DEVICE_ROUTE, value, {"Authorization": "Bearer " + device["access_token"]})


def test_picker_rejects_unscoped_requests(lab, endpoint):
    device = enrolled(lab, endpoint)
    with closing(connect(lab[0])) as db:
        db.execute("INSERT INTO session VALUES (?,?,NULL,?,NULL)",
                   (digest("other-parent"), "p2", lab[1].clock() + 10**12))
    assert parent_request(lab, endpoint, device, {}, csrf="wrong")[0] == 403
    assert parent_request(lab, endpoint, device, {}, session="admin-session")[0] == 403
    assert parent_request(lab, endpoint, device, {}, session="other-parent")[0] == 403
    assert request(endpoint, DEVICE_ROUTE)[0] == 401
    assert parent_request(lab, endpoint, device, {"path": "sample.exe"})[0] == 400


def test_picker_lists_and_resolves_the_selected_app(lab, endpoint):
    device = enrolled(lab, endpoint)
    _, code = issue(lab, endpoint)
    status, other = post(endpoint, "/enroll", {"pairing_code": code["pairing_code"], "device_fingerprint": "b" * 64})
    assert status == 200
    options = [{"id": str(uuid4()), "label": "Ứng dụng mẫu"}]
    identity = {"name": "sample.exe", "sha256": "a" * 64}
    with ThreadPoolExecutor(max_workers=1) as pool:
        listing = pool.submit(parent_request, lab, endpoint, device, {})
        job = pending_job(endpoint, device)
        assert job["choice_id"] is None
        assert device_request(endpoint, other) == (200, {"job": None})
        assert answer(endpoint, other, {"request_id": job["request_id"], "apps": options})[0] == 409
        assert answer(endpoint, device, {"request_id": str(uuid4()), "apps": options})[0] == 409
        assert answer(endpoint, device, {"request_id": job["request_id"], "apps": options})[0] == 200
        assert listing.result() == (200, {"apps": options})
        assert device_request(endpoint, device) == (200, {"job": None})

        selection = pool.submit(parent_request, lab, endpoint, device, {"choice_id": options[0]["id"]})
        job = pending_job(endpoint, device)
        assert job["choice_id"] == options[0]["id"]
        assert answer(endpoint, device, {"request_id": job["request_id"], "app": identity})[0] == 200
        assert selection.result() == (200, {"app": identity})
    assert view(endpoint, device)[1]["policy"] is None


def test_picker_checks_parent_session_again_before_showing_names(lab, endpoint):
    device = enrolled(lab, endpoint)
    with ThreadPoolExecutor(max_workers=1) as pool:
        result = pool.submit(parent_request, lab, endpoint, device, {})
        job = pending_job(endpoint, device)
        with closing(connect(lab[0])) as db:
            db.execute("UPDATE session SET revoked_at=0 WHERE session_id_digest=?", (digest(SESSION),))
        options = [{"id": str(uuid4()), "label": "Ứng dụng mẫu"}]
        assert answer(endpoint, device, {"request_id": job["request_id"], "apps": options})[0] == 200
        assert result.result()[0] == 403


class PairedCredential:
    def __init__(self, token):
        self.token = token

    def __call__(self):
        return self.token

    def current(self, token):
        return self.token == token


def answer_from_agent(endpoint, device, pipe, catalog, choice):
    pending_job(endpoint, device)
    stop = threading.Event()
    with ThreadPoolExecutor(max_workers=1) as pool:
        cycle = pool.submit(pipe.picker.poll_once, stop)
        try:
            for _ in range(150):
                work = pipe.dispatch({"operation": "app_picker_pull"}, pipe.expected)
                if work["job"] is not None:
                    break
                time.sleep(0.01)
            job = work["job"]
            assert job is not None and job["choice_id"] == choice
            result = catalog.answer(choice, work["generation"], lambda: True)
            message = {"operation": "app_picker_finish", "request_id": job["request_id"], "result": result}
            assert pipe.dispatch(message, pipe.expected) == {"received": True}
            cycle.result(timeout=3)
            return result
        finally:
            stop.set()


def app_fixture(endpoint, device, tmp_path):
    creds = PairedCredential(device["access_token"])
    relay = AgentApplicationPicker(transport(endpoint, tmp_path), creds, lambda: 0)
    pipe = ApplicationPickerPipe("ogk-report-test-apps", "test-sid", 17, relay)
    label = "Ứng dụng mẫu"
    executable = tmp_path / "sample.exe"
    executable.write_bytes(b"MZsample")
    entry = StartMenuApp(label, tmp_path / (label + ".lnk"), executable)
    catalog = AppCatalog(lambda _: [entry], lambda app, current: executable_identity(app.target, current))
    return pipe, catalog, label


@pytest.fixture
def app_browser_binary():
    binary = find_browser()
    if not binary:
        if os.getenv("GITHUB_ACTIONS") == "true":
            pytest.fail("Chromium needed for application picker acceptance")
        pytest.skip("Chromium unavailable")
    return binary


def test_parent_can_choose_app_by_display_name(lab, endpoint, tmp_path, synthetic_agent_storage, app_browser_binary):
    device = enrolled(lab, endpoint)
    origin = f"https://localhost:{endpoint[0]}"
    pipe, catalog, label = app_fixture(endpoint, device, tmp_path)
    with Browser(app_browser_binary, tmp_path / "app-picker-profile", tmp_path / "certs" / "server.pem") as browser:
        browser.mobile()
        visit(browser, origin + "/ui" + path(device), "!document.querySelector('#policy-fields').disabled")
        assert browser.value("!!document.querySelector('#load-apps')")
        assert browser.value("!document.querySelector('#add-app') && !document.querySelector('#apps').children.length")
        browser.value("document.querySelector('#load-apps').click()")
        option, = answer_from_agent(endpoint, device, pipe, catalog, None)["apps"]
        assert set(option) == {"id", "label"}
        choice_id = option["id"]
        selector = json.dumps(f'#device-apps option[value="{choice_id}"]')
        browser.wait(f"document.querySelector({selector})")
        browser.value("document.querySelector('#device-apps').selectedIndex = 1;"
                      "document.querySelector('#device-apps').dispatchEvent(new Event('change'));"
                      "document.querySelector('#choose-app').click()")
        identity = {"name": "sample.exe", "sha256": hashlib.sha256(b"MZsample").hexdigest()}
        assert answer_from_agent(endpoint, device, pipe, catalog, choice_id) == {"app": identity}
        browser.wait("document.querySelector('#apps [data-app-label]')?.textContent === " + json.dumps(label))
        assert browser.value("!document.querySelector('#apps input, #apps details')")
        assert browser.value("!document.querySelector('#apps').innerText.includes('sample.exe')")
        assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")
        browser.value("document.querySelector('#weekday').value = 1800;"
                      "document.querySelector('#weekend').value = 3600;"
                      "document.querySelector('#confirm-policy').click();"
                      "document.querySelector('#publish-policy').click()")
        browser.wait("document.querySelector('#policy-status').dataset.version === '1'")
        assert view(endpoint, device)[1]["policy"]["app_rules"] == [{**identity, "action": "block"}]


def test_parent_can_edit_saved_app_rules_without_technical_fields(lab, endpoint, tmp_path, app_browser_binary):
    device = enrolled(lab, endpoint)
    original = draft()
    legacy, = original["app_rules"]
    original["app_rules"].append({"name": "notes.exe", "sha256": legacy["sha256"], "action": "allow"})
    assert publish(lab, endpoint, device, original)[0] == 201
    origin = f"https://localhost:{endpoint[0]}"
    with Browser(app_browser_binary, tmp_path / "saved-app-rules", tmp_path / "certs" / "server.pem") as browser:
        visit(browser, origin + "/ui" + path(device), "document.querySelector('#policy-status').dataset.version==='1'")
        assert browser.value("Array.from(document.querySelectorAll('#apps [data-app-label]'), el => el.textContent)") == [
            "game", "notes"]
        assert browser.value("!document.querySelector('#apps input, #apps details')")
        browser.value("document.querySelectorAll('#apps [name=app-action]')[0].value = 'allow';"
                      "document.querySelectorAll('#apps [data-remove]')[1].click();"
                      "document.querySelector('#confirm-policy').click();"
                      "document.querySelector('#publish-policy').click()")
        browser.wait("document.querySelector('#policy-status').dataset.version==='2'")
        current = view(endpoint, device)[1]["policy"]
        assert current["app_rules"] == [{**legacy, "action": "allow"}]
        assert current["domain_rules"] == original["domain_rules"]
