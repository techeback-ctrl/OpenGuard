"""Real DashboardWindow, panel lifecycles and futures with synthetic Tk and SCM."""
import sys
import threading
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.tray.child_dashboard import DashboardWindow, dashboard_clients

NAME = "OpenGuardKidsLab-" + "a"*32


class Pipe:
    def __init__(self):
        self.pid = 23
        self.calls = []
        self.entered, self.release, self.overlap = (threading.Event() for _ in range(3))
        self.slow = "report"
        self.owner = threading.get_ident()

    def record(self, operation):
        assert threading.get_ident() != self.owner
        self.calls.append(operation)
        if operation == self.slow:
            self.entered.set()
            assert self.release.wait(6)
        elif not self.release.is_set():
            self.overlap.set()
        return {"status": "online"}

    def read(self, period):
        return self.record("report")

    def list(self):
        return {**self.record("list"), "requests": [], "last_success": None}

    def read_audit(self, page):
        return self.record("audit")

    def issue_web(self, consent, current):
        assert current()
        return self.record("ticket")

    def submit(self, data):
        return self.record("submit")


def ui(monkeypatch):
    tk = SimpleNamespace(ttk=Mock(), Text=Mock(),
                         StringVar=lambda master, value: SimpleNamespace(get=lambda: value, set=Mock()))
    monkeypatch.setitem(sys.modules, "tkinter", tk)
    return Mock()


def test_dashboard_only_shows_windows_tabs(monkeypatch):
    root = ui(monkeypatch)
    clients = dashboard_clients(NAME, 23, lookup=lambda _: None)
    board = DashboardWindow(root, clients)
    try:
        tabs = sys.modules["tkinter"].ttk.Notebook.return_value
        assert [call.kwargs["text"] for call in tabs.add.call_args_list] == ["Báo cáo", "Yêu cầu", "Lịch sử"]
        assert len(board.panels) == 3
    finally:
        board.close()


@contextmanager
def loading(monkeypatch):
    pipe = Pipe()
    clients = dashboard_clients(NAME, pipe.pid, lookup=lambda _: pipe.pid)
    for client in vars(clients).values():
        client.client = lambda name, pid: pipe
    from agent.tray.child_web import WebSessionPanel

    board = DashboardWindow(ui(monkeypatch), clients)
    # Exercise legacy ticket cancellation on a shared worker only in this fixture.
    board.panels.append(WebSessionPanel(board.window, clients.web, executor=board.worker))
    try:
        assert pipe.entered.wait(3)
        yield board, pipe
    finally:
        pipe.release.set()
        board.close()


def test_window_dispatches_only_one_transaction_per_pipe(monkeypatch):
    with loading(monkeypatch) as (board, pipe):
        *reads, web = board.panels
        web.start()
        futures = [panel.future for panel in board.panels]
        assert not pipe.overlap.wait(.15)
        assert pipe.calls == ["report"] and all(not future.done() for future in futures)
        pipe.release.set()
        assert all(f.result(timeout=3)["status"] == "online" for f in futures)
        assert pipe.calls == ["report", "list", "audit", "ticket"]


def test_pid_change_while_waiting_discards_first_result_and_sends_nothing_else(monkeypatch):
    with loading(monkeypatch) as (board, pipe):
        board.panels[-1].start()
        assert not pipe.overlap.wait(.15)
        pipe.pid = 24
        pipe.release.set()
        assert all(panel.future.result(timeout=3)["status"] == "unavailable" for panel in board.panels)
        assert pipe.calls == ["report"]


@pytest.mark.parametrize("close", ["window", "destroy", "parent", "revoke"])
def test_close_never_waits_for_report_or_runs_queued_operations(monkeypatch, close):
    with loading(monkeypatch) as (board, pipe):
        board.panels[-1].start()
        first, *pending = [panel.future for panel in board.panels]
        if close == "window":
            board.close()
        elif close == "destroy":
            board.destroyed(SimpleNamespace(widget=board.window))
        else:
            parent = SimpleNamespace(is_alive=lambda: close != "parent")
            stop = SimpleNamespace(is_set=lambda: close == "revoke")
            board.tick(parent, stop, Mock())
        assert board.closed and not first.done() and all(f.cancelled() for f in pending)
        assert all(panel.closed and panel.future is None for panel in board.panels)
        pipe.release.set()
        assert first.result(timeout=3)["status"] == "online"
        assert pipe.calls == ["report"]
        board.close()


