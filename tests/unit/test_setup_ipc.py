"""Pairing/status protocol cannot grant arbitrary operations or leak tokens."""
from agent.service.setup_ipc import UNAVAILABLE,setup_dispatch


def test_scope_and_no_secret_response():
    class Provider:
        def __init__(self):
            self.calls=[]
        def status(self):
            self.calls.append("status")
            return UNAVAILABLE.copy()
        def pair(self,code,consent):
            self.calls.append((code,consent))
            return {**UNAVAILABLE,"refresh_token":"secret"}

    provider=Provider()
    identity=("S-1-5-21-100",7)
    request={"operation":"pair","code":"ABCDEFGH","consent":True}
    assert setup_dispatch(request,(identity[0],8),identity,provider)==UNAVAILABLE
    assert setup_dispatch({**request,"consent":False},identity,identity,provider)==UNAVAILABLE
    assert setup_dispatch({"operation":"unlock"},identity,identity,provider)==UNAVAILABLE
    assert provider.calls==[]
    assert setup_dispatch(request,identity,identity,provider)==UNAVAILABLE
    assert provider.calls==[("ABCDEFGH",True)]
    assert setup_dispatch({"operation":"setup_status"},identity,identity,provider)==UNAVAILABLE
