"""T045/T050: real loopback UDP/TCP filtering, TTL and negative controls."""
import socket
import struct
import time

import pytest
from dnslib import DNSRecord,QTYPE,RCODE,EDNS0,EDNSOption

from agent.dns.wire import exchange,clean_query,frame,read_frame
from agent.dns.proxy import DnsProxy
from agent.policy.domain_rules import DomainState
from dns_fixture import dns_lab,ask


@pytest.mark.parametrize("tcp",[False,True])
def test_f2_fifty_blocked_twenty_education(tcp):
    deny = ([f"social-{i:02d}.social.test" for i in range(1,21)]
            +[f"game-{i:02d}.games.test" for i in range(1,21)]
            +[f"restricted-{i:02d}.age.test" for i in range(1,11)])
    education = [f"edu-{i:02d}.school.test" for i in range(1,21)]
    with dns_lab() as (endpoint,proxy,resolver,state):
        start = time.monotonic()
        refused = sum(ask(endpoint,name,tcp=tcp).header.rcode==RCODE.REFUSED for name in deny)
        assert not resolver.received
        results = [ask(endpoint,name,tcp=tcp) for name in education]
        false_positive = sum(r.header.rcode!=RCODE.NOERROR or not r.rr for r in results)
        assert refused==50 and false_positive==0
        assert len(resolver.received)==20
        print(f"DNS F2 {'TCP' if tcp else 'UDP'}: blocked={refused}/50 education_false_positive={false_positive}/20 elapsed={time.monotonic()-start:.3f}s")


def test_cache_ttl_revision_and_safe_stop():
    now = [0.]
    with dns_lab(clock=lambda:now[0]) as (endpoint,proxy,resolver,state):
        first = ask(endpoint,"ordinary.test")
        assert first.rr[0].ttl==30
        now[0]=5
        assert ask(endpoint,"ordinary.test",tcp=True).rr[0].ttl==25
        assert len(resolver.received)==1
        now[0]=30
        assert ask(endpoint,"ordinary.test").rr[0].ttl==30
        assert len(resolver.received)==2
        state[0]=DomainState(2,"allowed",(("ordinary.test",False,"block"),))
        assert ask(endpoint,"ordinary.test").header.rcode==RCODE.REFUSED
        assert len(resolver.received)==2 and not proxy.cache.entries
        state[0]=DomainState(0,"safe_stop",())
        assert ask(endpoint,"ordinary.test").header.rcode==RCODE.NOERROR
        assert not proxy.cache.entries


def test_cache_monotonic_rollback_and_close():
    now = [10.]
    with dns_lab(clock=lambda:now[0]) as (endpoint,proxy,resolver,state):
        ask(endpoint,"ordinary.test")
        now[0]=9
        ask(endpoint,"ordinary.test")
        assert len(resolver.received)==2
        proxy.close()
        assert not proxy.cache.entries


def test_tcp_fallback_and_fragmented_pipeline():
    with dns_lab() as (endpoint,proxy,resolver,state):
        request = clean_query("large.test",QTYPE.A)
        assert exchange(request,endpoint).header.tc
        response = exchange(request,endpoint,True)
        assert len(response.rr)==32 and not response.header.tc
        assert [row[1] for row in resolver.received]==[False,True]
        with socket.create_connection(endpoint,timeout=3) as sock:
            one,two = clean_query("a.test",QTYPE.A),clean_query("b.test",QTYPE.AAAA)
            data = frame(one.pack())+frame(two.pack())
            sock.sendall(data[:1])
            sock.sendall(data[1:])
            replies = [DNSRecord.parse(read_frame(sock,time.monotonic()+3)) for _ in range(2)]
            assert [r.header.id for r in replies]==[one.header.id,two.header.id]
            assert [r.rr[0].rtype for r in replies]==[QTYPE.A,QTYPE.AAAA]


def test_upstream_metadata_stripped_and_transaction_matches():
    with dns_lab() as (endpoint,proxy,resolver,state):
        query = clean_query("ordinary.test",QTYPE.A)
        query.add_ar(EDNS0(opts=[EDNSOption(8,b"\x00\x01\x18\x00\xc0\x00\x02")]))
        response = exchange(query,endpoint)
        assert response.header.id==query.header.id and response.q==query.q
        assert resolver.received==[("ordinary.test",False,QTYPE.A,0,0,0)]
        assert not response.ar and not response.auth


