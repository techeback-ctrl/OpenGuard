"""Trusted host to Core lifecycle. SCM, ACLs and Windows tokens are simulated."""
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from types import SimpleNamespace

import pytest

from agent.service import ipc, scm
from agent.service.setup_ipc import UNAVAILABLE
from agent.tray.child_dashboard import dashboard_clients
from server.runtime import policy_key
from test_dns_service import wait_until
from test_product_journey import configure_workers, journey
from test_product_lan import lan
from test_server_lan import HOST
from test_service_binding import BASE, NAME, PID, Pipes, check_dashboard, enroll, observe
from tools.lab_tls import certificate_pin

ADMIN = "S-1-5-32-544"
USER = ("fixture", 1)


class Framework:
    def __init__(self, args):
        self.events = []

    def ReportServiceStatus(self, code):
        self.events.append(code)

    def GetAcceptedControls(self):
        return 1


@pytest.fixture
def host(monkeypatch):
    calls = []
    @contextmanager
    def owned():
        calls.append("acquire")
        try:
            yield
        finally:
            calls.append("release")

    api = SimpleNamespace(SERVICE_STOP_PENDING=3, SERVICE_ACCEPT_SESSIONCHANGE=128,
                          SERVICE_ACCEPT_POWEREVENT=64, SERVICE_CONTROL_SESSIONCHANGE=14,
                          SERVICE_CONTROL_POWEREVENT=13)
    monkeypatch.setitem(sys.modules, "win32serviceutil", SimpleNamespace(ServiceFramework=Framework))
    monkeypatch.setitem(sys.modules, "win32service", api)
    monkeypatch.setattr(scm, "own_created_objects", owned)
    monkeypatch.setattr(ipc, "caller", lambda: (ipc.SYSTEM, 0))
    return calls


@pytest.mark.parametrize("stage", ["before", "during"])
def test_scm_stop_never_starts_workers_after_admin_stop(host, stage):
    def factory():
        host.append("create")
        if stage == "during":
            service.SvcStop()
        return SimpleNamespace(run=lambda *_: host.append("worker"))

    service = scm.service_class(factory)([BASE])
    if stage == "before":
        service.SvcStop()
    service.SvcDoRun()
    assert host == ([] if stage == "before" else ["acquire", "create", "release"])
    assert service.stop.is_set() and not service.ready.is_set() and service.runtime is None
    assert service.events == [3]


def token_api(patch, groups, events):
    token = SimpleNamespace(Close=lambda: events.append("closed"))
    api = SimpleNamespace(GetCurrentThread=lambda: 2)
    def info(handle, key):
        assert handle is token
        if key == "groups" and groups == "error":
            raise OSError("token groups unavailable")
        return {"user": (USER[0], 0), "session": 1, "groups": groups}[key]

    security = SimpleNamespace(TokenUser="user", TokenSessionId="session", TokenGroups="groups",
                               GetTokenInformation=info, ConvertSidToStringSid=lambda sid: sid,
                               ImpersonateNamedPipeClient=lambda _: events.append("impersonate"),
                               OpenThreadToken=lambda *_: token,
                               RevertToSelf=lambda: events.append("reverted"))
    patch.setitem(sys.modules, "win32security", security)
    patch.setitem(sys.modules, "win32api", api)
    patch.setitem(sys.modules, "win32con", SimpleNamespace(TOKEN_QUERY=8))


@pytest.mark.parametrize("groups,allowed", [([(ADMIN, 4)], False), ([(ADMIN, 16)], False),
                                             ("error", False), ([("S-1-5-32-545", 4)], True)])
