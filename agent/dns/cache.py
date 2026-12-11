"""Bounded in-memory positive DNS cache; no persistence or negative history."""
from collections import OrderedDict
import math
import time

from dnslib import DNSRecord

MAX_TTL = 300
CAPACITY = 128


class DnsCache:
    def __init__(self,clock=time.monotonic):
        self.clock = clock
        self.entries = OrderedDict()
        self.state = None
        self.last = -1

    def clear(self):
        self.entries.clear()

    def scope(self,state):
        now = self.clock()
        if state!=self.state or now<self.last:
            self.clear()
        self.state,self.last = state,now
        for key,(_,created,ttl) in list(self.entries.items()):
            if now-created>=ttl:
                del self.entries[key]

    def get(self,key):
        self.scope(self.state)
        item = self.entries.get(key)
        if item is None:
            return None
        wire,created,_ = item
        reply = DNSRecord.parse(wire)
        elapsed = math.ceil(max(0,self.clock()-created))
        for rr in reply.rr:
            rr.ttl = max(0,rr.ttl-elapsed)
        if any(rr.ttl==0 for rr in reply.rr):
            del self.entries[key]
            return None
        self.entries.move_to_end(key)
        return reply

    def put(self,key,reply):
        if not reply.rr or reply.header.rcode or reply.header.tc:
            return
        ttl = min(rr.ttl for rr in reply.rr)
        if ttl<=0:
            return
        self.entries[key] = (reply.pack(),self.clock(),min(ttl,MAX_TTL))
        self.entries.move_to_end(key)
        while len(self.entries)>CAPACITY:
            self.entries.popitem(last=False)
