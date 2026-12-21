"""T061/T069. Explicitly release one override, including when the values coincide."""
from copy import deepcopy

import pytest

from test_dashboard_policy import draft, lab, view
from test_enrollment import enrolled, endpoint, lab as base_lab
from test_family_policy import CHILD, read, save, sibling


def custom():
    policy = draft()
    policy["quota"] = {"weekday_sec": 2717, "weekend_sec": 5400}
    policy["schedule"] = "00" + "1" * 334
    policy["app_rules"] = []
    policy["domain_rules"][0]["action"] = "allow"
    return policy


def setup_layers(lab, endpoint):
    device = enrolled(lab, endpoint)
    assert save(lab, endpoint, "family", draft())[0] == 201
    assert save(lab, endpoint, CHILD, custom())[0] == 201
    return device


def test_release_equal_values_then_family_changes(lab, endpoint):
    device = setup_layers(lab, endpoint)
    other = sibling(lab, endpoint)
    assert save(lab, endpoint, "family", custom())[0] == 201
    before = read(endpoint, CHILD)
    body = dict(custom(), inherit={"quota": ["weekday_sec"], "slots": ["0"],
                                   "domain_rules": ["game.test"], "app_rules": ["a"*64]})
    code, preview = save(lab, endpoint, CHILD, body, before, preview=True)
    assert code == 200
    assert any("Theo gia đình" in row for row in preview["changes"])
    assert read(endpoint, CHILD) == before
    assert save(lab, endpoint, CHILD, body, before)[0] == 201
    assert save(lab, endpoint, CHILD, body, before)[0] == 409
    assert read(endpoint, CHILD)["overrides"] == dict(quota={"weekend_sec": 5400}, slots={"1": "0"},
                                                      app_rules={}, domain_rules={})
    assert save(lab, endpoint, "family", draft())[0] == 201
    for machine in (device, enrolled(lab, endpoint)):
        policy = view(endpoint, machine)[1]["policy"]
        assert policy["quota"] == {"weekday_sec": 1800, "weekend_sec": 5400}
        assert policy["schedule"] == "10" + "1"*334
        assert policy["app_rules"] == draft()["app_rules"]
        assert policy["domain_rules"] == draft()["domain_rules"]
    assert view(endpoint, other)[1]["policy"]["quota"] == draft()["quota"]


def test_restore_removed_rule_and_edit_another_field(lab, endpoint):
    device = setup_layers(lab, endpoint)
    body = custom()
    body["app_rules"] = draft()["app_rules"]
    body["quota"]["weekend_sec"] = 7200
    body["inherit"] = {"app_rules": ["a"*64]}
    assert save(lab, endpoint, CHILD, body)[0] == 201
    model = read(endpoint, CHILD)
    assert model["overrides"]["app_rules"] == {}
    assert model["overrides"]["domain_rules"]["game.test"]["action"] == "allow"
    assert view(endpoint, device)[1]["policy"]["quota"] == body["quota"]


@pytest.mark.parametrize("bad", [None, True, {}, {"slots": [0]}, {"slots": ["336"]},
    {"quota": ["unknown"]}, {"quota": ["weekday_sec", "weekday_sec"]}, {"domain_rules": []},
    {"extra": ["0"]}, {"slots": ["0"]}, {"app_rules": ["a"*64]}, {"domain_rules": ["not-here.test"]}])
def test_invalid_or_inconsistent_restore_rejected(lab, endpoint, bad):
    setup_layers(lab, endpoint)
    before = read(endpoint, CHILD)
    for preview in (True, False):
        assert save(lab, endpoint, CHILD, dict(custom(), inherit=bad), preview=preview)[0] == 400
    assert read(endpoint, CHILD) == before


def test_reject_wrong_scope_and_stale_restores(lab, endpoint):
    body = dict(draft(), inherit={"quota": ["weekday_sec"]})
    assert save(lab, endpoint, CHILD, body)[0] == 400
    setup_layers(lab, endpoint)
    before = read(endpoint, CHILD)
    assert save(lab, endpoint, "family", body)[0] == 400
    assert save(lab, endpoint, CHILD, dict(body, reset=True))[0] == 400
    assert save(lab, endpoint, CHILD, body, csrf="invalid")[0] == 403
    assert save(lab, endpoint, CHILD, dict(body, inherit={"slots": ["2"]}))[0] == 400
    revised = deepcopy(draft())
    revised["quota"]["weekday_sec"] = 2400
    assert save(lab, endpoint, "family", revised)[0] == 201
    assert save(lab, endpoint, CHILD, body, before)[0] == 409
    assert read(endpoint, CHILD)["overrides"] == before["overrides"]
