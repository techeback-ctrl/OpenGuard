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


def test_pending_request_survives_private_store_and_pipe_reopen(lab, endpoint, device, tmp_path):
    from unittest.mock import Mock
    from agent.storage.keys import load_key
    from agent.storage.acl import verify_private, current_sid
    from agent.sync.outbox import Outbox

    root, token = tmp_path/"private", device["access_token"]
    network = wire(endpoint, tmp_path)
    credentials = Mock(return_value=token)
    credentials.current.side_effect = lambda supplied: supplied == token
    data = {"request_id": str(uuid.uuid4()), "kind": "mistaken_block",
            "subject_type": "domain", "subject": "game.test"}
    for first in (True, False):
        key = load_key(root, "activity", initialize=first)
        box = Outbox(root/"outbox.db", device["device_id"], device["child_id"], key,
                     DOMAINS, synthetic=True, initialize=first)
        verify_private(box.path, current_sid())
        box.reconcile(network.request("/events/state", token))
        offline = Mock()
        offline.request.side_effect = ConnectionError("fixture link down")
        source = ChildRequestSource(offline if first else network, credentials, box, durable=True)
        pipe = name()
        with running_pipe(RequestReportPipe(pipe, *caller(), lambda _: None, source)):
            client = RequestPipeClient(pipe, os.getpid())
            if first:
                assert client.submit(data)["status"] == "uncertain"
                assert client.list() == UNAVAILABLE
            else:
                assert RequestPipeClient(pipe, os.getpid()+1000).list() == UNAVAILABLE
                assert client.list()["retry"] == data
                assert client.submit({"request_id": data["request_id"]})["status"] == "accepted"
                view = client.list()
                assert view["retry"] is None and len(view["requests"]) == 1
                assert view["requests"][0]["request_id"] == data["request_id"]
