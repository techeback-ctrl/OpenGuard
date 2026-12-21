"""Offline Cloud installer checks with fake accounts, no machine changes."""
import importlib.util
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from agent.service import core_host
from test_core_delivery import REVISION, synthetic_ui
from tools import core_delivery

SID = "S-1-5-21-11-22-33-1002"
SERVICE = "OpenGuardKidsLab-" + "a" * 32
HOST = "openguardkids.eback.vn"
PIN = "4" * 64


def test_single_file_builder_has_a_cloud_entrypoint():
    assert importlib.util.find_spec("tools.build_cloud_setup"), "Only the split Lab installer exists"


def test_setup_embeds_public_host_and_requires_its_own_certificate(tmp_path):
    from tools.build_cloud_setup import build_info, trusted_files
    from tools.lab_tls import certificate_pin, generate

    tls = generate(tmp_path/"public", cloud_dns=HOST)
    pin = certificate_pin(tls).hex()
    info = build_info(SimpleNamespace(revision=REVISION, runtime_sha256="a"*64, pin=pin), {})
    assert f'const string Host = "{HOST}";' in info
    assert set(trusted_files(tls, pin)) == {"ca.pem", "server.pem"}
    with pytest.raises(ValueError, match="bundle"):
        trusted_files(tls, "0"*64)
    other = generate(tmp_path/"other", cloud_dns="demo.up.railway.app")
    with pytest.raises(ValueError, match="bundle"):
        trusted_files(other, certificate_pin(other).hex())


def test_cloud_config_uses_verified_user_and_never_the_admin_or_a_secret(tmp_path, monkeypatch):
    from tools.cloud_setup.admin import configuration
    monkeypatch.setattr(core_host.ipc, "safe_sid", lambda sid: sid)
    value = configuration(SID, 3, SERVICE, HOST, PIN)
    parsed = core_host.options(tmp_path, value)
    assert parsed["identity"] == (SID, 3) and parsed["service_name"] == SERVICE
    assert parsed["cloud"] and parsed["host"] == HOST and parsed["port"] == 443
    assert parsed["synthetic"] and parsed["dns_upstream"] == ("windows", 53)
    assert parsed["pin"] == PIN and parsed["provision_policy_key"] is True
    assert set(value) == core_host.FIELDS


@pytest.mark.parametrize("key,bad", [
    ("sid", "S-1-5-18"), ("sid", "S-1-5-32-544"), ("session", 0), ("session", True),
    ("service", "Spooler"), ("host", "other.up.railway.app"), ("pin", "x" * 64),
])
def test_bad_identity_or_untrusted_target_rejected_before_staging(key, bad):
    from tools.cloud_setup.admin import configuration
    args = dict(sid=SID, session=3, service=SERVICE, host=HOST, pin=PIN)
    args[key] = bad
    with pytest.raises(ValueError):
        configuration(**args)


def test_pair_is_revision_bound_and_admin_does_not_import_tray():
    from tools.build_cloud_setup import bridges
    raw = core_delivery.assemble(synthetic_ui(), REVISION)
    digest = core_delivery.digest(raw)
    admin, user = bridges(raw, digest, REVISION, PIN, "2" * 64)
    elevated, standard = core_delivery.members(admin), core_delivery.members(user)
    assert "tools/integrated_core.py" in elevated and "agent/service/core_host.py" in elevated
    assert not any(n.startswith(("agent/tray/", "server/")) for n in elevated)
    assert "payload.zip" in standard and "ogk_setup_core.py" in standard
    assert "tools/integrated_core.py" not in standard and "cloud_build.py" not in standard
    assert not any(k.endswith((".key", ".db", ".dpapi")) for k in elevated | standard)
    with pytest.raises(ValueError):
        bridges(raw, "0" * 64, REVISION, PIN, "2" * 64)
    with pytest.raises(ValueError):
        bridges(raw, digest, "f" * 40, PIN, "2" * 64)


def test_existing_installation_cannot_be_redirected():
    from tools.cloud_setup.admin import require_binding
    context = dict(service_name=SERVICE, identity=(SID, 3), cloud=True, host=HOST, port=443, pin=PIN)
    require_binding(context, SERVICE, SID, 3, HOST, PIN, "start")
    for bad in (dict(service_name="other"), dict(identity=(SID, 4)), dict(identity=(SID+"1", 3)),
                dict(host="other.up.railway.app"), dict(pin="0"*64), dict(cloud=False)):
        with pytest.raises(ValueError):
            require_binding(context | bad, SERVICE, SID, 3, HOST, PIN, "start")
    require_binding(context, SERVICE, SID, 7, HOST, PIN, "remove")


def test_admin_rejects_wrong_bootstrap_before_pip(tmp_path):
    from tools.cloud_setup.admin import unpack_wheels
    raw = core_delivery.assemble(synthetic_ui(), REVISION)
    with pytest.raises(ValueError):
        unpack_wheels(raw, REVISION, "0" * 64, tmp_path)
    assert not list(tmp_path.iterdir())


def test_ui_check_never_installs_or_opens(tmp_path):
    from tools.cloud_setup.user import perform
    ui = SimpleNamespace(check_runtime=Mock(), install=Mock(), launch=Mock())
    data = {"fixture": b"ui"}
    perform(ui, tmp_path, data, "check", SERVICE)
    ui.check_runtime.assert_called_once_with(tmp_path, trusted=data)
    ui.install.assert_not_called()
    ui.launch.assert_not_called()


@pytest.mark.parametrize("op", ["start", "install-core", "runas", "C:/file.exe"])
def test_standard_bridge_cannot_start_a_service_or_run_arbitrary_operations(tmp_path, op):
    from tools.cloud_setup.user import perform
    ui = Mock()
    with pytest.raises(ValueError):
        perform(ui, tmp_path, {}, op, SERVICE)
    assert not ui.mock_calls
