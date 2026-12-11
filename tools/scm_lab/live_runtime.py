"""Loopback-only real pinned transport under the disposable LocalSystem host."""
import json
import re
import ssl
from pathlib import Path

from agent.service.runtime import ServiceRuntime
from tools.scm_lab.quota_runtime import build_quota
from agent.storage.acl import SYSTEM, verify_private
from agent.storage.keys import load_key
from agent.sync.event_sync import EventSync
from agent.sync.outbox import Outbox
from shared.pinned_https import PinnedHTTPS
from shared.pinned_wss import open_pinned_wss
from shared.policy import valid_id

FIELDS = {"port","pin","token","device_id","child_id","policy_version"}


def validate_network(value):
    if (not isinstance(value,dict) or set(value) not in (FIELDS,FIELDS|{"quota_lab"},FIELDS|{"quota_lab","dns_lab_port"})
            or type(value["port"]) is not int or not 1<=value["port"]<=65535
            or not isinstance(value["pin"],str) or not re.fullmatch(r"[a-f0-9]{64}",value["pin"])
            or not isinstance(value["token"],str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,256}",value["token"])
            or not valid_id(value["device_id"]) or not valid_id(value["child_id"])
            or type(value["policy_version"]) is not int or value["policy_version"]<0):
        raise ValueError("invalid synthetic loopback network scope")
    if "quota_lab" in value and value["quota_lab"] is not True:
        raise ValueError("invalid explicit quota Lab opt-in")
    if "dns_lab_port" in value and (value.get("quota_lab") is not True
            or type(value["dns_lab_port"]) is not int or not 1024<=value["dns_lab_port"]<=65535):
        raise ValueError("invalid DNS Lab upstream")
    return value


def probe(network,cafile):
    origin = f"https://localhost:{network['port']}"
    uri = f"wss://localhost:{network['port']}/commands"
    token,pin = network["token"],network["pin"]
    # A valid TLS certificate but wrong exact pin must fail before HTTP/WSS.
    bad = "0"*64 if pin!="0"*64 else "1"*64
    try:
        PinnedHTTPS(origin,cafile,bad).request("/events/state",token)
    except ssl.SSLError:
        pass
    else:
        raise RuntimeError("HTTPS pin negative control failed")
    try:
        with open_pinned_wss(uri,cafile,bad,token):
            raise RuntimeError("WSS pin negative control failed")
    except ssl.SSLError:
        pass
    with open_pinned_wss(uri,cafile,pin,token) as ws:
        value = json.loads(ws.recv(timeout=5))
        if value!={"type":"policy_version","version":network["policy_version"]}:
            raise ValueError("unexpected authenticated WSS response")
    return PinnedHTTPS(origin,cafile,pin)


def build_dns(root,network,quota):
    if "dns_lab_port" not in network:
        return None
    from agent.dns.service import DnsService

    def publish(endpoint):
        # Fixture directory is writable by SYSTEM/runner only. No secrets.
        path = root.parent/"dns-endpoint.json"
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(list(endpoint)),encoding="utf-8")
        temporary.replace(path)

    return DnsService(("127.0.0.1",network["dns_lab_port"]),quota.domain_state,
                      synthetic=True,on_ready=publish)


def live_runtime(root,state,config):
    network = validate_network(config["network"])
    cafile = root/"ca.pem"
    verify_private(cafile,config["owner"])
    transport = probe(network,cafile)
    key = load_key(state,"activity",initialize=not config["require_existing"])
    outbox = Outbox(state/"outbox.db",network["device_id"],network["child_id"],key,
                    ("school.test",),synthetic=True)
    quota = build_quota(state,network,transport,config["session"],not config["require_existing"]) if network.get("quota_lab") else None
    return ServiceRuntime(EventSync(transport,outbox),transport,lambda:network["token"],
                          "ogk-report-"+config["name"].split("-")[-1],
                          config["sid"],config["session"],0.1,quota=quota,dns=build_dns(root,network,quota))