def test_hidden_web_tab_cancels_unsent_ticket_without_closing_other_panels(monkeypatch):
    with loading(monkeypatch) as (board, pipe):
        report, requests, audit, web = board.panels
        web.start()
        ticket = web.future
        web.hidden(SimpleNamespace(widget=web.frame))
        assert ticket.cancelled()
        web.poll()
        assert web.future is None
        pipe.release.set()
        for panel in (report, requests, audit):
            assert panel.future.result(timeout=3)["status"] == "online"
        assert pipe.calls == ["report", "list", "audit"]
        web.start()
        assert web.future.result(timeout=3)["status"] == "online"
        assert pipe.calls.count("ticket") == 1


def test_disposing_one_panel_does_not_cancel_the_other_tabs(monkeypatch):
    with loading(monkeypatch) as (board, pipe):
        report, requests, audit, web = board.panels
        queued = requests.future
        requests.dispose()
        assert queued.cancelled()
        pipe.release.set()
        web.start()
        for panel in (report, audit, web):
            assert panel.future.result(timeout=3)["status"] == "online"
        assert pipe.calls == ["report", "audit", "ticket"]


@pytest.mark.parametrize("loss", ["pid", "close"])
def test_no_queued_write_after_identity_loss_or_close(monkeypatch, loss):
    with loading(monkeypatch) as (board, pipe):
        report, requests, audit, web = board.panels
        pipe.release.set()
        for panel in (report, requests, audit):
            panel.future.result(timeout=3)
        requests._poll(False)
        report._poll("day")
        pipe.entered.clear()
        pipe.release.clear()
        pipe.overlap.clear()
        report.refresh()
        assert pipe.entered.wait(3)
        requests.submit("extra_time")
        write, first = requests.future, report.future
        assert not pipe.overlap.wait(.15)
        if loss == "close":
            board.close()
            assert write.cancelled()
        else:
            pipe.pid = 24
        pipe.release.set()
        first.result(timeout=3)
        if loss == "pid":
            assert write.result(timeout=3)["status"] == "uncertain"
        assert "submit" not in pipe.calls


def emulate_pipe(monkeypatch, during_open, during_send):
    from agent.service import ipc

    handle, native, pipe = Mock(), Mock(), Mock()
    native.CreateFile.return_value = handle
    pipe.WaitNamedPipe.side_effect = during_open
    monkeypatch.setitem(sys.modules, "win32pipe", pipe)
    monkeypatch.setitem(sys.modules, "win32file", native)
    monkeypatch.setitem(sys.modules, "pywintypes", SimpleNamespace(error=OSError))
    monkeypatch.setattr(ipc, "server_pid", lambda _: 23)
    sent = Mock(side_effect=during_send)
    monkeypatch.setattr(ipc, "send", sent)
    monkeypatch.setattr(ipc, "read_message", lambda *_: {"status": "accepted", "request": {}})
    return handle, sent


@pytest.mark.parametrize("stage", ["opening", "sent"])
def test_service_replaced_while_opening_or_after_single_write(monkeypatch, stage):
    pid = [23]
    clients = dashboard_clients(NAME, 23, lookup=lambda _: pid[0])

    def replace(at):
        if at == stage:
            pid[0] = 34

    handle, sent = emulate_pipe(monkeypatch, lambda *_: replace("opening"), lambda *_: replace("sent"))
    value = clients.requests.submit({"request_id": "synthetic"})
    assert value == {"status": "uncertain", "request": None}
    assert sent.call_count == int(stage == "sent")
    handle.Close.assert_called_once()


