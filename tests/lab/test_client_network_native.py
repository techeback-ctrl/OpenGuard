"""Opt-in Windows 10/11 Client actuator acceptance, NEVER on hosted CI.

Synthetic policy transitions only. Actual WSS ownership, timing, peer traffic,
other-user negative controls and crash/reboot acceptance remain separate.
"""
import os
import sys

import pytest
from dnslib import A, AAAA, DNSRecord, QTYPE, RCODE, RR

from agent.dns.listener import listening
from agent.dns.wire import clean_query, exchange
from agent.policy.client_network import make_plan
from agent.policy.domain_rules import DomainState
from tools.windows_client_network import CONFIRMATION, client_network_session, require_client_admin

pytestmark = pytest.mark.skipif(
    sys.platform != "win32" or os.getenv("GITHUB_ACTIONS") == "true"
    or os.getenv("OGK_CLIENT_NETWORK_LAB") != "1"
    or os.getenv("OGK_CLIENT_NETWORK_CONFIRM") != CONFIRMATION,
    reason="only explicitly isolated local Windows Client admin Lab",
)


def resolver(wire, _tcp):
    query = DNSRecord.parse(wire)
    reply = query.reply(ra=1, aa=0)
    if query.q.qtype == QTYPE.A:
        reply.add_answer(RR(query.q.qname, QTYPE.A, ttl=1, rdata=A("127.0.0.1")))
    elif query.q.qtype == QTYPE.AAAA:
        reply.add_answer(RR(query.q.qname, QTYPE.AAAA, ttl=1, rdata=AAAA("::1")))
    return reply.pack()


def verify_dns(restricted):
    for host in ("127.0.0.1", "::1"):
        for tcp in (False, True):
            for name in ("ordinary.test", "school.test", "emergency.test", "ogk-server.test"):
                query = clean_query(name, QTYPE.AAAA if host == "::1" else QTYPE.A)
                result = exchange(query, (host, 53), tcp)
                expected = RCODE.REFUSED if restricted and name == "ordinary.test" else RCODE.NOERROR
                assert result.header.rcode == expected


def test_client_native_cmdlet_apply_and_restore():
    require_client_admin(CONFIRMATION)
    plan = make_plan(os.environ["OGK_CLIENT_ADAPTER_GUID"], os.environ["OGK_CLIENT_RUN_GUID"])
    child = os.environ["OGK_CLIENT_CHILD_SID"]
    digest = os.environ["OGK_CLIENT_PROGRAM_SHA256"]
    state = [DomainState(1, "allowed", ())]
    with listening(resolver) as upstream:
        with client_network_session(plan, child, digest, CONFIRMATION, upstream,
                                    lambda: state[0], lambda: True) as session:
            backend = session.lease.backend
            verify_dns(False)
            state[0] = DomainState(1, "restricted", ())
            session.reconcile()
            assert session.lease.active
            assert all(backend.read(item) == item.after for item in plan.changes)
            verify_dns(True)
            session.reconcile()  # still manually locked (e.g. ADD15)
            assert session.lease.active
            state[0] = DomainState(1, "allowed", ())
            session.reconcile()
            assert not session.lease.active
            assert all(backend.read(item) == item.before for item in plan.changes)
            verify_dns(False)
            state[0] = DomainState(2, "restricted", ())
            session.reconcile()
            assert session.lease.active
        assert all(backend.read(item) == item.before for item in plan.changes)
    print("Client native actuator: read-back, dual-stack DNS and normal restoration PASS", flush=True)
