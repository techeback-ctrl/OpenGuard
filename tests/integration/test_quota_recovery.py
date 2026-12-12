"""One synthetic 180+60s cycle with a pinned WSS, owned HTTPS and UDP/TCP DNS."""
from contextlib import closing
from dataclasses import replace
from types import SimpleNamespace

from dnslib import RCODE

from agent.policy.app_controller import AppController
from agent.policy.app_rules import AppIdentity
from agent.policy.domain_rules import DomainState
from agent.time.clock import TrustedClock, SECOND
from dns_fixture import dns_lab, ask
from server import device_auth
from shared.commands import DAY_US, VN_OFFSET_US, local_day
from test_commands import payload, status, submit
from test_dns_network import web_fixture
from test_enrollment import lab as base_lab, endpoint
from test_quota_live import ACTIVE, compose, lab
from test_requests import payload as request_payload, decide
from tls_fixture import tls_endpoint
from tools.dns_lab.session import OwnedHttpsSession
from tools.lab_tls import generate

APP = AppIdentity("reader.exe", "b"*64, "ordinary")
IDLE = replace(ACTIVE, idle_sec=300)


def exhaust(runtime, token, now):
    start = now[0]
    assert runtime.synchronize(token, ACTIVE, local_day(start))
    warnings = []
    for second in range(180):
        now[0] = start + second*SECOND
        view = runtime.observe(ACTIVE)
        assert view["mode"] == "allowed" and view["used_sec"] == second+1
        if view["warning_sec"] is not None:
            warnings.append((second+1, view["warning_sec"]))
    assert warnings == [(120, 60)]
    now[0] = start + 180*SECOND
    assert runtime.observe(ACTIVE)["grace_sec"] == 60


def check_routes(dns, session, gate, mode):
    assert session.state().mode == mode
    restricted = mode == "restricted"
    outcome = gate.admission(APP)
    assert outcome.state == ("launch_denied" if restricted else "not_restricted")
    assert outcome.reason == ("quota_exhausted" if restricted else "ordinary_allowed")
    assert gate.admission(replace(APP, role="school")).reason == "nt6_or_safety"
    for tcp in (False, True):
        assert ask(dns, "ordinary.test", tcp=tcp).header.rcode == (RCODE.REFUSED if restricted else RCODE.NOERROR)
        assert ask(dns, "school.test", tcp=tcp).header.rcode == RCODE.NOERROR
        assert ask(dns, "game-01.games.test", tcp=tcp).header.rcode == RCODE.REFUSED
    assert session.request()[0] == ("denied_policy" if restricted else "connected")


def confirm_offer(channel, runtime, endpoint, expected, added):
    receipt = channel.receive(eligible=lambda:runtime.eligible(IDLE), timeout=5)
    assert receipt["command_id"] == expected and receipt["status"] == "applied"
    assert receipt["added_sec"] == added and not receipt["manual_locked"]
    channel.ack(receipt)
    assert status(endpoint, expected)[1]["receipt"] == receipt


def recover(lab, endpoint, tokens, command, runtime, now, check):
    device = tokens["access_token"]
    wire = runtime.cycle.heartbeat.transport
    with command.session(device) as channel:
        now[0] += 10_000
        unlock = payload(tokens, "unlock")
        assert submit(lab, endpoint, unlock)[0] == 202
        confirm_offer(channel, runtime, endpoint, unlock["command_id"], 0)
        check("restricted")
        now[0] += 10_000
        data = request_payload(tokens)
        assert wire.request("/device/requests", device, data)["status"] == "pending"
        code, granted = decide(lab, endpoint, data["request_id"])
        assert code == 200 and granted["effect"]["status"] == "queued"
        confirm_offer(channel, runtime, endpoint, granted["effect"]["command_id"], 900)
        # No extra sampler tick between the journal commit and either decision.
        check("allowed")
        assert decide(lab, endpoint, data["request_id"])[1]["effect"]["status"] == "applied"
        assert runtime.engine.journal.state()["bonus_sec"] == 900
        view = runtime.observe(IDLE)
        assert view["remaining_sec"] == 900 and view["used_sec"] == 180


def exercise(lab, endpoint, tokens, command, runtime, now, dns, session):
    gate = AppController(lambda app:runtime.application_decision(app, ACTIVE), synthetic=True)
    def check(mode):
        check_routes(dns, session, gate, mode)
    check("grace")
    original = session.connection.sock
    now[0] += 59*SECOND
    assert runtime.observe(ACTIVE)["grace_sec"] == 1
    check("grace")
    assert original is session.connection.sock
    now[0] += SECOND
    assert runtime.observe(ACTIVE)["reason"] == "quota_exhausted"
    check("restricted")
    assert original.fileno() == -1
    recover(lab, endpoint, tokens, command, runtime, now, check)
    assert session.connection.sock is not original


def test_quota_expiry_unlock_and_approved_time_restore_one_device(lab, endpoint, tmp_path, monkeypatch):
    # Local noon avoids a day boundary even if the real test starts at midnight.
    day = (device_auth.now_us() + VN_OFFSET_US)//DAY_US
    now = [day*DAY_US - VN_OFFSET_US + DAY_US//2]
    clock = lambda:now[0]*1000
    monkeypatch.setattr(device_auth, "time", SimpleNamespace(time_ns=clock))
    tokens, command, engine, runtime = compose(lab, endpoint, tmp_path)
    engine.clock = TrustedClock(clock, clock)
    command.clock = lambda:now[0]/SECOND
    def state():
        return DomainState.verified(*runtime.domain_snapshot(ACTIVE))
    with runtime.sampling_session():
        exhaust(runtime, tokens["access_token"], now)
        with dns_lab(provider=state) as (dns, _, resolver, _):
            with tls_endpoint(web_fixture([]), generate(tmp_path/"owned-certs")) as web:
                with closing(OwnedHttpsSession(web, dns, state, "ordinary", synthetic=True)) as session:
                    exercise(lab, endpoint, tokens, command, runtime, now, dns, session)
            assert {row[0] for row in resolver.received} == {"ordinary.test", "school.test"}
