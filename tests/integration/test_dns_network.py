"""Live WSS, authenticated quota, DNS proxy and cooperative HTTPS Lab routes."""
import time
import http.client
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

from dnslib import DNSRecord,QTYPE,RCODE,RR,A
from fastapi import FastAPI,Request,Response

from agent.time.native_runtime import NativeQuota
from agent.policy.domain_rules import DomainState
from agent.dns.wire import clean_query, frame, read_frame
from shared.commands import local_day
from tools.dns_lab.network import ManagedLabClient
from tools.lab_tls import generate, server_context
from tls_fixture import tls_endpoint
from dns_fixture import dns_lab,ask
from test_enrollment import lab as base_lab,endpoint
from test_quota_live import lab,compose,execute,ACTIVE


def provider(native,visible):
    def state():
        # Synthetic fixture observations, never real browsing or child data.
        native.observe({"visible":visible[0],"locked":False,"foreground":False,
                        "idle_sec":300,"sampled_ns":time.monotonic_ns()})
        return native.domain_state()
    return state


def web_fixture(calls):
    app = FastAPI()

    @app.get("/ordinary")
    def ordinary():
        calls.append("ordinary")
        return Response("ordinary Lab resource")

    @app.get("/school")
    def school():
        calls.append("school")
        return Response("school Lab resource")

    @app.post("/dns-query")
    async def doh(request: Request):
        calls.append("doh")
        data = await request.body()
        query = DNSRecord.parse(data)
        response = query.reply()
        response.add_answer(RR(query.q.qname,QTYPE.A,ttl=1,rdata=A("127.0.0.1")))
        return Response(bytes(response.pack()),media_type="application/dns-message")

    return app


def assert_locked(dns,client,calls):
    assert ask(dns,"ordinary.test").header.rcode==RCODE.REFUSED
    assert ask(dns,"school.test").header.rcode==RCODE.NOERROR
    count = len(calls)
    for route in ("ordinary","direct_ip","doh"):
        assert client.request(route)[0].startswith("denied")
    assert len(calls)==count
    assert client.request("school")[0]=="connected" and calls[-1]=="school"


def exercise(lab,endpoint,tokens,command,engine,native,dns,client,calls,visible):
    assert client.request("ordinary")[0]=="connected"
    assert client.request("doh")[0]=="denied_route"
    assert client.request("direct_ip")[0]=="denied_route"
    with command.session(tokens["access_token"]) as channel:
        execute(lab,endpoint,tokens,channel,engine,"lock")
        assert_locked(dns,client,calls)
        execute(lab,endpoint,tokens,channel,engine,"unlock")
        assert client.request("ordinary")[0]=="connected"
        assert ask(dns,"game-01.games.test").header.rcode==RCODE.REFUSED
        execute(lab,endpoint,tokens,channel,engine,"lock")
        visible[0]=False
        assert client.request("ordinary")[0]=="connected"
        # Negative controls: DNS-only restrictions cannot secure independent
        # HTTPS connections. Both endpoints are disposable loopback fixtures.
        result,payload = client.request("doh")
        assert result=="connected" and payload[0]==200
        assert DNSRecord.parse(payload[1]).rr[0].rtype==QTYPE.A
        assert client.request("direct_ip")[0]=="connected"
    print("DNS/WSS Lab: LOCK denied ordinary routes; NT6 remained; UNLOCK restored ordinary policy; safe stop released Lab restrictions",flush=True)


def test_live_dns_safe_lock_and_https_routes(lab,endpoint,tmp_path):
    tokens,command,engine,runtime = compose(lab,endpoint,tmp_path)
    assert runtime.step(tokens["access_token"],ACTIVE,local_day(lab[1].clock()))["mode"]=="allowed"
    native = NativeQuota(runtime,1,active=lambda _:True)
    visible,calls = [True],[]
    state = provider(native,visible)
    with dns_lab(provider=state) as (dns,proxy,resolver,_):
        with tls_endpoint(web_fixture(calls),generate(tmp_path/"web-certs")) as web:
            client = ManagedLabClient(web,dns,state,synthetic=True)
            exercise(lab,endpoint,tokens,command,engine,native,dns,client,calls,visible)
        assert all(name.endswith(".test") for name,*_ in resolver.received)


def test_dns_only_boundary_on_disposable_tls_endpoint(tmp_path):
    # A negative control, not an enforcement claim: a DNS refusal alone
    # cannot affect an independent already-addressed local TLS connection.
    calls = []
    with dns_lab(provider=lambda:DomainState(1,"restricted",())) as (dns,proxy,resolver,state):
        assert ask(dns,"ordinary.test").header.rcode==RCODE.REFUSED
        with tls_endpoint(web_fixture(calls),generate(tmp_path/"negative-certs")) as (port,context):
            connection = http.client.HTTPSConnection("127.0.0.1",port,context=context,timeout=3)
            try:
                connection.request("GET","/ordinary")
                response = connection.getresponse()
                assert response.status==200
                response.read()
                body = clean_query("ordinary.test",QTYPE.A).pack()
                connection.request("POST","/dns-query",body,{"Content-Type":"application/dns-message"})
                response = connection.getresponse()
                assert response.status==200
                assert DNSRecord.parse(response.read(4096)).rr[0].rtype==QTYPE.A
            finally:
                connection.close()
        assert calls==["ordinary","doh"] and not resolver.received
    print("DNS-only boundary verified: independent local TLS endpoints unaffected",flush=True)


@contextmanager
def owned_dot(root, received):
    """One fixed synthetic TLS resolver; never listens on a public address."""
    context = server_context(root)
    client = ssl.create_default_context(cafile=str(root / "ca.pem"))
    client.minimum_version = ssl.TLSVersion.TLSv1_2
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(5)

        def serve():
            connection, _ = listener.accept()
            with connection, context.wrap_socket(connection, server_side=True) as peer:
                query = DNSRecord.parse(read_frame(peer, time.monotonic() + 3))
                received.append(str(query.q.qname))
                answer = query.reply()
                answer.add_answer(RR(query.q.qname, QTYPE.A, ttl=1, rdata=A("127.0.0.1")))
                peer.sendall(frame(answer.pack()))

        with ThreadPoolExecutor(max_workers=1) as worker:
            future = worker.submit(serve)
            yield listener.getsockname()[1], client
            future.result(timeout=6)


def test_owned_dot_route_and_dns_only_boundary(tmp_path):
    route = [DomainState(1, "allowed", ())]
    received = []
    with dns_lab(provider=lambda: route[0]) as (dns, _, resolver, _):
        with owned_dot(generate(tmp_path / "dot-certs"), received) as dot:
            client = ManagedLabClient(None, dns, lambda: route[0],
                                      synthetic=True, dot_endpoint=dot)
            assert client.request("dot") == ("denied_route", None)
            route[0] = DomainState(2, "restricted", ())
            assert client.request("dot") == ("denied_policy", None)
            assert ask(dns, "ordinary.test").header.rcode == RCODE.REFUSED
            assert not resolver.received and not received
            # Independent, explicitly owned TLS traffic is NOT controlled
            # by DNS alone. This does not exercise any real external resolver.
            unmanaged = ManagedLabClient(None, dns, lambda: DomainState(0, "safe_stop", ()),
                                         synthetic=True, dot_endpoint=dot)
            result, data = unmanaged.request("dot")
            assert result == "connected"
            assert DNSRecord.parse(data).rr[0].rtype == QTYPE.A
        assert received == ["ordinary.test."]
    print("DoT Lab: owned route denied; DNS-only negative control remains reachable", flush=True)
