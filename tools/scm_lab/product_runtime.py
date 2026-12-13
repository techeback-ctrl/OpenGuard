"""Dedicated synthetic-only SCM bootstrap; no preissued device token in config."""
import ssl

from agent.service.ipc import service_pipe
from agent.service.product import ProductRuntime
from agent.storage.acl import verify_private
from shared.pinned_https import PinnedHTTPS
from shared.transport_policy import trusted_pins
from tools.scm_lab.quota_runtime import SIGNING_FIXTURE


def validate_product_network(value):
    if (not isinstance(value,dict) or set(value) not in ({"port","pin"},{"port","pin","dns_lab_port"})
            or type(value["port"]) is not int or not 1<=value["port"]<=65535):
        raise ValueError("explicit synthetic enrollment origin required")
    raw = value["pin"]
    try:
        pins = trusted_pins(tuple(raw) if type(raw) is list else raw)
    except ssl.SSLCertVerificationError:
        raise ValueError("invalid trusted Lab certificate configuration") from None
    if "dns_lab_port" in value and (type(value["dns_lab_port"]) is not int
            or not 1024<=value["dns_lab_port"]<=65535):
        raise ValueError("invalid synthetic DNS upstream")
    return {**value, "pin":pins}


def product_runtime(root,state,config):
    network=validate_product_network(config["network"])
    cafile=root/"ca.pem"
    verify_private(cafile,config["owner"])
    transport=PinnedHTTPS(f"https://localhost:{network['port']}",cafile,network["pin"])
    pipe=service_pipe(config["name"])
    upstream=("127.0.0.1",network["dns_lab_port"]) if "dns_lab_port" in network else None
    core = ProductRuntime(state/"product",transport,pipe,(config["sid"],config["session"]),
                          SIGNING_FIXTURE,("school.test",),dns_upstream=upstream,
                          initialize=not config["require_existing"],synthetic=True)
    if config["require_existing"] and core.credentials.scope() and not (core.root/"runtime").is_dir():
        raise ValueError("paired runtime missing on Service restart")
    return core