def test_lan_pipe_validates_the_impersonated_token(monkeypatch, groups, allowed, synthetic_agent_storage):
    calls, frames = [], []
    token_api(monkeypatch, groups, calls)
    provider = ipc.ReportPipe("ogk-report-lab", *USER, lambda *_: None)
    provider.require_standard = True
    handle = SimpleNamespace(Close=lambda: calls.append("pipe closed"))
    monkeypatch.setattr(ipc, "create_pipe", lambda *_: handle)
    monkeypatch.setattr(ipc, "read_message", lambda *_args, **kw: {"operation": "probe"})
    monkeypatch.setattr(ipc, "send", lambda *_: None)
    monkeypatch.setitem(sys.modules, "pywintypes", SimpleNamespace(error=OSError))
    monkeypatch.setitem(sys.modules, "win32pipe", SimpleNamespace(DisconnectNamedPipe=lambda *_: None))
    incoming = iter((True, False))
    monkeypatch.setattr(provider, "_connected", lambda *_: next(incoming))
    monkeypatch.setattr(provider, "dispatch", lambda message, actual: frames.append(actual))
    provider.serve(threading.Event(), threading.Event())
    assert calls == ["impersonate", "closed", "reverted", "pipe closed"]
    assert frames == ([USER] if allowed else [])


def options(family, name=NAME):
    def key(device, child):
        family.calls.append((device, child))
        return policy_key(family.server_root, device)
    return dict(state=family.state, host=HOST, port=8443, cafile=family.root/"ca.pem",
                pin=certificate_pin(family.root).hex(), service_name=name, identity=USER,
                policy_key_for=key, domains=("school.test",), require_existing=False, synthetic=True)


@contextmanager
def hosted(cls, name):
    instance = cls([name])
    assert instance._svc_name_ == name and instance.GetAcceptedControls() == 193
    with ThreadPoolExecutor(max_workers=1) as pool:
        task = pool.submit(instance.SvcDoRun)
        try:
            assert instance.ready.wait(5)
            yield instance
        finally:
            instance.SvcStop()
            task.result(timeout=20)
    assert instance.runtime is None and instance.events == [3]


def platform_fixture(monkeypatch, *, product=1, build=22631, machine="AMD64", bits=64):
    version = SimpleNamespace(product_type=product, build=build, major=10)
    system = SimpleNamespace(platform="win32", getwindowsversion=lambda: version, maxsize=2**(bits-1)-1)
    monkeypatch.setattr(scm, "sys", system, raising=False)
    monkeypatch.setattr(scm, "platform", SimpleNamespace(machine=lambda: machine), raising=False)
    checks = []
    monkeypatch.setattr(scm, "verify_private", lambda path, owner, **kw:
                        checks.append((path, owner, kw.get("directory", False))), raising=False)
    return checks


def factory(config):
    return scm.lan_service_class(**config)


@pytest.mark.parametrize("name", [BASE, NAME])
def test_lan_service_starts_pairs_stops_and_reopens(journey, monkeypatch, host, name):
    checks = platform_fixture(monkeypatch)
    configure_workers(monkeypatch, journey.clock)
    pipes = Pipes(monkeypatch, USER)
    ui = pipes.clients(name)
    config = options(journey, name)
    with hosted(factory(config), name) as service:
        core = service.runtime
        core.credentials.clock = journey.clock.monotonic
        assert core.identity == USER and core.pipe == ipc.service_pipe(name)
        assert pipes.clients(NAME if name == BASE else BASE).setup.status() == UNAVAILABLE
        enroll(journey, core, pipes, ui)
        expected = {ipc.pipe_name(core.pipe + suffix) for suffix in ("", "-setup", "-quota", "-app-policy", "-apps")}
        assert set(pipes.endpoints) == expected and all(p.require_standard for p in pipes.endpoints.values())
        with core.runtime.quota.runtime.sampling_session():
            observe(journey, core, ui)
            wait_until(lambda: ("websocket", "/commands") in journey.visits)
            board = dashboard_clients(name, PID, lookup=ui.setup.lookup)
            check_dashboard(journey, board, pipes)
            pipes.identity = USER
            service.SvcOtherEx(14, 7, (2,))
            assert not core.runtime.quota.blocked
            service.SvcOtherEx(14, 7, (1,))
            assert core.runtime.quota.blocked
            service.SvcOtherEx(13, 4, None)
            assert core.runtime.quota.sleeping
    assert not pipes.endpoints and ui.setup.status() == UNAVAILABLE
    with hosted(factory({**config, "require_existing": True}), name) as resumed:
        stored = resumed.runtime
        assert stored.agent_ready.wait(5) and stored.credentials.scope() == core.credentials.scope()
        assert stored.credentials() and ui.setup.status()["paired"]
    assert journey.visits.count(("http", "/enroll")) == 1
    assert journey.visits.count(("http", "/auth/device/refresh")) == 1
    assert host == ["acquire", "release"]*2 and all(h.closed for h in pipes.handles)
    assert not pipes.endpoints and journey.calls == [journey.calls[0]]*2
    expected = {(journey.root, ADMIN, True), (journey.root/"ca.pem", ADMIN, False),
                (journey.root/"server.pem", ADMIN, False), (journey.state.parent, ADMIN, True)}
    assert set(checks) == expected


