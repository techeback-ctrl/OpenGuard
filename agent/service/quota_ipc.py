"""Only minimal Lab observations and quota status over a separate authenticated pipe."""
from agent.service.block_notices import valid_notice
from agent.service.ipc import ReportPipe,ReportPipeClient
from agent.time.quota import safe_stop
from agent.policy.app_rules import AppDecision, AppIdentity, LIMIT_REASONS
from agent.policy.desktop_apps import selectable


def app_status(request, decide):
    if decide is not None and selectable(request.get("name")):
        try:
            if set(request) == {"operation", "name"}:
                result = decide(request["name"])
                if result == AppDecision("candidate", "app_rule"):
                    return {"app_status": "candidate"}
                if result.mode == "allow":
                    return {"app_status": "allow"}
            elif set(request) == {"operation", "name", "sha256"}:
                app = AppIdentity(request["name"], request["sha256"], "ordinary")
                result = decide(app)
                if result == AppDecision("block", "app_rule"):
                    return {"app_status": "block"}
                if result.mode == "block" and result.reason in LIMIT_REASONS:
                    return {"app_status": result.reason}
                if result.mode == "allow":
                    return {"app_status": "allow"}
        except (ValueError, OSError):
            pass
    return {"app_status": "safe_stop"}


def quota_request(request,actual,expected,observe,decide=None):
    if actual!=expected or not isinstance(request,dict):
        return safe_stop("ipc_unavailable")
    if request.get("operation") == "app_status":
        return app_status(request, decide)
    if observe is None or set(request)!={"operation","sample"} or request["operation"]!="quota_observe":
        return safe_stop("ipc_unavailable")
    return observe(request["sample"])


def valid_schedule(bits):
    return isinstance(bits, str) and len(bits) == 336 and not set(bits) - {"0", "1"}


class QuotaPipe(ReportPipe):
    def __init__(self,name,user_sid,session,observe,decide=None,*,schedule=None):
        super().__init__(name,user_sid,session,lambda _:None)
        self.observe = observe
        self.decide = decide
        self.schedule = schedule

    def dispatch(self,request,actual):
        if actual == self.expected and request == {"operation": "child_schedule"} and self.schedule:
            try:
                bits = self.schedule()
            except Exception:
                # Reading the optional calendar must not stop the quota pipe worker.
                return {"schedule": None}
            return {"schedule": bits if valid_schedule(bits) else None}
        return quota_request(request,actual,self.expected,self.observe,self.decide)


class QuotaPipeClient(ReportPipeClient):
    def read_schedule(self):
        value = self.exchange({"operation": "child_schedule"})
        if isinstance(value, dict) and set(value) == {"schedule"} and valid_schedule(value["schedule"]):
            return value["schedule"]
        return None

    def app_status(self, app):
        probe = isinstance(app, str)
        fields = dict(name=app) if probe else dict(name=app.name, sha256=app.sha256)
        reply = self.exchange(dict(operation="app_status", **fields))
        expected = ("candidate", "allow") if probe else ("block", "allow", *LIMIT_REASONS)
        if isinstance(reply, dict) and set(reply) == {"app_status"} and reply["app_status"] in expected:
            return reply["app_status"]
        return "safe_stop"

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
