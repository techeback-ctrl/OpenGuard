"""T009/T020, T045/T050, T086. Synthetic Windows cmdlet results only."""
import json
import subprocess
from pathlib import PureWindowsPath
from types import SimpleNamespace

import pytest

from tools import windows_lab_dns as dns


def row(index=1, family=2, addresses=("192.0.2.54",)):
    return dict(InterfaceIndex=index, AddressFamily=family, ServerAddresses=list(addresses))


V4 = row()
V6 = row(1, 23, ["2001:db8::54"])


def fake(monkeypatch, rows):
    monkeypatch.setattr(dns, "_authorize", lambda _: None)
    monkeypatch.setattr(dns, "_system_directory", lambda: PureWindowsPath("C:/Windows/System32"))
    response = SimpleNamespace(returncode=0, stdout=json.dumps(rows), stderr="")
    monkeypatch.setattr(subprocess, "run", lambda *a, **kw: response)
    return dns.DnsBaseline("hosted")


@pytest.mark.parametrize("rows", [None, [], [V4], [V6], [V4, V6, V4], [V4, row(1, 23)],
                                  [row(True), V6], [V4, V6, {}], [row(addresses=["invalid"]), V6]])
def test_incomplete_or_invalid_rows_cannot_be_a_baseline(monkeypatch, rows):
    with pytest.raises(RuntimeError, match="BLOCKED"):
        fake(monkeypatch, rows)


def test_baseline_does_not_display_addresses(monkeypatch):
    snapshot = fake(monkeypatch, [V4, V6])
    assert "192.0.2." not in repr(snapshot) and "2001:db8" not in str(snapshot)


@pytest.mark.parametrize("invalid", [
    V4, "canary", [None], [False], [V4, V6, dict(V4, Name="canary")],
    [dict(V4, InterfaceIndex=0), V6], [row(2**32), V6], [row(1.0), V6],
    [dict(V4, AddressFamily=2.0), V6], [row(1, 99), V6], [V4, dict(V6, ServerAddresses=None)],
    [dict(V4, ServerAddresses="192.0.2.54"), V6], [dict(V4, ServerAddresses=[1]), V6],
    [row(addresses=["2001:db8::54"]), V6], [V4, row(1, 23, ["fe80::1%canary"])],
    [V4, row(1, 23, ["fe80::1%4294967296"])], [row(addresses=["192.0.2.1/24"]), V6],
])
def test_unusable_cmdlet_shapes(monkeypatch, invalid):
    with pytest.raises(dns.DnsCheckError, match="^DNS baseline BLOCKED$"):
        fake(monkeypatch, invalid)


def stream(monkeypatch, *values):
    iterator = iter(values)
    calls = []

    def read(scope):
        calls.append(scope)
        value = next(iterator)
        if isinstance(value, BaseException):
            raise value
        return value

    monkeypatch.setattr(dns, "_read", read)
    return calls


def test_empty_lists_adapter_order_and_ipv6_spelling(monkeypatch, capsys):
    other = [row(8, 2, []), row(8, 23, [])]
    six = row(1, 23, ["2001:0DB8:0:0::54", "fe80::1%1"])
    normalized = row(1, 23, ["2001:db8::54", "fe80::1%1"])
    rows = [V4, six, *other]
    calls = stream(monkeypatch, rows, [*other, normalized, V4], rows)
    with dns.dns_watch("client") as baseline:
        baseline.check("installed")
    assert calls == ["client"] * 3
    assert capsys.readouterr().out.splitlines() == ["DNS installed MATCH", "DNS exit MATCH"]


@pytest.mark.parametrize("before,after,expected", [
    ([V4, V6], [row(4), V6], "IPv4"),
    ([V4, V6], [V4, V6, row(4, 23, [])], "IPv6"),
    ([V4, V6, row(4), row(4, 23, [])], [V4, V6], "IPv4 IPv6"),
    ([V4, V6], [row(addresses=[]), row(1, 23, [])], "IPv4 IPv6"),
    ([V4, V6], [row(addresses=["192.0.2.55"]), V6], "IPv4"),
    ([V4, row(1, 23, ["fe80::1%1"])], [V4, row(1, 23, ["fe80::1%2"])], "IPv6"),
    ([row(addresses=["192.0.2.2", "192.0.2.3"]), V6],
     [row(addresses=["192.0.2.3", "192.0.2.2"]), V6], "IPv4"),
])
def test_changes_report_only_families(monkeypatch, capsys, before, after, expected):
    calls = stream(monkeypatch, before, after, before)
    with pytest.raises(dns.DnsCheckError) as error:
        with dns.dns_watch("hosted") as baseline:
            baseline.check("stop")
    assert str(error.value) == "DNS stop CHANGED " + expected
    assert calls == ["hosted"] * 3
    assert capsys.readouterr() == ("DNS exit MATCH\n", "")


