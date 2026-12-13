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


def test_retry_requires_only_a_canonical_uuid_and_verified_peer():
    import uuid
    from unittest.mock import Mock

    source, identity = Mock(), ("S-1-5-21-100", 7)
    value = {"request_id": str(uuid.uuid4())}
    message = {"operation": "request_submit", "request": value}
    assert request_dispatch(message, (identity[0], 9), identity, source) == UNAVAILABLE
    for invalid in ({"request_id": True}, {"request_id": "bad"}, {**value, "device_id": "foreign"},
                    {**value, "subject": "other.exe"}):
        assert request_dispatch({**message, "request": invalid}, identity, identity, source) == UNAVAILABLE
    source.submit.assert_not_called()
    assert request_dispatch(message, identity, identity, source) == source.submit.return_value
    source.submit.assert_called_once_with(value)


def test_only_online_scoped_retry_shapes_can_reach_the_request_form():
    import uuid
    from agent.service.request_ipc import RequestPipeClient

    client = RequestPipeClient("ogk-report-fixture", 1)
    retry = {"request_id": str(uuid.uuid4()), "kind": "mistaken_block",
             "subject_type": "domain", "subject": "game.test"}
    sample = {"status": "online", "requests": [], "last_success": 42, "retry": retry}
    client.exchange = lambda _: sample.copy()
    assert client.list() == sample
    for change in ({"retry": {**retry, "notes": "x"}}, {"retry": {**retry, "subject": "a.game.test"}},
                   {"retry": {**retry, "subject": "https://game.test"}}, {"retry": {"subject": "game.test"}},
                   {"last_success": True}, {"status": "unavailable"}, {"credential": "foreign"}):
        client.exchange = lambda _: {**sample, **change}
        assert client.list() == UNAVAILABLE
