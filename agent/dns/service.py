"""Caller-owned DNS worker: explicit Lab scope, no host configuration changes."""
import threading

from dnslib import RCODE,DNSError

from agent.dns.listener import bound_listeners,validate_bind
from agent.dns.proxy import DnsProxy
from agent.dns.wire import parse_query,error_reply,malformed_reply


class DnsService:
    def __init__(self,upstream,state,*,synthetic=False,host="127.0.0.1",port=0,on_ready=None):
        validate_bind(host,port)
        self.proxy = DnsProxy(upstream,state,synthetic=synthetic)
        if on_ready is not None and not callable(on_ready):
            raise ValueError("invalid Lab readiness callback")
        self.host,self.port,self.on_ready = host,port,on_ready
        self.endpoint = None
        self.lock = threading.Lock()

    def _resolve(self,wire,tcp,stop):
        if stop.is_set():
            try:
                return error_reply(parse_query(wire),RCODE.SERVFAIL).pack()
            except (DNSError,ValueError,IndexError):
                return malformed_reply(wire)
        return self.proxy.handle(wire,tcp)

    def run(self,stop,ready):
        with self.lock:
            ready.clear()
            try:
                self.proxy.close()
                if stop.is_set():
                    return
                with bound_listeners(lambda wire,tcp:self._resolve(wire,tcp,stop),
                                     host=self.host,port=self.port) as pair:
                    self.endpoint = pair.endpoint
                    if self.on_ready is not None:
                        self.on_ready(self.endpoint)
                    ready.set()
                    while not stop.wait(0.25):
                        pair.check()
                        self.proxy.refresh()
                    pair.check()
            finally:
                self.endpoint = None
                self.proxy.close()