@pytest.mark.parametrize("change", [{"product": 3}, {"machine": "ARM64"}, {"bits": 32}, {"build": 9600},
                                    {"caller": ("fixture", 1)}, {"caller": (ipc.SYSTEM, 1)}])
def test_wrong_service_host_stops_before_owner_or_disk(monkeypatch, tmp_path, host, change):
    caller = change.get("caller", (ipc.SYSTEM, 0))
    checks = platform_fixture(monkeypatch, **{k:v for k,v in change.items() if k!="caller"})
    monkeypatch.setattr(ipc, "caller", lambda: caller)
    config = dict(state=tmp_path/"state", host=HOST, port=8443, cafile=tmp_path/"ca.pem", pin="0"*64,
                  service_name=BASE, identity=USER, policy_key_for=lambda *_: None, domains=("school.test",),
                  require_existing=False, synthetic=True)
    with pytest.raises(PermissionError, match="host"):
        factory(config)([BASE]).SvcDoRun()
    assert not host and not checks and not list(tmp_path.iterdir())


@pytest.mark.parametrize("target", ["state", "ca", "folder"])
def test_acl_failure_never_opens_first_store(host, monkeypatch, tmp_path, synthetic_agent_storage, target):
    from tools.lab_tls import generate
    platform_fixture(monkeypatch)
    family = SimpleNamespace(state=tmp_path/"client", root=generate(tmp_path/"public", lan_ip=HOST), calls=[])
    blocked = {"state": tmp_path, "ca": family.root/"ca.pem", "folder": family.root}[target]
    def private(path, owner, **kw):
        if path == blocked:
            raise PermissionError("fixture denied")
    monkeypatch.setattr(scm, "verify_private", private, raising=False)
    with pytest.raises(PermissionError, match="fixture denied"):
        factory(options(family))([NAME]).SvcDoRun()
    assert not family.calls and not family.state.exists() and not synthetic_agent_storage


@pytest.mark.parametrize("change", [
    {"service_name": "unrelated"}, {"service_name": BASE+"\n"}, {"identity": ("user", 0)},
    {"synthetic": False}, {"require_existing": 1}, {"policy_key_for": b"x"*32},
    {"identity": (ipc.SYSTEM, 7)}, {"identity": ("S-1-5-19", 1)}, {"identity": ("S-1-5-20", 1)},
])
def test_invalid_service_binding_refused_before_constructing_host(host, monkeypatch, tmp_path, change):
    checks = platform_fixture(monkeypatch)
    config = dict(state=tmp_path/"state", host=HOST, port=8443, cafile=tmp_path/"ca.pem", pin="0"*64,
                  service_name=NAME, identity=USER, policy_key_for=lambda *_: None, domains=("school.test",),
                  require_existing=True, synthetic=True)
    with pytest.raises(ValueError):
        factory({**config, **change})
    assert not checks and not host and not list(tmp_path.iterdir())


