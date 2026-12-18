"""Opt-in Lab request operations on the same SID/session and trusted PID pipe."""
from agent.service.block_notices import notice_dispatch, valid_notice
from agent.service.ipc import ReportPipe,ReportPipeClient,report_request
from agent.sync.request_source import INPUT_FIELDS, UNAVAILABLE, SUBMIT_UNAVAILABLE, retry_id
from shared.commands import timestamp, valid_command_id
from shared.policy import valid_domain
from shared.requests import valid_subject, valid_page


def request_dispatch(message,actual,expected,provider):
    if actual!=expected or not isinstance(message,dict):
        return UNAVAILABLE.copy()
    if message=={"operation":"requests_read"}:
        return provider.read()
    if set(message)=={"operation","page"} and message["operation"]=="requests_read" and valid_page(message["page"]):
        return provider.read(message["page"])
    if set(message)=={"operation","request"} and message["operation"]=="request_submit":
        value=message["request"]
        if isinstance(value,dict) and (set(value)==INPUT_FIELDS or retry_id(value)):
            return provider.submit(value)
    return UNAVAILABLE.copy()


class RequestReportPipe(ReportPipe):
    def __init__(self,name,user_sid,session,read_report,requests):
        super().__init__(name,user_sid,session,read_report)
        self.requests=requests
        self.read_block_notice=lambda:None

    def dispatch(self,message,actual):
        if isinstance(message,dict) and message.get("operation")=="block_notice":
            return notice_dispatch(message,actual,self.expected,self.read_block_notice)
        if isinstance(message,dict) and message.get("operation")=="report":
            return report_request(message,actual,self.expected,self.read_report)
        return request_dispatch(message,actual,self.expected,self.requests)


def valid_retry(value):
    if not isinstance(value, dict) or set(value) != INPUT_FIELDS:
        return False
    subject = value["subject"]
    domains = (subject,) if valid_domain(subject) and subject.count(".") == 1 else ()
    # The UI knows the syntax only. Core verifies the actual Lab allowlist and device.
    return (valid_command_id(value["request_id"])
            and valid_subject(value["kind"], value["subject_type"], subject, domains))


class RequestPipeClient(ReportPipeClient):
    def read_notice(self):
        value=self.exchange({"operation":"block_notice"})
        if isinstance(value,dict) and set(value)=={"notice"} and valid_notice(value["notice"]):
            return value
        return {"notice":None}

    def list(self,page=1):
        if not valid_page(page):
            return UNAVAILABLE.copy()
        message={"operation":"requests_read"}
        if page != 1:
            message["page"]=page
        value=self.exchange(message)
        if isinstance(value, dict):
            if set(value) == set(UNAVAILABLE):
                return value
            if (set(value) in (set(UNAVAILABLE) | {"retry"}, set(UNAVAILABLE) | {"retry","page","truncated"},
                               set(UNAVAILABLE) | {"page","truncated"}) and value["status"] == "online"
                    and timestamp(value["last_success"]) and isinstance(value["requests"], list)
                    and valid_page(value.get("page",1)) and value.get("page",1)==page
                    and type(value.get("truncated",False)) is bool
                    and (value.get("retry") is None or valid_retry(value["retry"]))):
                return value
        return UNAVAILABLE.copy()

    def submit(self,data):
        value=self.exchange({"operation":"request_submit","request":data})
        return value if isinstance(value,dict) and set(value)==set(SUBMIT_UNAVAILABLE) else SUBMIT_UNAVAILABLE.copy()
