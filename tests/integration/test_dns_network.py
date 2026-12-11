"""Live WSS, authenticated quota, DNS proxy and cooperative HTTPS Lab routes."""
import time

from dnslib import DNSRecord,QTYPE,RCODE,RR,A
from fastapi import FastAPI,Request,Response

from agent.time.native_runtime import NativeQuota
from shared.commands import local_day
from tools.dns_lab.network import ManagedLabClient
from tools.lab_tls import generate
from tls_fixture import tls_endpoint
from dns_fixture import dns_lab,ask
from test_enrollment import lab as base_lab,endpoint
from test_quota_live import lab,compose,execute,ACTIVE


def provider(native,visible):
    def state():
        # Synthetic fixture observations, never real browsing or child data.
        native.observe({"visible":visible[0],"locked":False,"foreground":False,
                        "idle_sec":300,"sampled_ns":time.monotonic_ns()})
        native.tick()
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
        return Response(response.pack(),media_type="application/dns-message")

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
