"""No arbitrary scope, access credential, or unauthorized handoff through IPC."""
from types import SimpleNamespace

from agent.service.child_web_ipc import dispatch_web
from agent.sync.child_web_source import ChildWebSource
from shared.child_web import UNAVAILABLE,valid_view


def test_ticket_scope_and_wire_allowlist():
    identity=("S-1-5-21-100",7)
    calls=[]
    class Transport:
        host,port="localhost",4443
        def request(self,route,token,data):
            calls.append((route,token,data))
            return {"ticket":"a"*43,"expires_in":120}
    source=ChildWebSource(Transport(),lambda:"core-only-token")
    message={"operation":"child_web_ticket","consent":True}
    assert dispatch_web(message,(identity[0],8),identity,source)==UNAVAILABLE
    assert dispatch_web({**message,"consent":1},identity,identity,source)==UNAVAILABLE
    assert dispatch_web({**message,"device_id":"foreign"},identity,identity,source)==UNAVAILABLE
    assert calls==[]
    model=dispatch_web(message,identity,identity,source)
    assert valid_view(model) and model["status"]=="online"
    assert calls==[("/auth/child/ticket","core-only-token",{"consent":True})]
    assert "core-only-token" not in str(model)
    assert not valid_view({**model,"login_url":"https://foreign.test/ui/child/login"})
    assert not valid_view({**model,"login_url":model["login_url"]+"?ticket=secret"})
    assert dispatch_web(message,identity,identity,SimpleNamespace(issue=lambda _:{"refresh_token":"secret"}))==UNAVAILABLE
