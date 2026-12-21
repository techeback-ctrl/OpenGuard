"""T045/T050 synthetic DNS and read-only native messaging boundaries."""
import io
import json
import subprocess
import struct
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from dnslib import DNSRecord, RCODE
import pytest

from agent.dns.windows import WindowsProxy
from agent.policy.domain_rules import DomainState
from agent.service.setup_ipc import setup_dispatch


def ask(proxy, name="ordinary.example", kind="A"):
    reply = proxy.handle(DNSRecord.question(name, kind).pack())
    return DNSRecord.parse(reply).header.rcode


def test_refusal_is_unchanged_and_notice_expires_without_identifiers():
    state = DomainState(4, "restricted", (), "quota_exhausted")
    proxy = WindowsProxy(lambda: state)
    proxy.web_signal.clock = lambda: 5
    assert ask(proxy) == RCODE.REFUSED
    assert "ordinary" not in repr(vars(proxy.web_signal))
    assert not proxy.web_signal.matches(DomainState(5, "restricted", (), "quota_exhausted"))
    assert proxy.web_signal.matches(state)
    proxy.web_signal.clock = lambda: 10
    assert not proxy.web_signal.matches(state)
    proxy.web_signal.record = Mock(side_effect=RuntimeError)
    assert ask(proxy) == RCODE.REFUSED


def test_no_web_signal_from_schedule_manual_explicit_block_or_allowed_school():
    state = DomainState(3, "restricted", (), "schedule")
    proxy = WindowsProxy(lambda: state)
    for reason in ("schedule", "manual", "quota_exhausted"):
        state = DomainState(3, "restricted", (("deny.example", True, "block"),), reason)
        assert ask(proxy, "deny.example" if reason == "quota_exhausted" else "normal.example") == RCODE.REFUSED
        assert not proxy.web_signal.matches(state)
    proxy.resolve = lambda name, kind: DNSRecord.question(name).reply()
    assert ask(proxy, "school.test") == RCODE.NOERROR
    assert not proxy.web_signal.matches(state)
    assert ask(proxy, kind="AAAA") == RCODE.REFUSED
    assert proxy.web_signal.matches(state)
    assert ask(proxy, "deny.example") == RCODE.REFUSED
    assert not proxy.web_signal.matches(state)
    assert ask(proxy) == RCODE.REFUSED
    proxy.resolve = Mock(side_effect=TimeoutError)
    assert ask(proxy, "school.test") == RCODE.SERVFAIL
    assert not proxy.web_signal.matches(state)


def test_optional_web_provider_failure_keeps_setup_dispatch_alive():
    provider = Mock()
    provider.web_notice.side_effect = RuntimeError("optional signal unavailable")
    assert "quota" not in setup_dispatch({"operation":"web_notice"}, ("sid",2), ("sid",2), provider)


def test_setup_web_notice_needs_matching_identity_exact_operation_and_active_route():
    from agent.service.product import ProductRuntime
    runtime = ProductRuntime.__new__(ProductRuntime)
    runtime.phase = "running"
    runtime.agent_ready = Mock()
    runtime.agent_ready.is_set.return_value = True
    state = DomainState(4, "restricted", (), "quota_exhausted")
    runtime.windows_dns_policy = lambda: state
    proxy = WindowsProxy(lambda: state)
    runtime.windows_dns = SimpleNamespace(healthy=True, endpoint=("127.0.0.1",53),
                                         route=SimpleNamespace(ready=True), proxy=proxy)
    expected = ("sid",2)

    def check(actual=expected, **extra):
        return setup_dispatch(dict(operation="web_notice", **extra), actual, expected, runtime)

    assert check() == {"quota": True, "recent": False}
    ask(proxy)
    assert "quota" not in check(("sid",3))
    assert "quota" not in check(name="forbidden")
    assert check() == {"quota": True, "recent": True}
    runtime.windows_dns.route.ready = False
    assert check() == {"quota": False, "recent": False}
    runtime.windows_dns.route.ready = True
    state = DomainState(4, "grace", ())
    assert check() == {"quota": False, "recent": False}


def test_native_protocol_framing_origin_and_message_allowlist():
    from agent.tray import web_host

    def call(data, origin=web_host.ORIGIN):
        raw = json.dumps(data).encode()
        source = io.BytesIO(struct.pack("<I",len(raw)) + raw)
        dest = io.BytesIO()
        web_host.serve(source, dest, origin, handler)
        dest.seek(0)
        size, = struct.unpack("<I",dest.read(4))
        return json.loads(dest.read(size))

    handler = Mock(return_value="quota")
    assert call({"op":"check"}) == {"status":"quota"}
    for message in ({"op":"grant"}, {"op":"extra_time","name":"x"}, "bad", {}):
        assert call(message) == {"status":"unavailable"}
    assert call({"op":"extra_time"}, "chrome-extension://untrusted/") == {"status":"unavailable"}
    handler.assert_called_once_with("check")


def test_bridge_rechecks_quota_before_request_and_never_grants():
    from agent.tray.web_host import respond
    client = Mock()
    client.list.return_value = {"status":"online","requests":[]}
    client.submit.side_effect = lambda data: {"request":data,"status":"accepted"}
    status = {"quota": True, "recent": False}
    assert respond("check", lambda: status, client) == "unavailable"
    assert respond("extra_time", lambda: status, client) == "accepted"
    client.submit.assert_called_once()
    client.reset_mock()
    assert respond("extra_time", lambda: {}, client) == "unavailable"
    client.submit.assert_not_called()


def test_duplicate_operations_and_short_frames_do_not_start_a_request():
    from agent.tray.web_host import ORIGIN, serve
    handler = Mock()
    for body, difference in [(b'{"op":"check","op":"extra_time"}', 0), (b'{"op":"extra_time"}', 1)]:
        source = io.BytesIO(struct.pack("<I", len(body) + difference) + body)
        serve(source, io.BytesIO(), ORIGIN, handler)
    handler.assert_not_called()


def test_native_host_rejects_changed_service_without_request_client(monkeypatch, tmp_path):
    from agent.tray import web_host
    base = tmp_path / "OpenGuardKidsCloudLab"
    base.mkdir()
    (base / "service.txt").write_text("OpenGuardKidsLab-" + "a"*32)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(web_host, "require_standard_user", Mock())
    monkeypatch.setattr(web_host, "running_pid", Mock(side_effect=[100, 101]))
    setup = Mock()
    setup.return_value.exchange.return_value = {"quota": True, "recent": True}
    monkeypatch.setattr(web_host, "SetupClient", setup)
    monkeypatch.setattr(web_host, "dashboard_clients", Mock(side_effect=AssertionError))
    assert web_host.handle("check") == "unavailable"
    setup.return_value.exchange.assert_called_once_with({"operation":"web_notice"})


@pytest.mark.parametrize("entry,forbidden", [
    ("agent.tray.web_host", ("agent.tray.app_popup", "agent.tray.popup_view", "agent.tray.game_guard", "tkinter")),
    ("agent.tray.app_popup", ("agent.tray.web_host", "agent.dns.web_signal", "agent.dns.windows")),
])
def test_presentations_load_independently_in_clean_processes(entry, forbidden):
    source = f"import sys, {entry}\nassert not set({forbidden!r}).intersection(sys.modules)"
    subprocess.run([sys.executable, "-B", "-c", source], check=True, timeout=15,
                   cwd=Path(__file__).resolve().parents[2])
