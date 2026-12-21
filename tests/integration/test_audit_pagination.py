"""T077/T084. Device history across a full policy pair larger than the pipe budget."""
from concurrent.futures import Future
import os
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.service.audit_ipc import AuditPipeClient, audit_dispatch
from agent.sync.audit_source import ChildAuditSource, UNAVAILABLE
from agent.tray.audit import AuditPanel
from shared.audit import MAX_PAGE
from shared.policy import canonical
from test_audit import get
from test_dashboard_policy import draft, publish
from test_enrollment import lab as base_lab, endpoint
from test_offline_sync import wire
from test_report_ui import CHILD_SESSION
from test_requests import lab, device

LARGE = {"status": "large_entry", "audit": None}


@pytest.fixture
def mock_history_buttons(monkeypatch):
    monkeypatch.setattr("agent.tray.child_cards.button", Mock())


def panel_for(read):
    panel = object.__new__(AuditPanel)
    panel.closed, panel.future, panel.job = False, None, None
    panel.text, panel.next, panel.parent, panel.executor = Mock(), Mock(), Mock(), Mock()
    panel.expanded, panel.model, panel.offset = set(), None, 0
    panel.text.yview.return_value = (0., 1.)
    panel.output = ""
    def clear(*args):
        panel.output = ""
    def append(index, value, *tags):
        panel.output += value
    panel.text.delete.side_effect = clear
    panel.text.insert.side_effect = append
    panel.read, panel.next_page = read, None

    def submit(fn, page):
        result = Future()
        result.set_result(fn(page))
        return result

    panel.executor.submit.side_effect = submit
    return panel


def device_panel(endpoint, device, tmp_path):
    scope = SimpleNamespace(device=device["device_id"], child=device["child_id"])
    source = ChildAuditSource(wire(endpoint, tmp_path), lambda: device["access_token"], scope)
    client = object.__new__(AuditPipeClient)
    identity = ("S-1-5-21-100", 7)
    client.exchange = lambda message: audit_dispatch(message, identity, identity, source)
    return panel_for(Mock(wraps=client.read_audit))


def large_draft(version):
    data = draft(version)
    prefix = ".".join(["a" * 50] * 4)
    data["domain_rules"] = [
        dict(domain=f"{prefix}.v{version}d{i}.test", include_subdomains=False, action="block")
        for i in range(250)]
    assert 65_000 < len(canonical(data)) < 75_000
    return data


def web_entries(endpoint, device, page):
    status, parent = get(endpoint, f'/parent/{device["child_id"]}/audit/{page}')
    child_status, child = get(endpoint, f"/child/audit/{page}", CHILD_SESSION)
    assert status == child_status == 200 and parent["entries"] == child["entries"]
    return parent["entries"]


@pytest.mark.parametrize("small_head", [False, True])
@pytest.mark.usefixtures("mock_history_buttons")
def test_oversized_pair_requires_an_explicit_click(lab, endpoint, device, tmp_path, small_head):
    for version in (1, 2):
        assert publish(lab, endpoint, device, large_draft(version))[0] == 201
    if small_head:
        assert publish(lab, endpoint, device, draft(3))[0] == 201
    rows = web_entries(endpoint, device, 1)
    index = int(small_head)
    assert len(rows) == 3 + index and len(canonical([rows[index]])) > 120_000
    for field, version in (("old_values", 1), ("new_values", 2)):
        assert rows[index][field]["domain_rules"] == large_draft(version)["domain_rules"]
    panel = device_panel(endpoint, device, tmp_path)
    panel.refresh(1)
    if small_head:
        assert panel.future.result()["audit"]["entries"] == rows[:1]
        panel.poll()
        assert panel.next_page == 2
        panel.older()
    assert panel.future.result() == LARGE
    panel.poll()
    assert panel.next_page == index + 2
    panel.next.configure.assert_called_with(state="normal")
    assert "Cũ hơn" in panel.output and panel.read.call_count == index + 1
    panel.parent.after.call_args.args[1]()  # Timer rechecks the same entry.
    assert panel.page == index + 1 and panel.next_page is None
    panel.poll()
    panel.older()
    assert panel.page == index + 2 and panel.read.call_count == index + 3
    assert panel.future.result()["audit"]["entries"] == rows[index + 1:]
    panel.poll()
    assert panel.next_page is None and "Thay đổi chính sách" in panel.output
    panel.next.configure.assert_called_with(state="disabled")