def test_existing_mode_cannot_initialize_a_paired_service_awaiting_its_key(journey, monkeypatch, host):
    platform_fixture(monkeypatch)
    configure_workers(monkeypatch, journey.clock)
    pipes = Pipes(monkeypatch, USER)
    config = options(journey)
    failed = factory({**config, "policy_key_for": lambda *_: None})([NAME])
    with ThreadPoolExecutor(max_workers=1) as pool:
        task = pool.submit(failed.SvcDoRun)
        try:
            assert failed.ready.wait(5)
            ui = pipes.clients(NAME)
            assert ui.setup.status()["state"] == "unpaired"
            assert ui.setup.pair(journey.code, True)["paired"]
            with pytest.raises(ValueError, match="policy key"):
                task.result(timeout=5)
        finally:
            failed.SvcStop()
    assert failed.runtime is None and not pipes.endpoints
    with pytest.raises(ValueError, match="runtime"):
        factory({**config, "require_existing": True})([NAME]).SvcDoRun()
    assert not (journey.state/"runtime").exists() and not journey.calls
    with hosted(factory(config), NAME) as resumed:
        assert resumed.runtime.agent_ready.wait(5)
        assert resumed.runtime.credentials.scope()["child_id"] == journey.child
    assert len(journey.calls) == 1 and journey.visits.count(("http", "/enroll")) == 1
    assert not pipes.endpoints and host == ["acquire", "release"]*3


def pair_for_demo(journey, core, ui):
    from test_dashboard_policy import draft, path

    core.credentials.clock = journey.clock.monotonic
    assert ui.setup.status()["state"] == "unpaired"
    paired = ui.setup.pair(journey.code, True)
    assert paired["paired"] and core.agent_ready.wait(5)
    policy = {**draft(), "quota": {"weekday_sec": 180, "weekend_sec": 180}}
    result = journey.parent.send(path(paired), data=policy, headers=journey.headers, expected=201)
    assert result["version"] == 1
    journey.core = core


def test_four_scenarios_under_service_lifecycle(journey, host, monkeypatch, tmp_path):
    from agent.dns.listener import listening
    from dns_fixture import Resolver
    from test_dns_network import web_fixture
    from test_dns_service import assert_closed
    from test_product_journey import exercise
    from tls_fixture import tls_endpoint
    from tools.dns_lab.session import OwnedHttpsSession
    from tools.lab_tls import generate

    platform_fixture(monkeypatch, build=19045)
    configure_workers(monkeypatch, journey.clock)
    pipes = Pipes(monkeypatch, USER)
    resolver = Resolver()
    with listening(resolver.handle) as upstream, tls_endpoint(web_fixture([]), generate(tmp_path/"owned")) as web:
        config = {**options(journey), "dns_upstream": upstream, "domains": ("school.test", "game.test")}
        with hosted(factory(config), NAME) as instance:
            pair_for_demo(journey, instance.runtime, pipes.clients(NAME))
            runtime = journey.core.runtime
            endpoint = runtime.dns.endpoint
            with closing(OwnedHttpsSession(web, endpoint, runtime.quota.domain_state,
                                           "ordinary", synthetic=True)) as session:
                exercise(journey, session)
        assert journey.core.phase == "stopped" and not runtime.running.is_set()
        assert runtime.dns.endpoint is None and not runtime.dns.proxy.cache.entries
        assert not pipes.endpoints and all(h.closed for h in pipes.handles)
        assert_closed(endpoint)
    assert {row[0] for row in resolver.received} == {"ordinary.test", "school.test"}
    assert host == ["acquire", "release"]


@pytest.mark.parametrize("groups", [[("S-1-5-32-545", 4)], [(ADMIN, 16)], "error"])
def test_failed_identity_restore_ends_pipe_before_next_request(monkeypatch, groups, synthetic_agent_storage):
    calls, frames = [], []
    token_api(monkeypatch, groups, calls)
    provider = ipc.ReportPipe("ogk-report-lab", *USER, lambda *_: None)
    provider.require_standard = True
    handle = SimpleNamespace(Close=lambda: calls.append("pipe closed"))
    def failed():
        calls.append("failed")
        raise OSError("sensitive token detail")
    monkeypatch.setattr(sys.modules["win32security"], "RevertToSelf", failed)
    monkeypatch.setattr(ipc, "create_pipe", lambda *_: handle)
    monkeypatch.setattr(ipc, "read_message", lambda *_args, **kw: {"operation": "probe"})
    monkeypatch.setattr(ipc, "send", lambda *_: None)
    monkeypatch.setitem(sys.modules, "pywintypes", SimpleNamespace(error=OSError))
    monkeypatch.setitem(sys.modules, "win32pipe", SimpleNamespace(DisconnectNamedPipe=lambda *_: None))
    incoming = iter((True, True, False))
    monkeypatch.setattr(provider, "_connected", lambda *_: next(incoming))
    monkeypatch.setattr(provider, "dispatch", lambda message, actual: frames.append(actual))
    stop = threading.Event()
    with pytest.raises(RuntimeError, match="^IPC identity restoration failed$"):
        provider.serve(stop, threading.Event())
    assert calls == ["impersonate", "closed", "failed", "pipe closed"] and not frames
    assert stop.is_set()


