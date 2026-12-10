"""T057 first contract check against the actual HTTPS lab."""
import http.client
import json

from test_enrollment import lab, endpoint, enrolled


def get_state(endpoint, token):
    port, ctx = endpoint
    conn = http.client.HTTPSConnection("localhost", port, context=ctx, timeout=5)
    try:
        conn.request("GET", "/events/state", headers={"Authorization": "Bearer "+token})
        response = conn.getresponse()
        return response.status, json.loads(response.read())
    finally:
        conn.close()


def test_authenticated_event_state(lab, endpoint):
    tokens = enrolled(lab, endpoint)
    status, state = get_state(endpoint, tokens["access_token"])
    assert status == 200
    assert state["device_id"] == tokens["device_id"]
    assert state["child_id"] == tokens["child_id"]
    assert state["current_generation"] == 0
    assert state["deleted_through"] is None
