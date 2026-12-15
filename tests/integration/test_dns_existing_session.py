"""Actual HTTPS keep-alive with a cooperative owned connection and negative control."""
import http.client

from fastapi import FastAPI, Response

from agent.policy.domain_rules import DomainState
from tools.dns_lab.session import OwnedHttpsSession
from tools.lab_tls import generate
from tls_fixture import tls_endpoint
from dns_fixture import dns_lab
from test_dns_network import web_fixture


def test_owned_connections_reconcile_without_interfering_with_other_connections(tmp_path):
    calls = []
    with dns_lab() as (dns,proxy,resolver,state):
        with tls_endpoint(web_fixture(calls),generate(tmp_path/"session-certs")) as endpoint:
            ordinary = OwnedHttpsSession(endpoint,dns,lambda:state[0],"ordinary",synthetic=True)
            school = OwnedHttpsSession(endpoint,dns,lambda:state[0],"school",synthetic=True)
            raw = http.client.HTTPSConnection("127.0.0.1",endpoint[0],context=endpoint[1],timeout=3)
            try:
                assert ordinary.request()[0]=="connected" and school.request()[0]=="connected"
                first = ordinary.connection.sock
                assert first is not None
                assert ordinary.request()[0]=="connected" and ordinary.connection.sock is first
                raw.request("GET","/ordinary")
                assert raw.getresponse().read()==b"ordinary Lab resource"
                raw_socket = raw.sock
                state[0]=DomainState(2,"restricted",())
                assert ordinary.reconcile() is None and ordinary.connection is None
                assert first.fileno()==-1 and ordinary.request()[0]=="denied_policy"
                assert school.request()[0]=="connected"
                raw.request("GET","/ordinary")
                assert raw.getresponse().read()==b"ordinary Lab resource" and raw.sock is raw_socket
                state[0]=DomainState(3,"allowed",())
                assert ordinary.request()[0]=="connected" and ordinary.connection.sock is not first
            finally:
                ordinary.close()
                school.close()
                raw.close()
    print("Owned TLS session closed on reconciliation; safety and independent connection remained",flush=True)


def test_owned_https_drops_response_if_lock_commits_during_request(tmp_path):
    state = [DomainState(1, "allowed", ())]
    app = FastAPI()

    @app.get("/ordinary")
    def ordinary():
        state[0] = DomainState(2, "restricted", ())
        return Response("synthetic in-flight response")

    with dns_lab(provider=lambda: state[0]) as (dns, proxy, resolver, _):
        with tls_endpoint(app, generate(tmp_path / "inflight")) as endpoint:
            owned = OwnedHttpsSession(endpoint, dns, lambda: state[0], "ordinary", synthetic=True)
            try:
                assert owned.request() == ("policy_changed", None), "RED: stale HTTPS response delivered"
                assert owned.connection is None
                assert owned.request() == ("denied_policy", None)
            finally:
                owned.close()
