"""Unified parent navigation with real report engine and deletion receipt."""
from test_dashboard_policy import lab,draft,publish
from test_enrollment import lab as base_lab,endpoint,enrolled
from test_report_ui import read_page,seed,parent_path,metric,form_values
from urllib.parse import urlencode


def test_dashboard_report_navigation_and_deletion(lab,endpoint,tmp_path):
    device = enrolled(lab,endpoint)
    code,result = publish(lab,endpoint,device,draft())
    assert code==201
    device = {**device,"policy_id":result["policy"]["policy_id"]}
    seed(lab,endpoint,device,tmp_path)
    dashboard = read_page(endpoint,"/ui/parent")[2]
    assert parent_path(device) in dashboard
    code,_,page = read_page(endpoint,parent_path(device))
    assert code==200 and metric(page,"app-duration",180)
    assert 'href="/ui/parent"' in page
    assert parent_path(device) in read_page(endpoint,"/ui/parent/reports")[2]
    form = form_values(page)
    assert read_page(endpoint,parent_path(device)+"/delete",payload=urlencode({**form,"confirmation":"yes"}))[0]==303
    page = read_page(endpoint,parent_path(device))[2]
    assert metric(page,"app-duration",0) and 'data-status="agent_pending"' in page
    assert device["device_id"] in read_page(endpoint,"/ui/parent")[2]
