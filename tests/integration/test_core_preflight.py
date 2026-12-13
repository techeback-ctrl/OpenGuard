"""Configuration failures must leave the first installation and pair code usable."""
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from agent.service.setup_ipc import valid_status
from server.runtime import policy_key
from shared.domain_categories import FIXTURE
from test_product_lan import composition_only, compose, lab_ca, lan, product
from tools.scm_lab import product_runtime as host
from tls_fixture import crlf_pem


def client(tmp_path, lab_ca):
    (tmp_path/"server.pem").write_bytes((lab_ca.parent/"server.pem").read_bytes())
    return SimpleNamespace(state=tmp_path/"client", root=lab_ca.parent, calls=[])


def refused(machine, keys, **changes):
    with pytest.raises(ValueError) as caught:
        product(machine, **changes)
    message = str(caught.value)
    assert str(machine.state.parent) not in message and "school.test" not in message
    assert not machine.state.exists() and not keys and not machine.calls


@pytest.mark.parametrize("domains", [
    ("School.test",), ("https://school.test",), ("a.school.test",), ("school.test", 123),
    "school.test", None, {"school.test": True},
])
def test_bad_event_scope_before_any_storage(tmp_path, lab_ca, synthetic_agent_storage, domains):
    refused(client(tmp_path, lab_ca), synthetic_agent_storage, domains=domains)


@pytest.mark.parametrize("endpoint", [
    ("192.168.1.1", 8053), ("127.0.0.1", 53), ("127.0.0.1", True),
    ("127.0.0.1", 65536), ["127.0.0.1", 8053],
])
def test_bad_dns_before_any_storage(tmp_path, lab_ca, synthetic_agent_storage, endpoint):
    refused(client(tmp_path, lab_ca), synthetic_agent_storage, dns_upstream=endpoint)


def invalid_catalog(monkeypatch, tmp_path):
    original = Path.open
    incomplete = tmp_path/"incomplete.csv"
    incomplete.write_text("domain,category\nschool.test,education\n", encoding="utf-8")
    def opened(path, *args, **kwargs):
        return original(incomplete if path == FIXTURE else path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", opened)


def test_catalog_checked_only_when_enabled(tmp_path, lab_ca, synthetic_agent_storage, monkeypatch):
    machine = client(tmp_path, lab_ca)
    invalid_catalog(monkeypatch, tmp_path)
    refused(machine, synthetic_agent_storage, dns_upstream=("127.0.0.1", 8053))
    assert not product(machine).status()["paired"]


def certificate(kind):
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "fixture")])
    now = datetime.now(timezone.utc)
    start, end = {"future": (1, 2), "expired": (-2, -1)}.get(kind, (-1, 1))
    builder = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
               .public_key(key.public_key()).serial_number(1)
               .not_valid_before(now + timedelta(days=start)).not_valid_after(now + timedelta(days=end)))
    if kind != "missing":
        builder = builder.add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
    if kind == "no-sign":
        usage = x509.KeyUsage(True, False, False, False, False, False, False, False, False)
        builder = builder.add_extension(usage, critical=True)
    return builder.sign(key, hashes.SHA256()).public_bytes(serialization.Encoding.PEM)


@pytest.mark.parametrize("kind", [
    "expired", "future", "missing", "no-sign", "leaf", "prefix", "suffix", "duplicate", "mixed",
    "oversize", "empty", "garbage",
])
def test_invalid_public_ca_before_any_storage(tmp_path, lab_ca, synthetic_agent_storage, kind):
    ca = lab_ca.read_bytes()
    samples = {"leaf": (lab_ca.parent/"server.pem").read_bytes(), "prefix": b"prefix\n"+ca,
               "suffix": ca+b"suffix", "duplicate": ca+ca, "mixed": ca+(lab_ca.parent/"ca.key").read_bytes(),
               "oversize": ca+b" "*65536, "empty": b"", "garbage": b"not a certificate"}
    target = tmp_path/"requested.pem"
    target.write_bytes(samples[kind] if kind in samples else certificate(kind))
    refused(client(tmp_path, lab_ca), synthetic_agent_storage, cafile=target)


@pytest.mark.parametrize("kind", ["hardlink", "parent", "file"])
def test_ca_rejects_alternate_locations(tmp_path, lab_ca, synthetic_agent_storage, kind, monkeypatch):
    ca = tmp_path/"ca.pem"
    ca.write_bytes(lab_ca.read_bytes())
    if kind == "hardlink":
        (tmp_path/"second.pem").hardlink_to(ca)
    else:
        old = Path.lstat
        def flagged(path):
            info = old(path)
            if path == (ca.parent if kind == "parent" else ca):
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
            return info
        monkeypatch.setattr(Path, "lstat", flagged)
    refused(client(tmp_path, lab_ca), synthetic_agent_storage, cafile=ca)


