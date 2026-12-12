"""Owned synthetic foreground and DNS sources through durable HTTPS sync."""
import sqlite3
from contextlib import closing

from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox
from agent.policy.app_rules import AppIdentity
from agent.policy.domain_rules import DomainState
from agent.dns.proxy import DnsProxy
from agent.dns.listener import listening
from server.db import connect
from server.events import Events
from shared.events import RETENTION_US
from test_enrollment import lab as base_lab,endpoint,SESSION
from test_requests import lab,device,DOMAINS
from test_dashboard_policy import view
from test_offline_sync import wire
from test_report_ui import read_page,CHILD_SESSION
from dns_fixture import Resolver
from dnslib import DNSRecord,RCODE


def make_source(lab,endpoint,device,tmp_path):
    from agent.sync.activity import ActivityProducer
    ticks=[0.]
    box=Outbox(tmp_path/"source.db",device["device_id"],device["child_id"],b"o"*32,DOMAINS,
               synthetic=True,clock=lambda:ticks[0])
    sync=EventSync(wire(endpoint,tmp_path),box)
    assert sync.tick(device["access_token"])=="empty"
    policy=view(endpoint,device)[1]["policy"]["policy_id"]
    return ActivityProducer(box,clock=lambda:ticks[0]),box,sync,policy,ticks


def test_owned_foreground_dns_and_report_parity(lab,endpoint,device,tmp_path):
    import json
    source,box,sync,policy,ticks=make_source(lab,endpoint,device,tmp_path)
    identity=AppIdentity("notepad.exe","b"*64,"ordinary")
    for i in range(11):
        ticks[0]=i/5
        source.foreground(policy,identity,True)
    source.foreground(policy,None,False)
    source.quota(policy,{"collection":True,"warning_sec":60,"restricted":False})
    source.quota(policy,{"collection":True,"warning_sec":60,"restricted":False})
    source.quota(policy,{"collection":True,"warning_sec":None,"restricted":True})
    source.blocked_app(policy,AppIdentity("game.exe","a"*64,"ordinary"))
    state=DomainState(1,"allowed",(("game.test",False,"block"),))
    with listening(Resolver().handle) as upstream:
        proxy=DnsProxy(upstream,lambda:state,synthetic=True)
        observer=lambda name,blocked,snapshot:source.dns(policy,name,blocked) if snapshot==state else None
        for name,expected in (("school.test",RCODE.NOERROR),("game.test",RCODE.REFUSED)):
            query=DNSRecord.question(name).pack()
            assert DNSRecord.parse(proxy.handle(query,activity=observer)).header.rcode==expected
        proxy.handle(DNSRecord.question("private.school.test").pack(),activity=observer)
        proxy.handle(DNSRecord.question("school.test").pack()) # no proven scope, no event
    assert box.count()==7
    pending=box.prepare()
    assert all(len(event)==7 for event in pending["events"])
    assert all(event["duration_sec"] is None for event in pending["events"] if event["type"]!="app_stop")
    assert "private.school.test" not in str(pending)
    # A server clock in the future of the synthetic observation is required.
    # Reanchor only using the actual server fixture time, not client wall time.
    state=sync.transport.request("/events/state",device["access_token"])
    import time
    delay=max(0,(pending["events"][-1]["ts"]-state["server_time_utc"])/1e6)
    if delay:
        time.sleep(delay+.05)
    ticks[0]=2.
    assert sync.tick(device["access_token"])=="accepted"
    assert box.count()==0
    for period in ("day","week"):
        child=json.loads(read_page(endpoint,"/child/reports/"+period,CHILD_SESSION)[2])
        parent=json.loads(read_page(endpoint,"/children/"+device["child_id"]+"/reports/"+period,SESSION)[2])
        for key,expected in (("app_duration_sec",2),("domain_query_count",1),("blocked_app_count",1),("blocked_domain_count",1)):
            assert child[key]==parent[key]==expected
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM activity_event").fetchone()==(7,)


def test_open_interval_discarded_across_deletion_and_visibility_loss(lab,endpoint,device,tmp_path):
    source,box,sync,policy,ticks=make_source(lab,endpoint,device,tmp_path)
    identity=AppIdentity("notepad.exe","b"*64,"ordinary")
    source.foreground(policy,identity,True)
    assert box.count()==1
    state=sync.transport.request("/events/state",device["access_token"])
    cutoff=state["server_time_utc"]
    box.reconcile({**state,"current_generation":1,"deleted_through":cutoff})
    ticks[0]=.2
    source.foreground(policy,None,False)
    assert box.count()==0
    source.foreground(policy,AppIdentity("school.exe","c"*64,"school"),True)
    source.dns(policy,"https://school.test/private",False)
    assert box.count()==0
