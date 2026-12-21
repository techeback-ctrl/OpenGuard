"""LAN UI to Core with real IPC framing and HTTPS, simulated Win32 handles and identities."""
import json
import sys
import uuid
from types import SimpleNamespace

import pytest

from agent.service import ipc
from agent.service.app_picker_ipc import ApplicationPickerPipeClient
from agent.service.setup_ipc import UNAVAILABLE
from agent.time.quota import safe_stop
from agent.tray.child_dashboard import dashboard_clients
from agent.tray.product import clients_for
from server.runtime import policy_key
from test_dashboard_policy import draft, path
from test_product_journey import configure_workers, journey
from test_product_lan import lan, product
from test_windows_quota_native import running
from tools.lab_setup import SERVICE

BASE = "OpenGuardKidsLab"
NAME = BASE + "-" + "1a" * 16
PID = 23


class Pipes:
    """No path fallback. A write dispatches only to a provider listening on that name."""
    def __init__(self, patch, identity):
        self.pid = self.owner = PID
        self.identity, self.endpoints, self.sent, self.handles = identity, {}, [], []
        self.replace_at = None
        native = SimpleNamespace(CreateFile=self.open, WriteFile=self.write, GetDriveType=lambda _: 3,
                                 ReadFile=lambda h, size: (0, h.raw[:size]))
        pipe = SimpleNamespace(WaitNamedPipe=self.wait, SetNamedPipeHandleState=lambda *_: None,
                               PeekNamedPipe=lambda h, _: (None, len(h.raw), len(h.raw)))
        patch.setitem(sys.modules, "win32file", native)
        patch.setitem(sys.modules, "win32pipe", pipe)
        patch.setitem(sys.modules, "pywintypes", SimpleNamespace(error=OSError))
        patch.setattr(ipc, "server_pid", lambda _: self.owner)
        patch.setattr(ipc.ReportPipe, "serve", lambda obj, *args: self.serve(obj, *args))

    def serve(self, provider, stop, ready):
        address = ipc.pipe_name(provider.name)
        assert address not in self.endpoints
        self.endpoints[address] = provider
        ready.set()
        stop.wait()
        del self.endpoints[address]

    def wait(self, address, timeout):
        if address not in self.endpoints:
            raise OSError("not listening")
        if self.replace_at == "opening":
            self.pid += 1

    def open(self, address, *_):
        handle = SimpleNamespace(provider=self.endpoints[address], closed=False)
        handle.Close = lambda: setattr(handle, "closed", True)
        self.handles.append(handle)
        return handle

    def write(self, handle, raw):
        request = json.loads(raw, object_pairs_hook=ipc.unique_pairs)
        self.sent.append((handle.provider.name, request["operation"]))
        value = handle.provider.dispatch(request, self.identity)
        handle.raw = json.dumps(value, allow_nan=False).encode()
        if self.replace_at == "sent":
            self.pid += 1
        return 0, len(raw)

    def clients(self, name):
        clients = clients_for(name)
        clients.setup.lookup = lambda service: self.pid if service == name else None
        clients.quota.lookup = clients.setup.lookup
        return clients


def test_lan_and_installed_ui_can_address_the_same_service(lan):
    core = product(lan)
    assert core.pipe == clients_for(BASE).setup.pipe


def configured(family, name, patch):
    def resolve(device, child):
        family.calls.append((device, child))
        assert child == family.child
        return policy_key(family.server_root, device)

    configure_workers(patch, family.clock)
    core = product(family, service_name=name, policy_key_for=resolve)
    core.credentials.clock = family.clock.monotonic
    pipes = Pipes(patch, core.identity)
    return core, pipes, pipes.clients(name)


def enroll(family, core, pipes, ui):
    assert ui.setup.status()["state"] == "unpaired"
    assert not ui.setup.pair(family.code, False)["paired"]
    assert not any(op == "pair" for _, op in pipes.sent)
    for wrong in (("other", 1), (core.identity[0], 2)):
        pipes.identity = core.identity
        assert ui.setup.status()["state"] == "unpaired"
        pipes.identity = wrong
        assert not ui.setup.pair(family.code, True)["paired"]
        assert ui.setup.status() == UNAVAILABLE
    pipes.identity = core.identity
    pipes.owner = PID + 1
    assert ui.setup.status() == UNAVAILABLE
    pipes.owner = PID
    assert not family.visits and not family.calls
    assert ui.setup.status()["runtime"] == "waiting"
    state = ui.setup.pair(family.code, True)
    assert state["paired"] and core.agent_ready.wait(5)
    assert family.calls == [(state["device_id"], family.child)]
    assert family.visits.count(("http", "/enroll")) == 1
    family.parent.send(path(state), data=draft(), headers=family.headers, expected=201)
    assert ui.setup.status()["runtime"] == "running"
    assert ui.setup.verified_pid == PID


def observe(family, core, ui):
    service = core.runtime
    assert service.sync.sync.tick(core.credentials()) == "empty"
    sample = {"visible": True, "locked": False, "foreground": True, "idle_sec": 0, "sampled_ns": 0}
    assert ui.quota.observe(sample)["mode"] == "safe_stop"
    service.quota.network(core.credentials())
    assert service.quota.tick()["mode"] == "allowed"
    family.clock.elapsed = 100_000
    sample["sampled_ns"] = family.clock.nanos()
    assert ui.quota.observe(sample)["mode"] == "allowed"
    assert ui.setup.status()["policy_version"] == 1


