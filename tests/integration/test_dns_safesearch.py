"""T047/T052: DNS rewrite without public search requests or search content."""
import pytest
from dnslib import QTYPE,RCODE

from agent.policy.domain_rules import DomainState
from dns_fixture import dns_lab,ask


@pytest.mark.parametrize("name,target",[("www.google.com","forcesafesearch.google.com"),
    ("www.bing.com","strict.bing.com"),("edgeservices.bing.com","strict.bing.com")])
def test_safe_search_alias(name,target):
    with dns_lab() as (endpoint,proxy,resolver,state):
        response = ask(endpoint,name)
        assert response.header.rcode==RCODE.NOERROR
        assert [(r.rtype,str(r.rname).rstrip(".")) for r in response.rr]==[(QTYPE.CNAME,name),(QTYPE.A,target)]
        assert str(response.rr[0].rdata).rstrip(".")==target
        assert resolver.received==[(target,False,QTYPE.A,0,0,0)]
        alias = ask(endpoint,name,QTYPE.CNAME,tcp=True)
        assert len(alias.rr)==1 and str(alias.rr[0].rdata).rstrip(".")==target
        ipv6 = ask(endpoint,name,QTYPE.AAAA)
        assert ipv6.rr[-1].rtype==QTYPE.AAAA
        state[0]=DomainState(0,"safe_stop",())
        plain = ask(endpoint,name)
        assert plain.rr[0].rtype==QTYPE.A and resolver.received[-1][0]==name


def test_locked_search_refused_and_nt6_preserved():
    with dns_lab() as (endpoint,proxy,resolver,state):
        state[0]=DomainState(1,"restricted",())
        assert ask(endpoint,"www.google.com").header.rcode==RCODE.REFUSED
        assert ask(endpoint,"emergency.test").header.rcode==RCODE.NOERROR
        assert [r[0] for r in resolver.received]==["emergency.test"]


def test_safe_search_alias_cannot_override_parent_target_deny():
    with dns_lab() as (endpoint,proxy,resolver,state):
        state[0]=DomainState(2,"allowed",(("strict.bing.com",False,"block"),))
        for qtype in (QTYPE.A,QTYPE.AAAA,QTYPE.CNAME):
            assert ask(endpoint,"www.bing.com",qtype).header.rcode==RCODE.REFUSED
        assert not resolver.received