@pytest.mark.parametrize("failure", [[], [V4], PermissionError("canary"), RuntimeError("canary")])
def test_last_measurement_unavailable_never_passes(monkeypatch, failure):
    stream(monkeypatch, [V4, V6], failure)
    with pytest.raises(dns.DnsCheckError, match="^DNS exit BLOCKED$") as error:
        with dns.dns_watch("client"):
            pass
    assert error.value.__context__ is None


@pytest.mark.parametrize("last,note", [
    ([V4, V6], []), ([], ["DNS exit BLOCKED"]), ([row(3), V6], ["DNS exit CHANGED IPv4"]),
])
def test_failure_keeps_original_error_and_also_checks_teardown(monkeypatch, last, note):
    calls = stream(monkeypatch, [V4, V6], last)
    with pytest.raises(OSError, match="fixture failed") as caught:
        with dns.dns_watch("client"):
            raise OSError("fixture failed")
    assert calls == ["client", "client"]
    assert getattr(caught.value, "__notes__", []) == note


def test_fingerprints_are_per_run_and_cleared_after_exit(monkeypatch):
    stream(monkeypatch, *[[V4, V6]] * 4)
    with dns.dns_watch("hosted") as first, dns.dns_watch("hosted") as second:
        assert first._key != second._key and first._initial != second._initial
        assert not hasattr(first, "__dict__")
    assert first._key is None and not first._initial
    assert second._key is None and not second._initial
    with pytest.raises(dns.DnsCheckError, match="BLOCKED"):
        first.check("exit")


def mock_system(monkeypatch, runner):
    monkeypatch.setattr(dns, "_authorize", lambda _: None)
    monkeypatch.setattr(dns, "_system_directory", lambda: PureWindowsPath("C:/Windows/System32"))
    monkeypatch.setattr(subprocess, "run", runner)


@pytest.mark.parametrize("mode", ["timeout", "exit", "stderr", "encoding", "malformed", "repeat", "unexpected"])
def test_cmdlet_failures_do_not_echo_process_data(monkeypatch, capsys, mode):
    secret = b"canary-192.0.2.54"

    def fail(*args, **kwargs):
        if mode == "timeout":
            raise subprocess.TimeoutExpired("canary", 30, output=secret, stderr=secret)
        if mode == "unexpected":
            raise LookupError("canary")
        raw = json.dumps([V4, V6]).encode()
        if mode == "repeat":
            raw = raw.replace(b'"InterfaceIndex": 1', b'"InterfaceIndex": 9, "InterfaceIndex": 1')
        value = {"exit": secret, "encoding": b"\xff" + secret, "malformed": secret}.get(mode, raw)
        return SimpleNamespace(returncode=int(mode == "exit"), stdout=value,
                               stderr=secret if mode == "stderr" else b"")

    mock_system(monkeypatch, fail)
    with pytest.raises(dns.DnsCheckError, match="^DNS baseline BLOCKED$") as error:
        dns.DnsBaseline("client")
    assert error.value.__context__ is None and error.value.__cause__ is None
    assert capsys.readouterr() == ("", "")


def test_power_shell_command_uses_the_system_copy_and_only_reads_dns(monkeypatch):
    seen = []

    def run(args, **options):
        seen.append((args, options))
        return SimpleNamespace(stdout=json.dumps([V4, V6]).encode(), stderr=b"", returncode=0)

    mock_system(monkeypatch, run)
    dns.DnsBaseline("client")
    (args, options), = seen
    assert args[0] == r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
    assert args[1:-1] == ["-NoLogo", "-NoProfile", "-NonInteractive", "-Command"]
    script = args[-1]
    assert "$ErrorActionPreference = 'Stop'" in script and "$PSHOME" in script
    assert "@(Get-DnsClientServerAddress |" in script and "-InputObject $rows" in script
    assert not any(name in script for name in ("Set-", "Add-", "Remove-", "Resolve-", "Start-"))
    assert options == dict(cwd=r"C:\Windows\System32", stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=30, check=False)


