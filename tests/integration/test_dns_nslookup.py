"""Actual Windows nslookup to the isolated loopback DNS port 53, no system DNS change."""
import os
import socket
import subprocess
import sys

import pytest

from agent.dns.listener import bound_listeners
from dns_fixture import dns_lab,ask
from dnslib import QTYPE, RCODE
from test_dns_service import assert_closed
from agent.policy.domain_rules import DomainState
from tools.windows_lab_dns import dns_watch, query_owned_resolver

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1"
    or os.getenv("GITHUB_ACTIONS")!="true",reason="explicit hosted Windows DNS Lab")


@pytest.mark.parametrize("name,target",[("www.google.com","forcesafesearch.google.com"),
    ("www.bing.com","strict.bing.com")])
def test_nslookup_safesearch_cname(name,target):
    trace = []
    with dns_lab(trace=trace,port=53) as (endpoint,proxy,resolver,state):
        assert endpoint==("127.0.0.1",53)
        result = subprocess.run(["nslookup","-nosearch",
                                 "-timeout=2","-retry=1","-type=CNAME",name+".","127.0.0.1"],
                                capture_output=True,text=True,timeout=15,errors="replace")
        assert result.returncode==0, "nslookup failed"
        assert target in result.stdout.lower(), (result.stdout,result.stderr,trace)
        assert any(row[0].lower()==name+"." and row[1]==5 and row[3]==0 for row in trace)
        print("nslookup verified synthetic CNAME "+name+" -> "+target,flush=True)


def test_owned_port53_conflict_rollback_and_recovery():
    address = ("127.0.0.1",53)
    # Own UDP first, so TCP bind succeeds but the second listener cannot bind.
    # Never stop or replace a system resolver to obtain this port.
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as occupied:
        occupied.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        occupied.bind(address)
        with pytest.raises(OSError):
            with bound_listeners(lambda *_:b"",port=53):
                pytest.fail("partial listener unexpectedly activated")
        assert occupied.getsockname()==address
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as client:
            client.settimeout(0.5)
            assert client.connect_ex(address)!=0
    with dns_lab(port=53) as (endpoint,proxy,resolver,state):
        assert endpoint==address
        for tcp in (False,True):
            assert ask(endpoint,"ordinary.test",tcp=tcp).header.rcode==RCODE.NOERROR
    assert_closed(address)
    print("Owned port 53 conflict: partial TCP bind rolled back; UDP/TCP recovery and final release verified",flush=True)


@pytest.mark.skipif(os.getenv("OGK_SCM_SECURITY_LAB") != "1", reason="explicit hosted adapter comparison")
def test_native_resolver_policy_and_unchanged_adapter():
    trace = []
    with dns_watch("hosted") as baseline:
        with dns_lab(trace=trace, port=53) as (endpoint, proxy, resolver, state):
            baseline.check("installed")
            for kind, tcp in (("A", False), ("AAAA", True)):
                assert query_owned_resolver("ordinary.test", kind, tcp=tcp) == 0
                qtype = getattr(QTYPE, kind)
                assert ("ordinary.test.", qtype, tcp, RCODE.NOERROR) in trace
            state[0] = DomainState(2, "restricted", ())
            baseline.check("checked")
            count = len(resolver.received)
            trace.clear()
            for kind, tcp in (("A", False), ("AAAA", True)):
                query_owned_resolver("ordinary.test", kind, tcp=tcp)
                assert ("ordinary.test.", getattr(QTYPE, kind), tcp, RCODE.REFUSED) in trace
            assert len(resolver.received) == count
            assert query_owned_resolver("school.test", "A") == 0
            assert query_owned_resolver("ogk-server.test", "AAAA", tcp=True) == 0
            assert ("school.test.", QTYPE.A, False, RCODE.NOERROR) in trace
            assert ("ogk-server.test.", QTYPE.AAAA, True, RCODE.NOERROR) in trace
            state[0] = DomainState(3, "allowed", ())
            assert query_owned_resolver("ordinary.test", "A") == 0
            assert ("ordinary.test.", QTYPE.A, False, RCODE.NOERROR) in trace
            baseline.check("recovery")
        assert_closed(endpoint)
        baseline.check("stop")
    print("Native explicit DNS resolver: UDP/TCP, NT6, policy recovery and unchanged adapter PASS", flush=True)
