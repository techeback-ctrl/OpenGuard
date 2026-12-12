"""One explicit handoff operation, using existing SID/session and PID checks."""
from agent.service.audit_ipc import AuditReportPipe,AuditPipeClient
from shared.child_web import UNAVAILABLE,valid_view


def dispatch_web(message,actual,expected,source):
    if (actual!=expected or not isinstance(message,dict)
            or set(message)!={"operation","consent"} or message["operation"]!="child_web_ticket"
            or message["consent"] is not True):
        return UNAVAILABLE.copy()
    value=source.issue(True)
    return value if valid_view(value) else UNAVAILABLE.copy()


class ChildWebReportPipe(AuditReportPipe):
    def __init__(self,name,user_sid,session,read_report,requests,audit,web):
        super().__init__(name,user_sid,session,read_report,requests,audit)
        self.web=web

    def dispatch(self,message,actual):
        if isinstance(message,dict) and message.get("operation")=="child_web_ticket":
            return dispatch_web(message,actual,self.expected,self.web)
        return super().dispatch(message,actual)


class ChildWebPipeClient(AuditPipeClient):
    def issue_web(self,consent,current=None):
        if consent is not True:
            return UNAVAILABLE.copy()
        value=self.exchange({"operation":"child_web_ticket","consent":True},current=current)
        return value if valid_view(value) else UNAVAILABLE.copy()
