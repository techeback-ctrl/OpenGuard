"""Explicit loopback synthetic DNS proxy; never changes host network configuration."""
from threading import RLock

from dnslib import DNSRecord,DNSError,RCODE,QTYPE,RR,CNAME,PTR

from agent.dns.cache import DnsCache,MAX_TTL
from agent.dns.safesearch import safe_target
from agent.dns.wire import (parse_query,malformed_reply,error_reply,resolve_upstream,
                            TYPES,UDP_MAX,MAX_WIRE)
from agent.policy.domain_rules import evaluate,blocked,lab_domain
from shared.domain_categories import normalize,load_catalog

MAX_ANSWERS = 32


def validate_endpoint(endpoint):
    if (not isinstance(endpoint,tuple) or len(endpoint)!=2 or endpoint[0]!="127.0.0.1"
            or type(endpoint[1]) is not int or not 1024<=endpoint[1]<=65535):
        raise ValueError("explicit high-port loopback resolver required")


def checked_answers(reply,start,qtype,permits):
    """Follow only the requested owner/alias chain, rejecting unrelated records."""
    if len(reply.rr)>MAX_ANSWERS:
        raise ValueError("too many DNS answers")
    name,remaining = start,list(reply.rr)
    seen,answer = set(),[]
    while remaining:
        if name in seen or not permits(name):
            raise ValueError("invalid or blocked alias")
        seen.add(name)
        current = [rr for rr in remaining if normalize(str(rr.rname))==name]
        if not current or any(rr.rclass!=1 or rr.rtype not in (qtype,QTYPE.CNAME) for rr in current):
            raise ValueError("unrelated DNS answer")
        aliases = [rr for rr in current if rr.rtype==QTYPE.CNAME]
        for rr in current:
            rr.ttl = min(rr.ttl,MAX_TTL)
        answer.extend(current)
        remaining = [rr for rr in remaining if rr not in current]
        if aliases:
            if len(aliases)!=1 or len(current)!=1:
                raise ValueError("invalid alias RRset")
            name = normalize(str(aliases[0].rdata))
            if not permits(name):
                raise ValueError("blocked alias target")
        elif remaining:
            raise ValueError("unrelated trailing answer")
    return answer


class DnsProxy:
    def __init__(self,upstream,state,*,synthetic=False,clock=None):
        if synthetic is not True or not callable(state):
            raise ValueError("explicit synthetic DNS Lab required")
        validate_endpoint(upstream)
        self.upstream,self.state = upstream,state
        self._initialize(clock)

    def _initialize(self, clock):
        self.catalog = load_catalog()
        self.cache = DnsCache() if clock is None else DnsCache(clock)
        self.lock = RLock()

    def decision(self, name, state):
        return evaluate(name, state, self.catalog)

    def resolve(self, name, qtype):
        return resolve_upstream(name, qtype, self.upstream)

    def refresh(self):
        with self.lock:
            state = self.state()
            self.cache.scope(state)
            if state.mode=="safe_stop":
                self.cache.clear()

    def close(self):
        with self.lock:
            self.cache.clear()

    def handle(self,wire,tcp=False,*,activity=None,notice=None):
        try:
            query = parse_query(wire)
            name = normalize(str(query.q.qname))
        except (DNSError,ValueError,UnicodeError,IndexError):
            return malformed_reply(wire)
        # A local health probe must never wait on policy storage or the cache lock.
        if name=="1.0.0.127.in-addr.arpa" and query.q.qtype==QTYPE.PTR:
            reply = query.reply(ra=1,aa=0)
            reply.add_answer(RR(name,QTYPE.PTR,ttl=30,rdata=PTR("ogk-resolver.test")))
            return reply.pack()
        with self.lock:
            reply = self._resolve(query,name,activity=activity,notice=notice)
            result = reply.pack()
            if len(result)>(MAX_WIRE if tcp else UDP_MAX):
                reply = query.reply(ra=1,aa=0)
                reply.header.tc = 1
                result = reply.pack()
            return result

    def activity_subject(self, name):
        return name if lab_domain(name) else None

    def _resolve(self,query,name,*,activity=None,notice=None):
        state = self.state()
        self.cache.scope(state)
        reason = self.decision(name, state)
        # Unattributed traffic never supplies an observer.
        subject = None
        if activity is not None and state.mode != "safe_stop" and query.q.qtype in TYPES:
            subject = self.activity_subject(name)
        if subject is not None:
            # The observer reauthorizes the exact snapshot and may decline
            # attribution. Its outcome must not change the DNS decision or
            # invent an event for an unowned query.
            activity(subject,blocked(reason),state)
            # An owned event write can outlive the policy that authorized the query.
            if self.state()!=state:
                self.cache.clear()
                return error_reply(query,RCODE.SERVFAIL)
        if blocked(reason):
            if (notice is not None and lab_domain(name) and reason in ("block_parent","block_category","block_lock")
                    and query.q.qtype in TYPES and self.state()==state):
                notice(name,(state.lock_reason or reason) if reason=="block_lock" else reason,state)
            return self._refused(query, reason, state)
        if query.q.qtype not in TYPES:
            return error_reply(query,RCODE.NOTIMP)
        return self._answer(query,name,state)

    def _refused(self, query, reason, state):
        return error_reply(query, RCODE.REFUSED)

    def _answer(self,query,name,state):
        key = (name,query.q.qtype)
        cached = self.cache.get(key)
        if cached is not None:
            if self.state()!=state:
                self.cache.clear()
                return error_reply(query,RCODE.SERVFAIL)
            cached.header.id = query.header.id
            cached.questions = query.questions[:]
            return cached
        try:
            response = self._forward(query,name,state)
            if self.state()!=state:
                self.cache.clear()
                return error_reply(query,RCODE.SERVFAIL)
            if state.mode!="safe_stop":
                self.cache.put(key,response)
            return response
        except (OSError,EOFError,DNSError,ValueError,UnicodeError,IndexError):
            return error_reply(query,RCODE.SERVFAIL)

    def permits_alias(self, origin, alias, state):
        return not blocked(self.decision(alias, state))

    def _forward(self,query,name,state):
        target = safe_target(name,state)
        upstream_name = target or name
        qtype = query.q.qtype
        if target and blocked(self.decision(target, state)):
            return error_reply(query,RCODE.REFUSED)
        if target and qtype==QTYPE.CNAME:
            response = query.reply(ra=1,aa=0)
            response.add_answer(RR(name,QTYPE.CNAME,ttl=60,rdata=CNAME(target)))
            return response
        received = self.resolve(upstream_name, qtype)
        response = query.reply(ra=1,aa=0)
        response.header.rcode = received.header.rcode
        if received.header.rcode!=RCODE.NOERROR:
            return response
        permits = lambda alias:self.permits_alias(name, alias, state)
        answers = checked_answers(received,upstream_name,qtype,permits)
        if target and answers:
            response.add_answer(RR(name,QTYPE.CNAME,ttl=min(60,min(rr.ttl for rr in answers)),
                                   rdata=CNAME(target)))
        response.add_answer(*answers)
        return response