@pytest.mark.usefixtures("mock_history_buttons")
def test_full_page_uses_server_position(lab, endpoint, device, tmp_path):
    for version in range(1, 11):
        assert publish(lab, endpoint, device, draft(version))[0] == 201
    panel = device_panel(endpoint, device, tmp_path)
    panel.refresh(1)
    first = panel.future.result()["audit"]["entries"]
    assert len(first) == 10 and first == web_entries(endpoint, device, 1)
    panel.poll()
    assert panel.next_page == 11
    panel.older()
    last = panel.future.result()["audit"]["entries"]
    assert len(last) == 1 and last == web_entries(endpoint, device, 11)
    assert [row["new_values"]["version"] for row in first + last] == list(range(11, 0, -1))
    panel.poll()
    assert panel.next_page is None


@pytest.mark.parametrize("page,reply", [
    (MAX_PAGE, LARGE), (True, LARGE), (0, LARGE), (2, UNAVAILABLE),
    (2, {"status": "large_entry"}), (2, {**LARGE, "audit": {}}), (2, {**LARGE, "extra": 1}),
    (2, {"status": "online", "audit": dict(page=2, entries=[], next_page=3, server_time_utc=1)}),
    (2, {"status": "online", "audit": dict(page=2, entries=[{}], next_page=3, server_time_utc=1)}),
    (2, {"status": "online", "audit": dict(page=1, entries=[], next_page=None, server_time_utc=1)}),
])
@pytest.mark.usefixtures("mock_history_buttons")
def test_no_navigation_on_limit_or_unverified_result(page, reply):
    panel = panel_for(Mock(return_value=reply))
    panel.refresh(page)
    panel.poll()
    assert panel.next_page is None and "Cũ hơn" not in panel.output
    panel.next.configure.assert_called_with(state="disabled")
    panel.older()
    panel.read.assert_called_once_with(page)


@pytest.mark.usefixtures("mock_history_buttons")
def test_empty_tail_does_not_claim_no_history():
    empty = dict(entries=[], next_page=None, page=MAX_PAGE, server_time_utc=1)
    panel = panel_for(Mock(side_effect=[LARGE, {"status": "online", "audit": empty}]))
    panel.refresh(MAX_PAGE - 1)
    panel.poll()
    assert panel.next_page == MAX_PAGE
    panel.older()
    panel.poll()
    text = panel.output
    assert "Chưa có thay đổi" not in text and "cũ hơn" in text
    assert panel.next_page is None


@pytest.mark.skipif(sys.platform != "win32" or os.getenv("OGK_WINDOWS_LAB") != "1",
                    reason="authorized Windows synthetic Lab only")
def test_oversized_history_through_windows_pipe(lab, endpoint, device, tmp_path):
    import tkinter as tk
    from agent.service.audit_ipc import AuditReportPipe
    from agent.service.ipc import caller
    from agent.storage.acl import own_created_objects
    from test_windows_native import name, running_pipe
    from test_windows_quota_native import wait_ui

    for version in (1, 2):
        assert publish(lab, endpoint, device, large_draft(version))[0] == 201
    scope = SimpleNamespace(device=device["device_id"], child=device["child_id"])
    source = ChildAuditSource(wire(endpoint, tmp_path), lambda: device["access_token"], scope)
    pipe = name()
    server = AuditReportPipe(pipe, *caller(), lambda _: None, None, source)
    client = AuditPipeClient(pipe, os.getpid())
    with own_created_objects(), running_pipe(server):
        window = tk.Tk()
        try:
            panel = AuditPanel(window, client.read_audit)
            panel.frame.pack(fill="both", expand=True)
            wait_ui(window, lambda: panel.future is None, stage="large history item")
            assert panel.next_page == 2 and "Cũ hơn" in panel.text.get("1.0", "end")
            panel.next.invoke()
            wait_ui(window, lambda: panel.future is None, stage="older history")
            assert panel.page == 2 and panel.next_page is None
            assert panel.text.get("1.0", "end").count("Thay đổi chính sách") == 2
            panel.first.invoke()
            wait_ui(window, lambda: panel.future is None, stage="return to latest")
            assert panel.page == 1 and panel.next_page == 2
        finally:
            window.destroy()
