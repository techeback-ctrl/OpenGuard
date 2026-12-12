"""Parent command dashboard backed by existing durable queue and pinned WSS."""
import json
from contextlib import closing

from test_dashboard_policy import lab
from test_enrollment import lab as base_lab,endpoint,enrolled,SESSION
from test_commands import make_client,payload,submit
from test_report_ui import read_page,child_session,CHILD_SESSION
from server.db import connect


def route(device):
    return "/parent/devices/"+device["device_id"]+"/commands"


def history(endpoint,device,session=SESSION):
    code,_,body = read_page(endpoint,route(device),session)
    return code,json.loads(body)


def test_command_dashboard_queue_ack_and_idempotency(lab,endpoint,tmp_path):
    device = enrolled(lab,endpoint)
    assert history(endpoint,device)[1]["commands"]==[]
    page = read_page(endpoint,"/ui"+route(device))
    assert page[0]==200 and 'id="command-form"' in page[2]
    assert route(device) in read_page(endpoint,"/ui/parent")[2]
    client,journal = make_client(device,endpoint,tmp_path)
    with client.session(device["access_token"]) as channel:
        for kind in ("lock","unlock","add15"):
            data = payload(device,kind)
            assert submit(lab,endpoint,data)[0]==202
            assert submit(lab,endpoint,data)[0]==200
            queued = history(endpoint,device)[1]["commands"][0]
            assert queued["status"]=="queued" and queued["command_id"]==data["command_id"]
            receipt = channel.receive(eligible=True,timeout=5)
            assert receipt["status"]=="applied"
            channel.ack(receipt)
            current = history(endpoint,device)[1]["commands"][0]
            assert current["status"]=="applied" and current["receipt"]==receipt
            assert current["mode"]=="synthetic"
    assert journal.state()["bonus_sec"]==900
    assert len(history(endpoint,device)[1]["commands"])==3


def test_command_dashboard_denies_outside_scope(lab,endpoint):
    device = enrolled(lab,endpoint)
    child_session(lab,device)
    for session in ("unknown","admin-session",CHILD_SESSION):
        assert history(endpoint,device,session)[0]==403
        assert read_page(endpoint,"/ui"+route(device),session)[0]==403
    assert read_page(endpoint,"/ui/parent/devices/foreign/commands")[0]==403
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device SET status='revoked' WHERE device_id=?",(device["device_id"],))
    assert history(endpoint,device)[0]==403
