"""Audit is read-only, with exact SID/session and bounded operation."""
from agent.service.audit_ipc import audit_dispatch
from agent.sync.audit_source import UNAVAILABLE
from agent.tray.audit import audit_text


def test_audit_pipe_scope_and_allowlist():
    class Provider:
        def __init__(self):
            self.calls=[]
        def read(self,page):
            self.calls.append(page)
            return UNAVAILABLE.copy()
    source=Provider()
    identity=("S-1-5-21-100",7)
    good={"operation":"audit","page":1}
    for message,actual in ((good,(identity[0],8)),({**good,"child_id":"foreign"},identity),
                           ({**good,"page":True},identity),({**good,"page":10001},identity),
                           ({"operation":"audit_delete","page":1},identity)):
        assert audit_dispatch(message,actual,identity,source)==UNAVAILABLE
    assert source.calls==[]
    assert audit_dispatch(good,identity,identity,source)==UNAVAILABLE and source.calls==[1]
    assert "Không hiển thị" in audit_text(UNAVAILABLE)
