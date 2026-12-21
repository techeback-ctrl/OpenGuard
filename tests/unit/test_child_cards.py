"""Synthetic Windows dashboard, no service or network."""
from types import SimpleNamespace
import sys
import time

import pytest


def test_approval_is_distinct_from_application():
    from agent.tray.child_cards import decision

    row = dict(kind="extra_time", status="granted", effect=dict(minutes=30, status="queued"))
    assert decision(row) == ("Đã duyệt +30 phút", "blue")
    row["effect"]["status"] = "applied"
    assert decision(row) == ("Đã áp dụng +30 phút", "green")
    row["effect"]["status"] = "expired"
    assert decision(row)[1] == "red"


def test_policy_change_and_local_time():
    from agent.tray.child_cards import changes, local_time
    assert local_time(0) == "01/01/1970 · 07:00"
    old = dict(quota=dict(weekday_sec=3600, weekend_sec=300), schedule=[], app_rules=[], domain_rules=[])
    new = dict(old, quota=dict(weekday_sec=5400, weekend_sec=300))
    assert changes(dict(kind="policy", old_values=old, new_values=new)) == [
        ("Ngày thường", "1 giờ", "1 giờ 30 phút")]


def test_rankings_keep_distinct_units():
    from agent.tray.child_charts import ranking
    data = dict(top_domains=[dict(subject="example.org", query_count=8)],
                blocked_domains=[dict(subject="example.org", blocked_count=2)])
    assert ranking(data, True, "all") == [("example.org", 8, 2)]
    assert ranking(data, True, "blocked") == [("example.org", None, 2)]
    assert ranking(data, True, "allowed") == [("example.org", 8, None)]


def models():
    day = dict(date="2026-12-21", app_duration_sec=90, domain_query_count=8, blocked_count=2)
    report = dict(day, days=[day], top_apps=[dict(subject="paint.exe", duration_sec=90)],
                  top_domains=[dict(subject="example.org", query_count=8)], blocked_apps=[],
                  blocked_domains=[dict(subject="example.org", blocked_count=2)],
                  blocked_app_count=0, blocked_domain_count=2, next_expiry_utc=None, remaining_seconds=None)
    row = dict(kind="extra_time", status="granted", effect=dict(minutes=30, status="queued"),
               requested_at=0, decided_at=1, request_id="id")
    entry = dict(kind="command", actor="guardian", timestamp=1, source_ip="127.0.0.1",
                 target_scope=dict(child_id="kid", device_id="device"), audit_id="id",
                 old_values=dict(status="not_created"), new_values=dict(status="queued", kind="lock"))
    return (dict(status="online", last_success=0, local_pending=0, report=report),
            dict(status="online", requests=[row], last_success=1),
            dict(status="online", audit=dict(entries=[entry], server_time_utc=2, next_page=None, page=1)))


def settle(root, board):
    end = time.monotonic() + 4
    while any(p.future for p in board.panels) and time.monotonic() < end:
        root.update()
        time.sleep(.01)
    assert all(p.future is None for p in board.panels)
    root.update()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows Tk")
def test_windows_dashboard_switch_filter_expand_and_clear():
    import tkinter as tk
    from agent.tray.child_dashboard import DashboardWindow
    data, replies, history = models()
    clients = SimpleNamespace(report=SimpleNamespace(read=lambda _: data),
                              requests=SimpleNamespace(list=lambda: replies),
                              audit=SimpleNamespace(read_audit=lambda _: history))
    root = tk.Tk()
    root.withdraw()
    errors = []
    root.report_callback_exception = lambda *args: errors.append(args[1])
    board = DashboardWindow(root, clients)
    try:
        settle(root, board)
        report, requests, audit = board.panels
        assert "paint.exe" in report.text.get("1.0", "end")
        report.select("web", True)
        report.select("filter", "blocked")
        assert "example.org" in report.text.get("1.0", "end")
        assert "paint.exe" not in report.text.get("1.0", "end")
        assert "Đã duyệt +30 phút" in requests.text.get("1.0", "end")
        replies["requests"][0]["effect"]["status"] = "applied"
        requests.refresh()
        settle(root, board)
        assert "Mới  ·  Đã áp dụng +30 phút" in requests.text.get("1.0", "end")
        assert "127.0.0.1" not in audit.text.get("1.0", "end")
        audit.toggle("id")
        assert "127.0.0.1" in audit.text.get("1.0", "end")
        for model, panel in zip((data, replies, history), board.panels):
            model["status"] = "unavailable"
            panel.refresh()
        settle(root, board)
        for panel in board.panels:
            assert not any(s in panel.text.get("1.0", "end") for s in ("example.org", "+30 phút", "127.0.0.1"))
        assert not errors
    finally:
        board.close()


@pytest.mark.skipif(sys.platform != "win32", reason="Windows Tk")
def test_real_buttons_and_week_chart():
    import tkinter as tk
    from agent.tray.child_dashboard import DashboardWindow
    data, replies, history = models()
    posted, errors = [], []
    clients = SimpleNamespace(report=SimpleNamespace(read=lambda _: data),
                              requests=SimpleNamespace(list=lambda: replies, submit=lambda x:
                                                       posted.append(x) or {"status": "accepted"}),
                              audit=SimpleNamespace(read_audit=lambda _: history))
    root = tk.Tk()
    root.withdraw()
    root.attributes("-alpha", 0)
    root.report_callback_exception = lambda *args: errors.append(args[1])
    board = DashboardWindow(root, clients)
    try:
        root.deiconify()
        settle(root, board)
        report, requests, audit = board.panels
        report.period.set("week")
        report.refresh()
        settle(root, board)
        canvases = [c for c in report.text.winfo_children() if c.winfo_class() == "Canvas"]
        assert len(canvases) == 3
        assert all(c.find_all() and c.winfo_width() > 400 for c in canvases)
        buttons = [b for b in report.text.winfo_children() if b.winfo_class() == "TButton"]
        next(b for b in buttons if b.cget("text") == "Trang web").invoke()
        assert "example.org" in report.text.get("1.0", "end")
        requests.frame.master.select(requests.frame)
        root.update()
        exercise_form(root, board, requests, posted)
        audit.frame.master.select(audit.frame)
        root.update()
        audit.text.winfo_children()[0].invoke()
        assert "127.0.0.1" in audit.text.get("1.0", "end")
        assert not errors
    finally:
        board.close()


def exercise_form(root, board, requests, posted):
    requests.app.invoke()
    requests.subject.insert(0, "paint.exe")
    requests.domain.invoke()
    assert not requests.subject.get()
    requests.use_block_domain("example.org")
    root.update()
    assert not posted and requests.subject.winfo_ismapped()
    requests.send.invoke()
    settle(root, board)
    assert len(posted) == 1 and posted[0]["subject"] == "example.org"
    requests.extra.invoke()
    assert len(posted) == 1
    requests.send.invoke()
    settle(root, board)
    assert len(posted) == 2 and posted[1]["kind"] == "extra_time"
