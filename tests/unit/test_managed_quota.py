"""Credential failure releases the managed visible scope, without new accounting."""
from agent.time.managed_quota import ManagedQuota


def test_missing_credential_invalidates_and_never_networks():
    class Stop:
        count=0
        def is_set(self):
            return self.count>=3
        def wait(self,_):
            self.count+=1
    class Runtime:
        def __init__(self):
            self.calls=[]
        def invalidate(self,reason):
            self.calls.append(reason)
    class Fixture:
        def __init__(self):
            self.runtime=Runtime()
            self.cleared=[]
            self.networked=[]
        def clear(self,reason):
            self.cleared.append(reason)
        def network(self,token):
            self.networked.append(token)
    fixture=Fixture()
    credentials=iter([None,None,"new-token"])
    ManagedQuota.sync(fixture,Stop(),lambda:next(credentials))
    assert fixture.runtime.calls==["credential_unavailable"]
    assert fixture.cleared==["credential_unavailable"]*2
    assert fixture.networked==["new-token"]
