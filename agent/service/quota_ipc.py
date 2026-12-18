"""Only minimal Lab observations and quota status over a separate authenticated pipe."""
from agent.service.block_notices import valid_notice
from agent.service.ipc import ReportPipe,ReportPipeClient
from agent.time.quota import safe_stop


def quota_request(request,actual,expected,observe):
    if actual!=expected or not isinstance(request,dict):
        return safe_stop("ipc_unavailable")
    if set(request)!={"operation","sample"} or request["operation"]!="quota_observe":
        return safe_stop("ipc_unavailable")
    return observe(request["sample"])


class QuotaPipe(ReportPipe):
    def __init__(self,name,user_sid,session,observe):
        super().__init__(name,user_sid,session,lambda _:None)
        self.observe = observe

    def dispatch(self,request,actual):
        return quota_request(request,actual,self.expected,self.observe)


class QuotaPipeClient(ReportPipeClient):
    def read_notice(self):
        value=self.exchange({"operation":"block_notice"})
        if isinstance(value,dict) and set(value)=={"notice"} and valid_notice(value["notice"]):
            return value
        return {"notice":None}

    def observe(self,sample):
        value = self.exchange({"operation":"quota_observe","sample":sample})
        return value if valid_view(value) else safe_stop("ipc_unavailable")


def valid_view(value):
    if not isinstance(value,dict) or set(value)!=set(safe_stop("ipc_unavailable")):
        return False
    if value["mode"] not in ("allowed","grace","restricted","exempt","safe_stop"):
        return False
    if any(type(value[k]) is not bool for k in ("restricted","collection","clock_anomaly")):
        return False
    for field in ("remaining_sec","used_sec","warning_sec","valid_until_us"):
        v = value[field]
        if v is not None and (type(v) is not int or v<0):
            return False
    return (type(value["grace_sec"]) is int and 0<=value["grace_sec"]<=60
            and value["warning_sec"] in (None,60,300,600)
            and isinstance(value["reason"],str) and len(value["reason"])<=64)
