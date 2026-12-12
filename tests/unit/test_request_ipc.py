"""No request write before exact SID/session and operation allowlist."""
from agent.service.request_ipc import request_dispatch
from agent.sync.request_source import UNAVAILABLE


def test_request_dispatch_scope_and_allowlist():
    class Source:
        def __init__(self):
            self.calls=[]
        def read(self):
            self.calls.append("read")
            return {"status":"online","requests":[],"last_success":1}
        def submit(self,value):
            self.calls.append(value)
            return {"status":"accepted","request":None}

    source=Source()
    identity=("S-1-5-21-100",7)
    data={"request_id":"synthetic","kind":"extra_time","subject_type":None,"subject":None}
    message={"operation":"request_submit","request":data}
    assert request_dispatch(message,("S-1-5-21-100",8),identity,source)==UNAVAILABLE
    assert request_dispatch({"operation":"unlock"},identity,identity,source)==UNAVAILABLE
    assert request_dispatch({**message,"device_id":"foreign"},identity,identity,source)==UNAVAILABLE
    assert request_dispatch({"operation":"request_submit","request":{**data,"token":"forbidden"}},identity,identity,source)==UNAVAILABLE
    assert source.calls==[]
    assert request_dispatch({"operation":"requests_read"},identity,identity,source)["status"]=="online"
    assert request_dispatch(message,identity,identity,source)["status"]=="accepted"
    assert source.calls==["read",data]
