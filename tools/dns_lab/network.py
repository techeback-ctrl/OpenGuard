"""Cooperative network admission for one fixed disposable HTTPS fixture.

Not a firewall, transparent proxy, DNS redirect or OS network control.
The registered route names are local fixture constants, not user URLs.
"""
import http.client
import socket
import ssl
import time

from dnslib import DNSRecord,QTYPE,RCODE

from agent.dns.wire import exchange,clean_query,frame,read_frame
from agent.policy.domain_rules import evaluate,blocked
from shared.domain_categories import load_catalog

ROUTES = {"ordinary":("ordinary.test","GET","/ordinary"),
          "school":("school.test","GET","/school"),
          "direct_ip":("ordinary.test","GET","/ordinary"),
          "doh":("resolver.test","POST","/dns-query"),
          "dot":("resolver.test",None,None)}


class ManagedLabClient:
    def __init__(self,endpoint,dns,state,*,synthetic=False,dot_endpoint=None):
        if synthetic is not True:
            raise ValueError("explicit disposable HTTPS fixture required")
        self.endpoint,self.dns,self.state = endpoint,dns,state
        self.catalog = load_catalog()
        self.dot_endpoint = dot_endpoint
        if dot_endpoint is not None:
            port, context = dot_endpoint
            if (type(port) is not int or not 1024 <= port <= 65535
                    or not isinstance(context, ssl.SSLContext) or not context.check_hostname
                    or context.verify_mode != ssl.CERT_REQUIRED):
                raise ValueError("explicit verified loopback DoT fixture required")

    def request(self,route):
        name,method,path = ROUTES[route]
        state = self.state()
        reason = evaluate(name,state,self.catalog)
        if blocked(reason):
            return "denied_policy",None
        if state.mode!="safe_stop" and route in ("direct_ip","doh","dot"):
            return "denied_route",None
        if route in ("ordinary","school"):
            answer = exchange(clean_query(name,QTYPE.A),self.dns)
            if answer.header.rcode!=RCODE.NOERROR or not any(
                    rr.rtype==QTYPE.A and str(rr.rdata)=="127.0.0.1" for rr in answer.rr):
                return "dns_unavailable",None
        if self.state()!=state:
            return "policy_changed",None
        if route=="dot":
            return self._dot(state)
        body = clean_query("ordinary.test",QTYPE.A).pack() if route=="doh" else None
        port,context = self.endpoint
        # Fixture server address is fixed; certificate checks remain enabled.
        connection = http.client.HTTPSConnection("127.0.0.1",port,context=context,timeout=3)
        try:
            connection.request(method,path,body,{"Content-Type":"application/dns-message"} if body else {})
            response = connection.getresponse()
            payload = response.status,response.read(4096)
            return ("connected",payload) if self.state()==state else ("policy_changed",None)
        finally:
            connection.close()


    def _dot(self, state):
        """Fixed loopback-only DNS-over-TLS negative control, never a resolver fallback."""
        if self.dot_endpoint is None:
            return "route_unavailable", None
        port, context = self.dot_endpoint
        query = clean_query("ordinary.test", QTYPE.A)
        with socket.create_connection(("127.0.0.1", port), timeout=3) as raw:
            with context.wrap_socket(raw, server_hostname="localhost") as peer:
                if self.state()!=state:
                    return "policy_changed", None
                peer.sendall(frame(query.pack()))
                response = DNSRecord.parse(read_frame(peer, time.monotonic()+3))
                if not response.header.qr or response.header.id!=query.header.id or response.q!=query.q:
                    raise ValueError("invalid synthetic DoT response")
                if self.state()!=state:
                    return "policy_changed", None
                return "connected", response.pack()