def check_dashboard(family, board, pipes):
    assert board.report.read("day")["status"] == "online"
    data = {"request_id": str(uuid.uuid4()), "kind": "extra_time", "subject_type": None, "subject": None}
    assert board.requests.submit(data)["status"] == "accepted"
    row, = board.requests.list()["requests"]
    assert row["request_id"] == data["request_id"]
    entries = board.audit.read_audit(1)["audit"]["entries"]
    assert entries == family.parent.send(f"/parent/{family.child}/audit/1")["entries"]
    before = [visit for visit in family.visits if visit[0] == "http"]
    assert board.web.issue_web(True)["status"] == "unavailable"
    pipes.identity = ("other", 1)
    assert board.report.read("week") == ipc.UNAVAILABLE
    assert board.requests.list()["status"] == "unavailable"
    assert [visit for visit in family.visits if visit[0] == "http"] == before


@pytest.mark.parametrize("name,tail", [(BASE, "lab"), (NAME, "1a" * 16)])
def test_installed_clients_reach_bound_lan_providers(journey, monkeypatch, name, tail):
    core, pipes, ui = configured(journey, name, monkeypatch)
    assert SERVICE.fullmatch(name)
    with running(core):
        assert pipes.clients(NAME if name == BASE else BASE).setup.status() == UNAVAILABLE
        enroll(journey, core, pipes, ui)
        base = "ogk-report-" + tail
        suffixes = ("", "-setup", "-quota", "-app-policy", "-apps")
        assert set(pipes.endpoints) == {ipc.pipe_name(base + suffix) for suffix in suffixes}
        assert ui.app_picker.pipe == base + "-apps"
        assert ApplicationPickerPipeClient(ui.app_picker.pipe, PID).pull() == {"job": None}
        with core.runtime.quota.runtime.sampling_session():
            observe(journey, core, ui)
            assert ui.quota.read_schedule() is None
            assert pipes.sent[-1] == (base + "-app-policy", "child_schedule")
            assert ui.quota.app_status("fixture.exe") in ("allow", "candidate")
            assert pipes.sent[-1] == (base + "-app-policy", "app_status")
            board = dashboard_clients(name, ui.setup.verified_pid, lookup=ui.setup.lookup)
            check_dashboard(journey, board, pipes)
        assert {addr for addr, _ in pipes.sent} == {base + suffix for suffix in suffixes}
    assert not pipes.endpoints and all(handle.closed for handle in pipes.handles)


@pytest.mark.parametrize("operation", ["pair", "quota"])
@pytest.mark.parametrize("stage", ["before", "opening", "sent"])
def test_pid_change_does_not_redirect_or_replay_frames(monkeypatch, operation, stage):
    pipes = Pipes(monkeypatch, ("fixture", 1))
    ui = pipes.clients(NAME)
    base = ui.setup.pipe
    waiting = {**UNAVAILABLE, "state": "unpaired", "runtime": "waiting"}
    if operation == "quota":
        waiting.update(runtime="running", state="connected", paired=True, device_id=str(uuid.uuid4()))
    for suffix, reply in (("-setup", waiting), ("-quota", safe_stop("session_inactive"))):
        endpoint = SimpleNamespace(name=base + suffix, dispatch=lambda *_, result=reply: result)
        pipes.endpoints[ipc.pipe_name(endpoint.name)] = endpoint
    assert ui.setup.status() == waiting
    pipes.sent.clear()
    pipes.replace_at = stage
    if stage == "before":
        pipes.pid += 1
        pipes.owner = pipes.pid
    if operation == "pair":
        assert ui.setup.pair("ABCD2345", True) == UNAVAILABLE
        assert ui.setup.verified_pid is None
    else:
        assert ui.quota.observe({})["reason"] == "ipc_unavailable"
    assert len(pipes.sent) == int(stage == "sent")
    assert all(handle.closed for handle in pipes.handles)


def test_waiting_or_lost_setup_does_not_authorize_quota(monkeypatch):
    pipes = Pipes(monkeypatch, ("fixture", 1))
    ui = pipes.clients(NAME)
    base = ui.setup.pipe
    waiting = {**UNAVAILABLE, "state": "unpaired", "runtime": "waiting"}
    for suffix in ("-setup", "-quota"):
        endpoint = SimpleNamespace(name=base + suffix, dispatch=lambda *_: waiting)
        pipes.endpoints[ipc.pipe_name(endpoint.name)] = endpoint
    assert ui.setup.status() == waiting
    assert ui.quota.observe({})["reason"] == "ipc_unavailable"
    pipes.owner += 1
    assert ui.setup.status() == UNAVAILABLE
    pipes.owner = PID
    assert ui.quota.observe({})["reason"] == "ipc_unavailable"
    assert [op for _, op in pipes.sent] == ["setup_status"]


@pytest.mark.parametrize("change", [
    {"service_name": "ogk-report-lan"}, {"service_name": BASE + "-a"},
    {"service_name": BASE + "-" + "A"*32}, {"service_name": BASE + "\n"},
    {"service_name": None}, {"identity": (ipc.SYSTEM, 1)}, {"identity": ("fixture", True)},
    {"identity": ("malformed", 1)},
])
def test_refuse_invalid_binding_before_ca_or_storage(tmp_path, monkeypatch, change):
    from agent.service.product import ProductRuntime

    def safe_sid(value):
        if value == "malformed":
            raise ValueError("malformed SID")
        return value

    monkeypatch.setattr(ipc, "safe_sid", safe_sid)
    config = dict(service_name=BASE, identity=("fixture", 1), host="192.168.37.8", port=8443,
                  cafile=tmp_path/"ca.pem", pin="0"*64, synthetic=True, policy_key_for=lambda *_: None,
                  domains=("school.test",), initialize=True)
    with monkeypatch.context() as patch:
        patch.setattr(type(tmp_path), "is_symlink", lambda *_: pytest.fail("unexpected CA access"))
        with pytest.raises(ValueError):
            ProductRuntime.for_lan_lab(tmp_path/"client", **{**config, **change})
    assert not list(tmp_path.iterdir())
