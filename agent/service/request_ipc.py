"""Opt-in Lab request operations on the same SID/session and trusted PID pipe."""
from agent.service.ipc import ReportPipe,ReportPipeClient,report_request
from agent.sync.request_source import INPUT_FIELDS,UNAVAILABLE,SUBMIT_UNAVAILABLE


def request_dispatch(message,actual,expected,provider):
    if actual!=expected or not isinstance(message,dict):
        return UNAVAILABLE.copy()
    if message=={"operation":"requests_read"}:
        return provider.read()
    if set(message)=={"operation","request"} and message["operation"]=="request_submit":
        value=message["request"]
        if isinstance(value,dict) and set(value)==INPUT_FIELDS:
            return provider.submit(value)
    return UNAVAILABLE.copy()


class RequestReportPipe(ReportPipe):
    def __init__(self,name,user_sid,session,read_report,requests):
        super().__init__(name,user_sid,session,read_report)
        self.requests=requests

    def dispatch(self,message,actual):
        if isinstance(message,dict) and message.get("operation")=="report":
            return report_request(message,actual,self.expected,self.read_report)
        return request_dispatch(message,actual,self.expected,self.requests)


class RequestPipeClient(ReportPipeClient):
    def list(self):
        value=self.exchange({"operation":"requests_read"})
        return value if isinstance(value,dict) and set(value)==set(UNAVAILABLE) else UNAVAILABLE.copy()

    def submit(self,data):
        value=self.exchange({"operation":"request_submit","request":data})
        return value if isinstance(value,dict) and set(value)==set(SUBMIT_UNAVAILABLE) else SUBMIT_UNAVAILABLE.copy()
