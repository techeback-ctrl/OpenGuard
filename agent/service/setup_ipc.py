"""Enrollment/status pipe: trusted SID/session, no secrets in response."""
from agent.service.ipc import ReportPipe,ReportPipeClient
from shared.pairing import valid_pairing_code
from shared.commands import valid_command_id as valid_device_id

UNAVAILABLE={"state":"unavailable","paired":False,"device_id":None,
             "runtime":"unavailable","heartbeat":"offline","policy_version":None,
             "reason":"ipc_unavailable","dns_ready":False}
STATES=("unavailable","unpaired","paired","connected","offline","untrusted","reauthorize")
RUNTIMES=("waiting","starting","running","stopped","failed","unavailable")


def valid_binding(value):
    if value["paired"]:
        return value["state"] not in ("unavailable", "unpaired") and valid_device_id(value["device_id"])
    return (value["device_id"] is None and value["runtime"] not in ("running", "starting")
            and value["state"] in ("unavailable", "unpaired", "offline", "untrusted"))


def valid_status(value):
    return (isinstance(value,dict) and set(value)-{"dns_routed"}==set(UNAVAILABLE)
            and type(value.get("dns_routed",False)) is bool
            and (not value.get("dns_routed") or value["dns_ready"] is True)
            and value["state"] in STATES and value["runtime"] in RUNTIMES
            and type(value["paired"]) is bool and type(value["dns_ready"]) is bool
            and valid_binding(value)
            and value["heartbeat"] in ("online","offline","untrusted","unauthorized")
            and (value["policy_version"] is None or type(value["policy_version"]) is int and value["policy_version"]>=0)
            and isinstance(value["reason"],str) and len(value["reason"])<=64)


def valid_web_reply(value):
    if not isinstance(value, dict):
        return False
    if set(value) == {"quota", "recent"}:
        return all(type(flag) is bool for flag in value.values())
    from shared.request_domains import registrable_domain
    if set(value) == {"quota", "recent", "domains"}:
        sites = value["domains"]
        return (value["quota"] is True and value["recent"] is True
                and type(sites) is list and 1 <= len(sites) <= 3
                and all(isinstance(s, str) and s and registrable_domain(s) == s for s in sites)
                and len(set(sites)) == len(sites))
    item = value.get("notice")
    return (set(value) == {"notice"} and isinstance(item, dict)
            and set(item) == {"kind", "subject", "reason"} and item["kind"] == "domain"
            and item["reason"] in ("block_parent", "block_category")
            and isinstance(item["subject"], str) and registrable_domain(item["subject"]) == item["subject"])


def setup_dispatch(message,actual,expected,provider):
    if actual!=expected or not isinstance(message,dict):
        return UNAVAILABLE.copy()
    if message=={"operation":"setup_status"}:
        value=provider.status()
    elif message == {"operation": "web_notice"}:
        try:
            notice = provider.web_notice()
        except Exception:
            return UNAVAILABLE.copy()
        if valid_web_reply(notice):
            return notice
        return UNAVAILABLE.copy()
    elif set(message)=={"operation","code","consent"} and message["operation"]=="pair":
        if message["consent"] is not True or not valid_pairing_code(message["code"]):
            return UNAVAILABLE.copy()
        value=provider.pair(message["code"],True)
    else:
        return UNAVAILABLE.copy()
    return value if valid_status(value) else UNAVAILABLE.copy()


class SetupPipe(ReportPipe):
    def __init__(self,name,user_sid,session,provider):
        super().__init__(name,user_sid,session,lambda _:None)
        self.provider=provider

    def dispatch(self,message,actual):
        return setup_dispatch(message,actual,self.expected,self.provider)


class SetupClient(ReportPipeClient):
    def status(self):
        return self._view({"operation":"setup_status"})

    def pair(self,code,consent):
        return self._view({"operation":"pair","code":code,"consent":consent})

    def _view(self,data):
        value=self.exchange(data)
        return value if valid_status(value) else UNAVAILABLE.copy()
