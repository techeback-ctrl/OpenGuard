"""Authenticated parent duration choices through to durable device ACKs."""
from contextlib import closing
from urllib.parse import urlencode
import http.client

import pytest

from server.db import connect
from test_requests import (base_lab, lab, endpoint, device, create, payload, SESSION, make_client,
                           one, assert_effect, read_page)


def submit_duration(lab, endpoint, ident, minutes):
    port, ctx = endpoint
    fields = dict(decision="grant", confirmation="yes", expected_version="",
                  csrf=lab[1].csrf(SESSION), minutes=minutes)
    headers = {"Origin": f"https://localhost:{port}", "Cookie": "session="+SESSION,
               "Content-Type": "application/x-www-form-urlencoded"}
    with closing(http.client.HTTPSConnection("localhost", port, context=ctx, timeout=10)) as conn:
        conn.request("POST", f"/ui/parent/requests/{ident}/decision", urlencode(fields), headers)
        response = conn.getresponse()
        response.read()
        return response.status


@pytest.mark.parametrize("minutes", [15, 30, 60])
def test_choice_and_delivery(lab, endpoint, device, tmp_path, minutes):
    data = payload(device)
    ident = data["request_id"]
    assert create(lab, endpoint, data)[0] == 200
    page = read_page(endpoint, "/ui/parent/requests", SESSION)[2]
    assert all(f'value="{n}">{n} phút' in page for n in (15, 30, 60))
    assert submit_duration(lab, endpoint, ident, 45) == 400
    assert submit_duration(lab, endpoint, ident, minutes) == 303
    assert submit_duration(lab, endpoint, ident, minutes) == 303
    assert submit_duration(lab, endpoint, ident, 15 if minutes != 15 else 60) == 409
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM remote_command").fetchone() == (minutes//15,)
    client, journal = make_client(device, endpoint, tmp_path)
    with client.session(device["access_token"]) as channel:
        for n in range(minutes//15):
            receipt = channel.receive(eligible=True, timeout=5)
            assert receipt["added_sec"] == 900
            channel.ack(receipt)
            if n+1 < minutes//15:
                assert one(endpoint, "parent", SESSION, ident)["effect"]["status"] != "applied"
    assert journal.state()["bonus_sec"] == minutes*60
    assert_effect(endpoint, tmp_path, device, ident, "applied")
    assert read_page(endpoint, "/ui/parent/"+device["child_id"]+"/audit/1", SESSION)[0] == 200