def test_alias_to_blocked_name_is_not_returned():
    with dns_lab() as (endpoint,proxy,resolver,state):
        response = ask(endpoint,"alias.test")
        assert response.header.rcode in (RCODE.REFUSED,RCODE.SERVFAIL) and not response.rr
        assert len(resolver.received)==1 and not proxy.cache.entries


def test_resolver_error_and_wrong_id_no_fallback():
    with dns_lab() as (endpoint,proxy,resolver,state):
        resolver.bad_id=True
        assert ask(endpoint,"ordinary.test").header.rcode==RCODE.SERVFAIL
        resolver.bad_id=False
        resolver.fail=True
        assert ask(endpoint,"school.test").header.rcode==RCODE.SERVFAIL
        assert len(resolver.received)==2 and not proxy.cache.entries


def test_bad_queries_refused_without_forwarding():
    with dns_lab() as (endpoint,proxy,resolver,state):
        raw = struct.pack("!H",1234)+b"\x00"
        assert DNSRecord.parse(proxy.handle(raw)).header.rcode==RCODE.FORMERR
        assert ask(endpoint,"ordinary.test",QTYPE.TXT).header.rcode==RCODE.NOTIMP
        assert ask(endpoint,"example.com").header.rcode==RCODE.REFUSED
        query = clean_query("ordinary.test",QTYPE.A)
        query.add_question(clean_query("second.test",QTYPE.A).q)
        assert DNSRecord.parse(proxy.handle(query.pack())).header.rcode==RCODE.FORMERR
        assert not resolver.received


def test_requires_explicit_local_resolver():
    with pytest.raises(ValueError):
        DnsProxy(("127.0.0.1",5300),lambda:None)
    with pytest.raises(ValueError):
        DnsProxy(("192.0.2.1",5300),lambda:None,synthetic=True)


@pytest.mark.parametrize("tcp", [False, True])
@pytest.mark.parametrize("change", ["unlock", "safe_stop", "lock", "policy"])
def test_dns_discards_decision_if_authority_changes_in_observer(tcp, change):
    restricted = DomainState(1, "restricted", ())
    normal = DomainState(1, "allowed", ())
    after = {"lock": restricted, "unlock": normal, "safe_stop": DomainState(0, "safe_stop", ()),
             "policy": DomainState(2, "allowed", (("ordinary.test", False, "block"),))}
    with dns_lab() as (endpoint, proxy, resolver, state):
        state[0] = restricted if change in ("unlock", "safe_stop") else normal
        assert ask(endpoint, "school.test", tcp=tcp).rr and proxy.cache.entries
        seen = []
        def observed(name, blocked, snapshot):
            seen.append((name, blocked))
            state[0] = after[change]
        query = clean_query("ordinary.test", QTYPE.A)
        response = DNSRecord.parse(proxy.handle(query.pack(), tcp, activity=observed))
        assert seen == [("ordinary.test", change in ("unlock", "safe_stop"))]
        assert response.header.rcode == RCODE.SERVFAIL and not response.rr
        assert not proxy.cache.entries
        assert [row[0] for row in resolver.received] == ["school.test"]
        allowed = change in ("unlock", "safe_stop")
        retry = ask(endpoint, "ordinary.test", tcp=tcp)
        assert retry.header.rcode == (RCODE.NOERROR if allowed else RCODE.REFUSED)
        assert len(resolver.received) == 1 + int(allowed)


def test_loopback_ptr_diagnostic_local_only():
    with dns_lab() as (endpoint,proxy,resolver,state):
        answer = ask(endpoint,"1.0.0.127.in-addr.arpa",QTYPE.PTR)
        assert answer.header.rcode==RCODE.NOERROR
        assert str(answer.rr[0].rdata)=="ogk-resolver.test."
        assert ask(endpoint,"2.0.0.127.in-addr.arpa",QTYPE.PTR).header.rcode==RCODE.REFUSED
        assert not resolver.received