def test_service_restart_before_consent_preserves_unpaired_vault(journey, monkeypatch, host):
    platform_fixture(monkeypatch)
    configure_workers(monkeypatch, journey.clock)
    pipes = Pipes(monkeypatch, USER)
    config = options(journey)
    with hosted(factory(config), NAME) as first:
        vault = first.runtime.credentials.vault
        before = vault.path.read_bytes()
        assert pipes.clients(NAME).setup.status()["state"] == "unpaired"
    with hosted(factory({**config, "require_existing": True}), NAME) as resumed:
        assert resumed.runtime.credentials.vault.fingerprint == vault.fingerprint
        assert pipes.clients(NAME).setup.status()["state"] == "unpaired"
        assert not resumed.runtime.agent_ready.is_set()
    assert not pipes.endpoints and not journey.visits and not journey.calls
    assert not (journey.state/"runtime").exists() and vault.path.read_bytes() == before


def test_native_dispatch_requires_client_system_and_prepares_exact_service(monkeypatch, host, tmp_path):
    platform_fixture(monkeypatch)
    events = []
    manager = SimpleNamespace(Initialize=lambda: events.append("initialize"),
                              PrepareToHostSingle=lambda cls: events.append(cls),
                              StartServiceCtrlDispatcher=lambda: events.append("dispatch"))
    monkeypatch.setitem(sys.modules, "servicemanager", manager)
    config = dict(state=tmp_path/"state", host=HOST, port=8443, cafile=tmp_path/"ca.pem",
                  pin="0"*64, service_name=NAME, identity=USER, policy_key_for=lambda *_: None,
                  domains=("school.test",), require_existing=False, synthetic=True)
    monkeypatch.setattr(ipc, "caller", lambda: USER)
    with pytest.raises(PermissionError, match="host"):
        scm.dispatch_lan_service(**config)
    assert not events
    monkeypatch.setattr(ipc, "caller", lambda: (ipc.SYSTEM, 0))
    with pytest.raises(ValueError):
        scm.dispatch_lan_service(**{**config, "service_name": "unrelated"})
    assert not events
    scm.dispatch_lan_service(**config)
    assert events[0] == "initialize" and events[1]._svc_name_ == NAME and events[2:] == ["dispatch"]
    assert not host and not list(tmp_path.iterdir())


@pytest.mark.parametrize("when", ["first-use", "consent"])
def test_core_requires_administrator_owned_leaf_before_pairing(journey, host, monkeypatch, when):
    platform_fixture(monkeypatch)
    configure_workers(monkeypatch, journey.clock)
    pipes = Pipes(monkeypatch, USER)
    config = options(journey)
    denied = when == "first-use"

    def guard(path, owner, **kw):
        if denied and path == journey.root/"server.pem":
            raise PermissionError("private diagnostic must not escape")

    monkeypatch.setattr(scm, "verify_private", guard)
    if denied:
        with pytest.raises(ValueError, match="^untrusted Core public configuration$"):
            factory(config)([NAME]).SvcDoRun()
        assert not journey.state.exists()
    else:
        with hosted(factory(config), NAME) as service:
            denied = True
            ui = pipes.clients(NAME)
            assert ui.setup.status()["state"] == "unpaired"
            status = ui.setup.pair(journey.code, True)
            assert not status["paired"] and status["state"] == "untrusted"
            assert not service.runtime.agent_ready.is_set()
    assert not journey.visits and not journey.calls and not (journey.state/"runtime").exists()
