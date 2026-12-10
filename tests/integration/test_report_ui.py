"""T079/T080/T081 first RED: scoped parent report page with no fake values."""
import http.client

from test_enrollment import lab as base_lab, endpoint, SESSION
from test_offline_sync import lab, device


def read_page(endpoint, path, session=SESSION):
    port, ctx = endpoint
    conn = http.client.HTTPSConnection("localhost", port, context=ctx, timeout=5)
    try:
        conn.request("GET",path,headers={"Cookie":"session="+session})
        response = conn.getresponse()
        return response.status, dict(response.getheaders()), response.read().decode()
    finally:
        conn.close()


def test_parent_report_page(lab, endpoint, device):
    code, headers, body = read_page(endpoint, "/ui/parent/"+device["child_id"]+"/reports/day")
    assert code == 200
    assert headers["cache-control"] == "no-store"
    assert "OGK" in body and 'id="app-duration"' in body