def test_scm_first_use_rejects_wrong_pem_before_creation(tmp_path, synthetic_agent_storage, monkeypatch):
    monkeypatch.setattr(host, "verify_private", lambda *_: None)
    (tmp_path/"ca.pem").write_bytes(b"invalid")
    config = {"network": {"pin": "0"*64, "port": 8443}, "name": "OpenGuardKidsLab-"+"1"*32,
              "owner": "fixture", "sid": "fixture", "session": 1, "require_existing": False}
    with pytest.raises(ValueError):
        host.product_runtime(tmp_path, tmp_path/"state", config)
    assert not (tmp_path/"state").exists() and not synthetic_agent_storage


@pytest.mark.parametrize("part", ["ancestor", "root", "credentials", "runtime"])
def test_no_state_probe_through_junction(tmp_path, lab_ca, synthetic_agent_storage, monkeypatch, part):
    machine = client(tmp_path, lab_ca)
    machine.state = tmp_path/"lab"/"client"
    locations = {"ancestor": machine.state.parent, "root": machine.state,
                 "credentials": machine.state/"credentials", "runtime": machine.state/"runtime"}
    target = locations[part]
    target.mkdir(parents=True)
    old = Path.lstat
    def flagged(path):
        if path == target:
            return SimpleNamespace(st_mode=old(path).st_mode, st_file_attributes=0x400)
        return old(path)
    monkeypatch.setattr(Path, "lstat", flagged)
    with pytest.raises(ValueError):
        product(machine)
    assert not synthetic_agent_storage and not list(target.iterdir()) and not machine.calls


def test_replaced_file_not_read_under_old_identity(tmp_path, lab_ca, synthetic_agent_storage, monkeypatch):
    ca = tmp_path/"ca.pem"
    ca.write_bytes(lab_ca.read_bytes())
    replacement = tmp_path/"replacement.pem"
    replacement.write_bytes(lab_ca.read_bytes())
    old = Path.open
    def swap(path, *args, **kwargs):
        return old(replacement if path == ca else path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", swap)
    refused(client(tmp_path, lab_ca), synthetic_agent_storage, cafile=ca)


def test_inaccessible_store_is_not_treated_as_new(tmp_path, lab_ca, synthetic_agent_storage, monkeypatch):
    machine = client(tmp_path, lab_ca)
    core = product(machine)
    vault = core.credentials.vault.path
    before = vault.read_bytes(), dict(synthetic_agent_storage)
    old = Path.lstat
    def denied(path):
        if path == vault:
            raise PermissionError(13, "access denied", str(path))
        return old(path)
    monkeypatch.setattr(Path, "lstat", denied)
    with pytest.raises(ValueError) as caught:
        product(machine)
    assert str(tmp_path) not in str(caught.value)
    assert before == (vault.read_bytes(), synthetic_agent_storage) and not machine.calls


@pytest.mark.parametrize("change", ["ca", "catalog", "direct"])
def test_changed_files_before_consent_never_consume_code(lan, tmp_path, monkeypatch, change):
    ca = tmp_path/"public.pem"
    (tmp_path/"server.pem").write_bytes((lan.root/"server.pem").read_bytes())
    raw = crlf_pem((lan.root/"ca.pem").read_bytes())
    ca.write_bytes(raw)
    core = product(lan, cafile=ca, dns_upstream=("127.0.0.1", 8053))
    with monkeypatch.context() as patch:
        if change in ("ca", "direct"):
            ca.write_bytes(raw + raw)
        else:
            invalid_catalog(patch, tmp_path)
        assert core.pair(lan.code, False)["state"] == "unpaired"
        if change == "direct":
            core.credentials.pair(lan.code, True)
            status = core.status()
        else:
            status = core.pair(lan.code, True)
        assert valid_status(status) and not status["paired"] and status["state"] == "untrusted"
        assert not lan.visits and not lan.calls and not (lan.state/"runtime").exists()
    ca.write_bytes(raw)
    assert core.pair(lan.code, True)["paired"]
    assert lan.visits == [("http", "/enroll")]


def test_repair_before_enrollment_then_reopen_offline(lan, synthetic_agent_storage):
    refused(lan, synthetic_agent_storage, domains=("School.test",))
    assert not lan.visits
    domains = ["school.test"]
    core = product(lan, domains=domains)
    domains.append("INVALID")
    device = core.pair(lan.code, True)["device_id"]
    lan.keys[(device, lan.child)] = policy_key(lan.server_root, device)
    service, token = compose(lan, core, 1)
    assert service.sync.sync.tick(token) == "empty"
    policy = service.quota.runtime.cycle.policy.cache.current()
    assert service.quota.activity.dns(policy["policy_id"], "school.test", False)
    visits = list(lan.visits)
    (lan.root/"ca.pem").write_bytes(certificate("expired"))
    for initialize in (False, True):
        resumed = product(lan, initialize=initialize, domains=["school.test"])
        assert resumed._run_agent(threading.Event()) == "composed"
        assert resumed.credentials.scope() == core.credentials.scope()
        assert resumed.runtime.sync.sync.outbox.count() == 1
        assert resumed.runtime.quota.runtime.cycle.policy.cache.current() == policy
        assert resumed.credentials() is None
        assert resumed.credentials.status()["state"] == "untrusted"
    assert lan.visits == visits and visits.count(("http", "/enroll")) == 1
