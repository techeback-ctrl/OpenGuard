"""T046/T051: catalog, normalized domain matching and Q3 precedence."""
import pytest

from shared.domain_categories import CATEGORIES,DEFAULT_BLOCK,load_catalog,normalize,classify
from agent.policy.domain_rules import DomainState,evaluate
from agent.dns.safesearch import safe_target


def state(*rules,mode="allowed",version=1):
    return DomainState(0 if mode=="safe_stop" else version,mode,tuple(rules))


def test_catalog_counts_and_defaults():
    catalog = load_catalog()
    assert len(catalog)==216 and set(catalog.values())==CATEGORIES
    assert all(sum(value==category for value in catalog.values())==36 for category in CATEGORIES)
    assert DEFAULT_BLOCK=={"social","games","age_inappropriate"}
    for name,category in catalog.items():
        expect = "safety" if category=="education" else "block_category" if category in DEFAULT_BLOCK else "allow_default"
        assert evaluate(name,state(),catalog)==expect


@pytest.mark.parametrize("name,result",[("WWW.Example.TEST.","www.example.test"),
    ("Bücher.test","xn--bcher-kva.test"),("xn--bcher-kva.test","xn--bcher-kva.test")])
def test_domain_normalization(name,result):
    assert normalize(name)==result


@pytest.mark.parametrize("name",["bad..test"," a.test","a.test..","a/b.test","a.test:53","localhost"])
def test_malformed_names_rejected(name):
    with pytest.raises(ValueError):
        normalize(name)


def test_precedence_and_label_boundary():
    catalog = load_catalog()
    rules = state(("school.test",True,"block"),("games.test",True,"allow"),
                  ("game-01.games.test",False,"block"),("deny.test",True,"block"),
                  ("exact.test",False,"block"))
    assert evaluate("edu-01.school.test",rules,catalog)=="safety"
    assert evaluate("game-02.games.test",rules,catalog)=="allow_parent"
    assert evaluate("game-01.games.test",rules,catalog)=="block_parent"
    assert evaluate("a.deny.test",rules,catalog)=="block_parent"
    assert evaluate("notdeny.test",rules,catalog)=="allow_default"
    assert evaluate("sub.exact.test",rules,catalog)=="allow_default"
    assert classify("a.game-01.games.test",catalog)=="games"


def test_lock_and_safe_stop():
    catalog = load_catalog()
    lock = state(("ordinary.test",False,"allow"),mode="restricted")
    # Owner: explicit Dashboard allows remain available during Safe Lock.
    assert evaluate("ordinary.test",lock,catalog)=="allow_parent"
    assert evaluate("sub.ordinary.test",lock,catalog)=="block_lock"
    for name in ("school.test","emergency.test","ogk-server.test","ogk-status.test"):
        assert evaluate(name,lock,catalog)=="safety"
    assert evaluate("game-01.games.test",state(mode="safe_stop"),catalog)=="safe_stop"
    assert evaluate("example.com",state(),catalog)=="outside_lab"
    assert safe_target("www.google.com",state(mode="safe_stop")) is None


def test_catalog_duplicate_and_missing_group(tmp_path):
    path = tmp_path/"catalog.csv"
    path.write_text("domain,category\na.test,education\nA.test,education\n",encoding="utf-8")
    with pytest.raises(ValueError):
        load_catalog(path)
    path.write_text("domain,category\na.test,education\n",encoding="utf-8")
    with pytest.raises(ValueError):
        load_catalog(path)


def test_dns_policy_read_independent_of_ui_lease_and_no_debit(tmp_path):
    from test_quota_engine import Clock,make,ACTIVE,BASE,command
    clock = Clock()
    engine = make(tmp_path,clock,weekday=180,weekend=180)
    engine.tick(ACTIVE)
    before = engine.store.snapshot()
    clock.advance()
    assert engine.policy_view(ACTIVE)[1]["mode"]=="allowed"
    assert engine.store.snapshot()==before
    command(engine,"lock",BASE+clock.tick)
    assert engine.policy_view(ACTIVE)[1]["reason"]=="manual"
    command(engine,"unlock",BASE+clock.tick+1)
    clock.tick+=1
    assert engine.policy_view(ACTIVE)[1]["mode"]=="allowed"
    assert engine.store.snapshot()==before
    engine.clock.invalidate()
    assert engine.policy_view(ACTIVE)[0] is None
