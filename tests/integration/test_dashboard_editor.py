"""Policy editor route and authorization; actual browser interaction separate."""
from shared.nt6 import REVIEWED_HOSTS
from test_dashboard_policy import lab,path,draft,publish,view
from test_enrollment import lab as base_lab,endpoint,enrolled,SESSION
from test_report_ui import read_page,child_session,CHILD_SESSION


def test_policy_editor_route_and_scope(lab,endpoint):
    device = enrolled(lab,endpoint)
    child_session(lab,device)
    route = "/ui"+path(device)
    code,headers,body = read_page(endpoint,route)
    assert code==200 and headers["cache-control"]=="no-store"
    assert 'id="policy-form"' in body and 'id="schedule"' in body
    assert 'id="publish-policy"' in body and 'id="policy-status"' in body
    assert 'id="load-apps"' in body
    assert all(marker not in body for marker in ('id="add-app"', 'name="app-name"', 'name="app-hash"', 'SHA-256'))
    assert all(f'data-nt6-host="{host}"' in body for host in REVIEWED_HOSTS)
    assert device["access_token"] not in body and SESSION not in body
    assert route in read_page(endpoint,"/ui/parent")[2]
    for session in (CHILD_SESSION,"admin-session","unknown"):
        assert read_page(endpoint,route,session)[0]==403
    assert read_page(endpoint,"/ui/parent/devices/foreign/policy")[0]==403
    assert read_page(endpoint,"/ui/dashboard-assets/policy_editor.js")[0]==200
