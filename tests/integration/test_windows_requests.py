"""Actual Windows pipe, pinned HTTPS and request state; explicit synthetic Lab."""
import os
import sys
import uuid
from types import SimpleNamespace

import pytest

from agent.service.ipc import caller
from agent.service.request_ipc import RequestReportPipe,RequestPipeClient
from agent.sync.request_source import ChildRequestSource,UNAVAILABLE
from test_requests import lab,device,decide,DOMAINS
from test_enrollment import lab as base_lab,endpoint
from test_offline_sync import wire
from test_windows_native import running_pipe,name,dedicated_process_owner

pytestmark=pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1",
                              reason="explicit Windows synthetic Lab only")


def test_native_request_pipe_scope_and_response(lab,endpoint,device,tmp_path):
    scope=SimpleNamespace(device=device["device_id"],child=device["child_id"],domains=DOMAINS)
    source=ChildRequestSource(wire(endpoint,tmp_path),lambda:device["access_token"],scope)
    pipe=name()
    data={"request_id":str(uuid.uuid4()),"kind":"extra_time","subject_type":None,"subject":None}
    with running_pipe(RequestReportPipe(pipe,*caller(),lambda _:None,source)):
        assert RequestPipeClient(pipe,os.getpid()+1000).list()==UNAVAILABLE
        client=RequestPipeClient(pipe,os.getpid())
        assert client.submit(data)["status"]=="accepted"
        assert client.submit(data)["status"]=="accepted"
        assert client.list()["requests"][0]["status"]=="pending"
        assert decide(lab,endpoint,data["request_id"],"deny")[0]==200
        assert client.list()["requests"][0]["status"]=="denied"
        assert device["access_token"] not in str(client.list())
