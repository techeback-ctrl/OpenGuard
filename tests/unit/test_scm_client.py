"""SCM lookup is fresh on each report; a restart race never shows old data."""
import pytest

from agent.service.ipc import UNAVAILABLE
from agent.tray.scm_client import ScmReportClient

NAME = "OpenGuardKidsLab-"+"a"*32
PIPE = "ogk-report-"+"a"*32


def test_reconnect_and_restart_race():
    pids = iter([10,11,11,11,None])
    calls = []

    class Pipe:
        def __init__(self,name,pid):
            calls.append((name,pid))

        def read(self,period):
            return {**UNAVAILABLE,"status":"online"}

    client = ScmReportClient(NAME,PIPE,lookup=lambda _:next(pids),client=Pipe)
    assert client.read("day")==UNAVAILABLE
    assert client.read("week")["status"]=="online"
    assert client.read("day")==UNAVAILABLE
    assert calls==[(PIPE,10),(PIPE,11)]


@pytest.mark.parametrize("name,pipe",[("OtherService",PIPE),(NAME,"ogk-report-other")])
def test_reject_unconfigured_service(name,pipe):
    with pytest.raises(ValueError):
        ScmReportClient(name,pipe)
