"""Cooperative existing-connection control for two fixed HTTPS Lab resources."""
import http.client

from dnslib import QTYPE,RCODE
from agent.dns.wire import exchange,clean_query
from agent.policy.domain_rules import blocked,evaluate
from shared.domain_categories import load_catalog


class OwnedHttpsSession:
    def __init__(self,endpoint,dns,state,resource,*,synthetic=False):
        if synthetic is not True or resource not in ("ordinary","school"):
            raise ValueError("explicit owned HTTPS resource required")
        self.endpoint,self.dns,self.state = endpoint,dns,state
        self.resource,self.catalog = resource,load_catalog()
        self.connection = None

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def reconcile(self):
        name = self.resource+".test"
        state = self.state()
        if blocked(evaluate(name,state,self.catalog)):
            self.close()
            return None
        return state

    def request(self):
        state = self.reconcile()
        if state is None:
            return "denied_policy",None
        reply = exchange(clean_query(self.resource+".test",QTYPE.A),self.dns)
        if (reply.header.rcode!=RCODE.NOERROR or not any(
                r.rtype==QTYPE.A and str(r.rdata)=="127.0.0.1" for r in reply.rr)):
            self.close()
            return "dns_unavailable",None
        if self.state()!=state:
            self.close()
            return "policy_changed",None
        if self.connection is None:
            port,context = self.endpoint
            self.connection = http.client.HTTPSConnection("127.0.0.1",port,context=context,timeout=3)
        try:
            self.connection.request("GET","/"+self.resource)
            reply = self.connection.getresponse()
            payload = reply.status, reply.read(4096)
            if self.state()!=state:
                self.close()
                return "policy_changed",None
            return "connected",payload
        except OSError:
            self.close()
            raise
