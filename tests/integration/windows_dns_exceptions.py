"""Opt-in. Windows name resolution only for three fixed public test hosts."""
import socket

from dnslib import A, QTYPE, RCODE, RR

from agent.dns.listener import bound_listeners
from agent.dns.proxy import DnsProxy
from agent.dns.wire import clean_query, error_reply, exchange, parse_query
from agent.policy.domain_rules import DomainState
from shared.domain_categories import normalize

PUBLIC = ("mit.edu", "hcmus.edu.vn", "example.org")
DENIED = ("www.youtube.com", "video.googlevideo.com", "example.org.evil.test", "mit.edu.evil.test")


def run():
    forwarded = set()

    def resolver(wire, tcp):
        query = parse_query(wire)
        host = normalize(str(query.q.qname))
        forwarded.add(host if host in PUBLIC else "unexpected")
        if host not in PUBLIC or query.q.qtype != QTYPE.A:
            return error_reply(query, RCODE.REFUSED).pack()
        response = query.reply(aa=0, ra=1)
        for record in socket.getaddrinfo(host + ".", None, socket.AF_INET, socket.SOCK_STREAM):
            response.add_answer(RR(host, QTYPE.A, ttl=0, rdata=A(record[4][0])))
        return response.pack()

    state = DomainState(4, "restricted", (("example.org", False, "allow"),), "quota_exhausted")
    with bound_listeners(resolver) as upstream:
        proxy = DnsProxy(upstream.endpoint, lambda: state, synthetic=True)
        with bound_listeners(proxy.handle) as listener:
            for tcp in (False, True):
                for host in DENIED + PUBLIC:
                    result = exchange(clean_query(host, QTYPE.A), listener.endpoint, tcp)
                    if host in DENIED:
                        assert result.header.rcode == RCODE.REFUSED and not result.rr
                    else:
                        assert result.header.rcode == RCODE.NOERROR and result.rr, host
                assert forwarded == set(PUBLIC)
                print("TCP" if tcp else "UDP", "3 resolved, 4 refused, no denied upstream")


if __name__ == "__main__" and __debug__:
    run()
