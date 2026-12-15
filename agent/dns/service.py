"""Caller-owned DNS worker: explicit Lab scope, no host configuration changes."""
import threading
from contextlib import ExitStack

from dnslib import RCODE,DNSError

from agent.dns.listener import bound_listeners,validate_bind
from agent.dns.proxy import DnsProxy
from agent.dns.wire import parse_query,error_reply,malformed_reply


class DnsService:
    def __init__(self,upstream,state,*,synthetic=False,host="127.0.0.1",port=0,on_ready=None,
                 dual_stack=False,client_lab=False):
        if client_lab is False:
            validate_bind(host,port)
        else:
            validate_bind(host,port,client_lab=client_lab)
        if type(dual_stack) is not bool or (dual_stack and (host!="127.0.0.1" or port!=(53 if client_lab else 0))):
            raise ValueError("explicit ephemeral dual-stack loopback scope required")
        self.dual_stack = dual_stack
        self.client_lab = client_lab
        self.proxy = DnsProxy(upstream,state,synthetic=synthetic)
        if on_ready is not None and not callable(on_ready):
            raise ValueError("invalid Lab readiness callback")
        self.host,self.port,self.on_ready = host,port,on_ready
        self.endpoint = None
        self.endpoints = ()
        self.lock = threading.Lock()

    def _resolve(self,wire,tcp,stop):
        if stop.is_set():
            try:
                return error_reply(parse_query(wire),RCODE.SERVFAIL).pack()
            except (DNSError,ValueError,IndexError):
                return malformed_reply(wire)
        return self.proxy.handle(wire,tcp)

    def _bind(self, host, stop):
        resolve = lambda wire,tcp:self._resolve(wire,tcp,stop)
        if self.client_lab:
            return bound_listeners(resolve, host=host, port=self.port, client_lab=True)
        return bound_listeners(resolve, host=host, port=self.port)

    def run(self,stop,ready):
        with self.lock:
            ready.clear()
            try:
                self.proxy.close()
                if stop.is_set():
                    return
                with ExitStack() as stack:
                    hosts = (self.host, "::1") if self.dual_stack else (self.host,)
                    pairs = [stack.enter_context(self._bind(host, stop)) for host in hosts]
                    for pair in pairs:
                        pair.check()
                    if stop.is_set():
                        return
                    self.endpoints = tuple(pair.endpoint for pair in pairs)
                    self.endpoint = self.endpoints[0]
                    if self.on_ready is not None:
                        self.on_ready(self.endpoint)
                    ready.set()
                    while not stop.wait(0.25):
                        for pair in pairs:
                            pair.check()
                        self.proxy.refresh()
                    for pair in pairs:
                        pair.check()
            finally:
                self.endpoint = None
                self.endpoints = ()
                self.proxy.close()
