"""Q2: transport loss during token rotation must not reset the policy clock."""
import errno
import http.client
import secrets
import ssl
from types import SimpleNamespace

import pytest

from agent.sync.credentials import Credentials
from agent.sync.heartbeat import Heartbeat
from agent.sync.policy_sync import PolicySync, SyncCycle
from agent.time.clock import MAX_AGE
from agent.time.managed_quota import ManagedQuota
from agent.time.runtime import QuotaRuntime
from shared.pinned_https import RemoteRejected
from test_native_quota import signal
from test_quota_engine import BASE, SECOND, Clock, make

DEVICE = "2af96341-46a6-4098-8228-a0b4628f1a22"


class Vault:
    fingerprint = "a"*64
    value = None
    broken = False

    def read(self):
        return self.value

    def save(self, old, value):
        if self.broken:
            raise OSError("fixture storage unavailable")
        assert old == self.value
        self.value = value.copy()


class Peer:
    def __init__(self, clock):
        self.clock, self.error, self.refreshes, self.beats = clock, None, 0, 0
        self.on_heartbeat = None

    def enrollment(self, route, data):
        value = {"device_id": DEVICE, "access_token": secrets.token_urlsafe(32),
                 "refresh_token": secrets.token_urlsafe(32), "expires_in": 900}
        if route == "/enroll":
            return dict(value, child_id="child")
        self.refreshes += 1
        if self.error:
            raise self.error
        return value

    def request(self, route, token, payload):
        assert route == "/heartbeat" and token
        self.beats += 1
        if self.on_heartbeat:
            self.on_heartbeat(token)
        return {"server_time_utc": BASE+self.clock.tick, "latest_policy_version": 1, "pending_commands": []}


@pytest.fixture
def system(tmp_path):
    clock = Clock()
    peer, vault = Peer(clock), Vault()
    seconds = lambda: clock.tick/SECOND
    creds = Credentials(peer, vault, seconds)
    assert creds.pair("ABCD2345", True)["state"] == "connected"
    engine = make(tmp_path, clock, device=DEVICE)
    cycle = SyncCycle(Heartbeat(peer, seconds), PolicySync(peer, engine.cache))
    quota = ManagedQuota(QuotaRuntime(engine, cycle), 1, clock=lambda: clock.tick*1000, active=lambda _: True)
    return SimpleNamespace(clock=clock, peer=peer, vault=vault, creds=creds,
                           engine=engine, quota=quota, seconds=seconds)


def once(system, after=None):
    class Stop:
        done = False
        def is_set(self):
            return self.done
        def wait(self, delay):
            self.done = True
            if after:
                after()
    system.quota.sync(Stop(), system.creds)


def sample(system, **changes):
    system.quota.observe(signal(system.clock.tick*1000, **changes))
    return system.quota.tick()


def test_repeated_transport_outages_keep_only_original_authenticated_window(system):
    system.clock.advance(5)
    once(system)
    anchor = system.engine.clock.anchor
    assert sample(system)["used_sec"] == 1
    system.peer.error = TimeoutError()
    for second, used in ((780, 2), (781, 3), (790, 4), (900, 5)):
        system.clock.tick = second*SECOND
        once(system)
        assert system.creds() is None
        assert system.engine.clock.anchor == anchor
        assert sample(system)["used_sec"] == used
    assert system.peer.beats == 1 and system.peer.refreshes == 3
    system.clock.tick = 5*SECOND+MAX_AGE-1
    once(system)
    assert sample(system)["mode"] == "allowed"
    before = system.engine.store.snapshot()
    system.clock.tick += 1
    once(system)
    expired = sample(system)
    assert expired["mode"] == "safe_stop" and not expired["collection"] and not expired["restricted"]
    assert system.quota.domain_state().mode == "safe_stop"
    assert system.engine.store.snapshot() == before


def test_outage_never_bypasses_visibility_or_power_event(system):
    system.peer.error = ConnectionRefusedError()
    system.clock.advance(780)
    once(system)
    assert sample(system)["collection"]
    system.clock.advance()
    assert not sample(system, visible=False)["collection"]
    system.quota.power_event(4)
    system.clock.advance()
    assert not sample(system)["collection"] and system.engine.clock.read() is None


@pytest.mark.parametrize("failure", ["tls", "storage", "reject", "server", "restart", "foreign", "rollback"])
def test_only_an_existing_session_transport_loss_may_continue(system, failure):
    system.creds()
    system.peer.error = OSError()
    if failure == "tls":
        system.peer.error = ssl.SSLCertVerificationError()
    elif failure == "storage":
        system.peer.error = None
        system.vault.broken = True
    elif failure == "reject":
        system.peer.error = RemoteRejected(401)
    elif failure == "server":
        system.peer.error = RemoteRejected(503)
    elif failure == "restart":
        system.creds = Credentials(system.peer, system.vault, system.seconds)
    elif failure == "foreign":
        system.creds.record["child_id"] = "foreign"
    elif failure == "rollback":
        system.clock.advance(10)
        system.creds()
    system.clock.tick = (5 if failure == "rollback" else 780)*SECOND
    once(system)
    assert system.engine.clock.read() is None
    assert sample(system)["mode"] == "safe_stop" and system.peer.beats == 0


def test_rejection_of_interrupted_token_ends_outage_before_next_poll(system):
    old = system.creds()
    system.clock.advance(780)
    system.peer.error = ConnectionResetError()
    def late_denial():
        assert system.engine.clock.read() is not None
        system.creds.reject(old)
        assert system.engine.clock.read() is None
    once(system, late_denial)
    assert not sample(system)["collection"]


def test_lost_refresh_then_unauthorized_retry_does_not_restore_scope(system):
    system.clock.advance(780)
    system.peer.error = TimeoutError()
    once(system)
    assert sample(system)["collection"]
    system.clock.advance(10)
    system.peer.error = RemoteRejected(403)
    once(system)
    assert system.creds.status()["state"] == "reauthorize"
    assert not sample(system)["collection"]


def test_rejected_credential_cannot_restore_anchor_from_inflight_heartbeat(system):
    system.peer.on_heartbeat = system.creds.reject
    once(system)
    assert system.engine.clock.read() is None
    assert not sample(system)["collection"]


def test_delayed_denial_of_rotated_token_does_not_cancel_new_session(system):
    old = system.creds()
    system.clock.advance(780)
    once(system, lambda: system.creds.reject(old))
    assert system.creds() and system.creds() != old
    assert sample(system)["collection"] and system.peer.beats == 1


@pytest.mark.parametrize(("error", "preserve"), [
    (FileNotFoundError(), False), (PermissionError(), False), (OSError(), False),
    (OSError(errno.ENETUNREACH, "fixture"), True), (http.client.RemoteDisconnected(), True),
])
def test_only_recognizable_network_errors_preserve_anchor(system, error, preserve):
    system.peer.error = error
    system.clock.advance(780)
    once(system)
    assert sample(system)["collection"] is preserve


def test_recovered_network_gets_fresh_heartbeat_without_regrant(system):
    assert sample(system)["used_sec"] == 1
    system.clock.advance(780)
    system.peer.error = TimeoutError()
    once(system)
    assert sample(system)["used_sec"] == 2
    system.clock.advance(10)
    system.peer.error = None
    once(system)
    assert system.creds.status()["state"] == "connected"
    assert system.engine.clock.anchor[0] == BASE+790*SECOND
    assert sample(system)["used_sec"] == 3
