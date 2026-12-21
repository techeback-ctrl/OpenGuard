"""Update the program only. Never authorize a new service or reset pairing."""
from types import SimpleNamespace

import pytest

from agent.service import core_host, core_installer
from tools import core_stage, integrated_core
from tools.cloud_setup import admin

SERVICE = "OpenGuardKidsLab-" + "c" * 32
SID = "S-1-5-21-11-22-33-1002"
BUILD = SimpleNamespace(PIN="4"*64, REVISION="b"*40, PAIR_SHA="a"*64, RECEIPT_SHA="e"*64)


def setup_core(tmp_path, monkeypatch):
    value = admin.configuration(SID, 3, SERVICE, admin.HOST, BUILD.PIN)
    root = tmp_path/"Core"
    (root/"state").mkdir(parents=True)
    (root/"state"/"paired").write_bytes(b"fixture")
    (root/core_host.RECEIPT).write_bytes(b"claimed")
    (root/"core.json").write_bytes(b"config")
    config = dict(value, identity=(SID, 3), cloud=True)
    monkeypatch.setattr(core_installer, "require_admin", lambda: None)
    monkeypatch.setattr(core_host, "configuration", lambda path: (root, config))
    monkeypatch.setattr(admin, "with_admin_owner", lambda work: work())
    return value, config


def test_refresh_replaces_only_runtime_and_verified_receipt(tmp_path, monkeypatch):
    value, _ = setup_core(tmp_path, monkeypatch)
    root = tmp_path/"Core"
    def stage(folder, package, checksum, revision):
        assert folder != root and checksum == BUILD.PAIR_SHA and revision == BUILD.REVISION
        (folder/core_host.STAGE_RECEIPT).write_bytes(b"v2")
    def inputs(delivery, receipt, revision):
        assert receipt == BUILD.RECEIPT_SHA and revision == BUILD.REVISION
        return b"runtime", delivery/admin.PAIR, BUILD.PAIR_SHA
    monkeypatch.setattr(integrated_core, "verified_inputs", inputs)
    monkeypatch.setattr(integrated_core, "new_private_directory", lambda p: p.mkdir(parents=True) or p)
    monkeypatch.setattr(integrated_core, "extract_runtime", lambda raw, p: (p/"python").mkdir())
    monkeypatch.setattr(core_stage, "stage", stage)
    monkeypatch.setattr(core_host, "verify_stage", lambda p: dict(revision=BUILD.REVISION, delivery_sha256=BUILD.PAIR_SHA))
    admin.refresh(tmp_path, BUILD, value)
    assert (root/core_host.STAGE_RECEIPT).read_bytes() == b"v2"
    assert (root/"python").is_dir()
    assert (root/"state"/"paired").read_bytes() == b"fixture"
    assert (root/core_host.RECEIPT).read_bytes() == b"claimed"
    assert (root/"core.json").read_bytes() == b"config"


@pytest.mark.parametrize("key,wrong", [("identity", (SID, 7)), ("identity", (SID+"1", 3)),
                                      ("pin", "f"*64), ("service_name", "Spooler"), ("cloud", False)])
def test_refresh_rejects_foreign_installation_before_extract(tmp_path, monkeypatch, key, wrong):
    value, actual = setup_core(tmp_path, monkeypatch)
    actual[key] = wrong
    with pytest.raises(ValueError, match="binding"):
        admin.refresh(tmp_path, BUILD, value)
    assert not (tmp_path/"Installer").exists()
