"""T086: exercise the driver against a real loopback WebSocket without Chromium."""
import io
import json
from threading import Event, Thread
from unittest.mock import Mock

import pytest
from websockets.sync.server import serve

import report_browser


def stub_chromium(monkeypatch, profile, url):
    process = Mock()
    process.poll.return_value = None
    monkeypatch.setattr(report_browser.subprocess, "Popen", Mock(return_value=process))
    monkeypatch.setattr(report_browser, "certificate_spki", lambda _: "fixture")
    (profile / "DevToolsActivePort").write_text("12345\n")
    page = {"type": "page", "webSocketDebuggerUrl": url}
    opener = Mock()
    opener.open.return_value = io.BytesIO(json.dumps([page]).encode())
    monkeypatch.setattr(report_browser, "build_opener", lambda _: opener)
    return process


@pytest.mark.filterwarnings(r"error:connect\(\) must be used as a context manager:DeprecationWarning")
@pytest.mark.parametrize("fail_startup", [False, True])
def test_driver_closes_connection_and_process(monkeypatch, tmp_path, fail_startup):
    closed = Event()
    calls = []

    def respond(ws):
        try:
            for message in ws:
                request = json.loads(message)
                calls.append(request["method"])
                key = "error" if fail_startup else "result"
                ws.send(json.dumps({"id": request["id"], key: {}}))
        finally:
            closed.set()

    with serve(respond, "127.0.0.1", 0) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        port = server.socket.getsockname()[1]
        process = stub_chromium(monkeypatch, tmp_path, f"ws://127.0.0.1:{port}/page")
        driver = report_browser.Browser("fixture", tmp_path, None)
        if fail_startup:
            with pytest.raises(AssertionError, match="browser command failed: Page.enable"):
                with driver:
                    pytest.fail("driver entered after a failed setup command")
        else:
            with driver as browser:
                browser.call("Runtime.enable")
                assert not closed.is_set()
        assert closed.wait(3)
        process.terminate.assert_called_once_with()
        process.wait.assert_called_once_with(timeout=5)
    worker.join(3)
    assert not worker.is_alive()
    assert calls == (["Page.enable"] if fail_startup else
                     ["Page.enable", "Network.enable", "Runtime.enable"])
