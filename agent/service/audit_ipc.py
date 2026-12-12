"""Read-only audit on the existing SID/session and server-PID protected pipe."""
from agent.service.request_ipc import RequestReportPipe,RequestPipeClient
from agent.sync.audit_source import UNAVAILABLE
from shared.audit import valid_page


def audit_dispatch(message,actual,expected,provider):
    if (actual!=expected or not isinstance(message,dict)
            or set(message)!={"operation","page"} or message["operation"]!="audit"
            or not valid_page(message["page"])):
        return UNAVAILABLE.copy()
    return provider.read(message["page"])


class AuditReportPipe(RequestReportPipe):
    def __init__(self,name,user_sid,session,read_report,requests,audit):
        super().__init__(name,user_sid,session,read_report,requests)
        self.audit=audit

    def dispatch(self,message,actual):
        if isinstance(message,dict) and message.get("operation")=="audit":
            return audit_dispatch(message,actual,self.expected,self.audit)
        return super().dispatch(message,actual)


class AuditPipeClient(RequestPipeClient):
    def read_audit(self,page):
        if not valid_page(page):
            return UNAVAILABLE.copy()
        value=self.exchange({"operation":"audit","page":page})
        if not isinstance(value,dict) or set(value)!=set(UNAVAILABLE):
            return UNAVAILABLE.copy()
        return value