@pytest.mark.parametrize("platform,scope,missing", [
    ("darwin", "hosted", None), ("win32", "hosted", "GITHUB_ACTIONS"),
    ("win32", "hosted", "OGK_SCM_SECURITY_LAB"), ("win32", "hosted", "OGK_WINDOWS_LAB"),
    ("win32", "client", "OGK_WINDOWS_LAB"), ("win32", "client", "OGK_LAB_UI_SETUP"),
    ("win32", "client", "OGK_LAB_UI_SHA256"), ("win32", "invalid", None),
])
def test_denied_before_shell(monkeypatch, platform, scope, missing):
    flags = dict(GITHUB_ACTIONS="true", OGK_WINDOWS_LAB="1", OGK_SCM_SECURITY_LAB="1",
                 OGK_LAB_UI_SETUP="fixture", OGK_LAB_UI_SHA256="fixture")
    flags.pop(missing, None)
    monkeypatch.setattr(dns, "sys", SimpleNamespace(platform=platform))
    monkeypatch.setattr(dns, "os", SimpleNamespace(getenv=flags.get))
    monkeypatch.setattr(dns, "_system_directory", lambda: pytest.fail("probe reached Windows"))
    with pytest.raises(dns.DnsCheckError, match="BLOCKED"):
        dns.DnsBaseline(scope)


@pytest.mark.parametrize("denied", ["client", "standard", None])
def test_client_checks_platform_and_identity_before_reading(monkeypatch, denied):
    from agent.tray import child_dashboard
    from tools import lab_setup

    calls = []

    def gate(name):
        calls.append(name)
        if denied == name:
            raise PermissionError

    flags = dict(OGK_WINDOWS_LAB="1", OGK_LAB_UI_SETUP="fixture", OGK_LAB_UI_SHA256="fixture")
    monkeypatch.setattr(dns, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(dns, "os", SimpleNamespace(getenv=flags.get))
    monkeypatch.setattr(lab_setup, "require_client", lambda: gate("client"))
    monkeypatch.setattr(child_dashboard, "require_standard_user", lambda: gate("standard"))
    if denied:
        with pytest.raises(PermissionError):
            dns._authorize("client")
    else:
        dns._authorize("client")
    assert calls == (["client"] if denied == "client" else ["client", "standard"])


def simulate_setup(monkeypatch, events):
    from tests.lab import test_runtime as client

    def record(name):
        def action(root, *args, **kwargs):
            assert root == "owned"
            if kwargs:
                assert kwargs == {"trusted": "verified"}
            events.append(name)
        return action

    for method in ("install", "check_runtime", "uninstall"):
        monkeypatch.setattr(client.setup, method, record(method))
    for method in ("interrupt_copy", "try_read_only_receipt", "try_shared_file"):
        monkeypatch.setattr(client, method, record(method))
    return client


@pytest.mark.parametrize("change,stage", list(enumerate([
    "baseline", "interruption", "installed", "checked", "read-only", "shared", "exit", None,
])))
def test_client_setup_halts_on_drift_and_only_removes_installed_tree(monkeypatch, change, stage):
    events = []
    client = simulate_setup(monkeypatch, events)
    valid = [V4, V6]
    values = [valid] * 8
    values[change] = [row(7), V6] if change else []
    calls = stream(monkeypatch, *values)
    if stage:
        outcome = "CHANGED IPv4" if change else "BLOCKED"
        with pytest.raises(dns.DnsCheckError, match=f"^DNS {stage} {outcome}$"):
            client.install_cycle("owned", "verified", monkeypatch)
    else:
        client.install_cycle("owned", "verified", monkeypatch)
    operations = ["interrupt_copy", "install", "check_runtime", "try_read_only_receipt", "try_shared_file"]
    assert events == operations[:change] + (["uninstall"] if change >= 2 else [])
    assert calls == ["client"] * (min(change + 2, 7) if change else 1)


@pytest.mark.parametrize("name,kind,tcp", [("external.invalid", "A", False),
    ("ordinary.test", "TXT", False), ("ordinary.test", "A", 1)])
def test_native_explicit_resolver_rejects_unowned_query(monkeypatch, name, kind, tcp):
    monkeypatch.setattr(dns, "_authorize", lambda _: None)
    monkeypatch.setattr(dns, "_system_directory", lambda: pytest.fail("unowned query reached OS"))
    with pytest.raises(ValueError, match="fixed synthetic resolver"):
        dns.query_owned_resolver(name, kind, tcp=tcp)


def test_native_explicit_resolver_uses_system_executable_and_fixed_loopback(monkeypatch):
    seen = []
    def run(args, **options):
        seen.append((args, options))
        return SimpleNamespace(returncode=0)
    mock_system(monkeypatch, run)
    assert dns.query_owned_resolver("school.test", "AAAA", tcp=True) == 0
    (args, options), = seen
    assert args == [r"C:\Windows\System32\nslookup.exe", "-nosearch", "-timeout=2",
                    "-retry=1", "-vc", "-type=AAAA", "school.test.", "127.0.0.1"]
    assert options["cwd"] == r"C:\Windows\System32"
    assert options["capture_output"] and options["timeout"] == 15
