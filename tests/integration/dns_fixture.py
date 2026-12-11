"""Controlled resolver: synthetic answers and transient test assertions only."""
from contextlib import contextmanager

from dnslib import DNSRecord,QTYPE,RCODE,RR,A,AAAA,CNAME

from agent.dns.listener import listening
from agent.dns.wire import exchange,clean_query
from agent.dns.proxy import DnsProxy
from agent.policy.domain_rules import DomainState
from shared.domain_categories import normalize


class Resolver:
    def __init__(self):
        self.received = []
        self.bad_id = False
        self.fail = False

    def handle(self,wire,tcp):
        request = DNSRecord.parse(wire)
        name = normalize(str(request.q.qname))
        # Only this synthetic test fixture retains transient query receipts.
        self.received.append((name,tcp,request.q.qtype,len(request.ar),len(request.auth),len(request.rr)))
        result = request.reply(ra=1,aa=0)
        if self.fail:
            result.header.rcode = RCODE.SERVFAIL
            return result.pack()
        if self.bad_id:
            result.header.id ^= 1
        if name=="large.test" and not tcp:
            result.header.tc = 1
        elif name=="alias.test":
            result.add_answer(RR(name,QTYPE.CNAME,ttl=20,rdata=CNAME("game-01.games.test")),
                              RR("game-01.games.test",QTYPE.A,ttl=20,rdata=A("127.0.0.1")))
        elif name=="large.test":
            for i in range(32):
                result.add_answer(RR(name,QTYPE.A,ttl=30,rdata=A("192.0.2."+str(i+1))))
        elif request.q.qtype==QTYPE.A:
            result.add_answer(RR(name,QTYPE.A,ttl=30,rdata=A("127.0.0.1")))
        elif request.q.qtype==QTYPE.AAAA:
            result.add_answer(RR(name,QTYPE.AAAA,ttl=30,rdata=AAAA("::1")))
        return result.pack()


@contextmanager
def dns_lab(*,provider=None,clock=None,trace=None,port=0):
    resolver = Resolver()
    state = [DomainState(1,"allowed",())]
    with listening(resolver.handle) as upstream:
        proxy = DnsProxy(upstream,provider or (lambda:state[0]),synthetic=True,clock=clock)
        try:
            def handle(wire,tcp):
                reply = proxy.handle(wire,tcp)
                if trace is not None:
                    query = DNSRecord.parse(wire)
                    result = DNSRecord.parse(reply)
                    trace.append((str(query.q.qname),query.q.qtype,tcp,result.header.rcode))
                return reply

            with listening(handle,port=port) as endpoint:
                yield endpoint,proxy,resolver,state
        finally:
            proxy.close()


def ask(endpoint,name,qtype=QTYPE.A,tcp=False):
    return exchange(clean_query(name,qtype),endpoint,tcp)