@pytest.mark.parametrize("action", ["hide", "close"])
def test_no_web_ticket_if_tab_disappears_while_opening_pipe(monkeypatch, action):
    from agent.tray.child_web import WebSessionPanel

    entered, release = threading.Event(), threading.Event()

    def wait(*_):
        entered.set()
        assert release.wait(5)

    handle, sent = emulate_pipe(monkeypatch, wait, None)
    clients = dashboard_clients(NAME, 23, lookup=lambda _: 23)
    web = WebSessionPanel(ui(monkeypatch), clients.web)
    try:
        web.start()
        pending = web.future
        assert entered.wait(3)
        if action == "hide":
            web.hidden(SimpleNamespace(widget=web.frame))
        else:
            web.dispose()
        release.set()
        assert pending.result(timeout=3)["status"] == "unavailable"
        sent.assert_not_called()
        handle.Close.assert_called_once()
    finally:
        release.set()
        web.dispose()


def test_manual_retry_keeps_request_id_and_never_replays_by_itself(monkeypatch):
    with loading(monkeypatch) as (board, pipe):
        pipe.release.set()
        requests = board.panels[1]
        requests.future.result(timeout=3)
        requests._poll(False)
        posted = []

        def uncertain(data):
            posted.append(data.copy())
            raise OSError("response lost")

        pipe.submit = uncertain
        requests.submit("extra_time")
        requests.future.result(timeout=3)
        requests._poll(True)
        requests.future.result(timeout=3)
        requests._poll(False)
        assert posted == [requests.pending]
        requests.submit()
        requests.future.result(timeout=3)
        assert len(posted) == 2 and posted[0] == posted[1] == requests.pending


def test_reopen_shows_original_request_and_retries_by_id_only_after_click(monkeypatch):
    import uuid

    with loading(monkeypatch) as (board, pipe):
        panel, posted = board.panels[1], []
        data = {"request_id": str(uuid.uuid4()), "kind": "mistaken_block",
                "subject_type": "app", "subject": "fixture.exe"}
        reply = {"status": "online", "requests": [], "retry": data, "last_success": 1}
        pipe.list = lambda: reply.copy()
        pipe.submit = lambda value: posted.append(value) or {"status": "uncertain", "request": None}
        pipe.release.set()
        panel.future.result(timeout=3)
        panel._poll(False)
        assert not posted and panel.pending == data
        assert "fixture.exe" in str(panel.text.insert.call_args)
        panel.kind.set.assert_called_with("app")
        panel.subject.insert.assert_called_with(0, "fixture.exe")
        assert "disabled" in str(panel.subject.configure.call_args)
        panel.submit()
        panel.future.result(timeout=3)
        assert posted == [{"request_id": data["request_id"]}]
        reply.update(status="unavailable", requests=[], last_success=None)
        reply.pop("retry")
        panel._poll(True)
        panel.future.result(timeout=3)
        panel._poll(False)
        assert panel.pending is None and "fixture.exe" not in str(panel.text.insert.call_args)
        panel.kind.set.assert_called_with("domain")
        panel.subject.delete.assert_called_with(0, "end")
        assert any(call.kwargs.get("state") == "disabled" for call in panel.retry.configure.call_args_list[-2:])
        panel.submit()
        assert panel.future is None
        assert len(posted) == 1
        reply.update(status="online",last_success=2,retry=None)
        panel.notice.configure.reset_mock()
        panel.refresh()
        panel.future.result(timeout=3)
        panel._poll(False)
        from agent.tray.requests import HINT
        panel.notice.configure.assert_any_call(text=HINT)


def test_closed_dashboard_does_not_send_while_opening_request_pipe(monkeypatch):
    stop = threading.Event()
    client = dashboard_clients(NAME, 23, lookup=lambda _: None if stop.is_set() else 23)
    handle, sent = emulate_pipe(monkeypatch, lambda *_: stop.set(), None)
    assert client.requests.submit({"request_id": "synthetic"})["status"] == "uncertain"
    sent.assert_not_called()
    handle.Close.assert_called_once()
