"""Cooperative network admission for one fixed disposable HTTPS fixture.

Not a firewall, transparent proxy, DNS redirect or OS network control.
The registered route names are local fixture constants, not user URLs.
"""
import http.client

from dnslib import QTYPE,RCODE

from agent.dns.wire import exchange,clean_query
from agent.policy.domain_rules import evaluate,blocked
from shared.domain_categories import load_catalog

ROUTES = {"ordinary":("ordinary.test","GET","/ordinary"),
          "school":("school.test","GET","/school"),
          "direct_ip":("ordinary.test","GET","/ordinary"),
          "doh":("resolver.test","POST","/dns-query")}


class ManagedLabClient:
    def __init__(self,endpoint,dns,state,*,synthetic=False):
        if synthetic is not True:
            raise ValueError("explicit disposable HTTPS fixture required")
        self.endpoint,self.dns,self.state = endpoint,dns,state
        self.catalog = load_catalog()

    def request(self,route):
        name,method,path = ROUTES[route]
        state = self.state()
        reason = evaluate(name,state,self.catalog)
        if blocked(reason):
            return "denied_policy",None
        if state.mode!="safe_stop" and route in ("direct_ip","doh"):
            return "denied_route",None
        if route in ("ordinary","school"):
            answer = exchange(clean_query(name,QTYPE.A),self.dns)
            if answer.header.rcode!=RCODE.NOERROR or not any(
                    rr.rtype==QTYPE.A and str(rr.rdata)=="127.0.0.1" for rr in answer.rr):
                return "dns_unavailable",None
        if self.state()!=state:
            return "policy_changed",None
        body = clean_query("ordinary.test",QTYPE.A).pack() if route=="doh" else None
        port,context = self.endpoint
        # Fixture server address is fixed; certificate checks remain enabled.
        connection = http.client.HTTPSConnection("127.0.0.1",port,context=context,timeout=3)
        try:
            connection.request(method,path,body,{"Content-Type":"application/dns-message"} if body else {})
            response = connection.getresponse()
            return "connected",(response.status,response.read(4096))
        finally:
            connection.close()
