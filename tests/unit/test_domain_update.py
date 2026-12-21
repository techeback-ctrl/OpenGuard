"""Installer migration from the original Railway identity to the public domain."""
from unittest.mock import Mock

import pytest

from tools.cloud_setup.admin import require_binding
from agent.sync.lab_server import LabServer

OLD = "openguard-server-openguard-lab.up.railway.app"
OLD_PIN = "3dda5543f6c6f30a4532f859c0da5201e3d7b82b04cfefacba56d16abd6d447d"
NEW = "openguardkids.eback.vn"
NEW_PIN = "f66704bc182a40ab287737310ec6eaf96847a93c0dd7e3faeb219953447ea1b6"


def test_only_known_railway_installation_can_move():
    cfg = dict(host=OLD, pin=OLD_PIN, service_name="svc", identity=("user", 1), port=443, cloud=True)
    require_binding(cfg, "svc", "user", 1, NEW, NEW_PIN, "start")
    for change in (dict(identity=("user", 2)), dict(identity=("other", 1)), dict(pin="0"*64),
                   dict(host="other.up.railway.app"), dict(service_name="other"), dict(port=444), dict(cloud=False)):
        with pytest.raises(ValueError):
            require_binding(cfg | change, "svc", "user", 1, NEW, NEW_PIN, "start")
    for host, pin in [(NEW, OLD_PIN), ("other.test", NEW_PIN)]:
        with pytest.raises(ValueError):
            require_binding(cfg, "svc", "user", 1, host, pin, "start")


def test_migrated_runtime_keeps_storage_identity_and_routes_to_public_domain(tmp_path, monkeypatch):
    from agent.service import product
    root = tmp_path/"Core"
    for folder in (root/"public", tmp_path/"Installer"/"public"):
        folder.mkdir(parents=True)
        (folder/"ca.pem").write_bytes(b"fixture")
    old = LabServer(OLD, 443, root/"public"/"ca.pem", OLD_PIN, cloud=True)
    guard, verify, vault, credentials = Mock(), Mock(), Mock(), Mock()
    for key, value in dict(inspect_state=lambda _: (True, True), private_directory=Mock(return_value=root/"state"),
                           CredentialVault=vault, Credentials=credentials, validate_dns=Mock(),
                           check_core_bundle=verify, SetupPipe=Mock()).items():
        monkeypatch.setattr(product, key, value)
    runtime = product.ProductRuntime(root/"state", old, "pipe", ("user", 1), None, ["test.test"],
                                     synthetic=True, public_guard=guard, provision_policy_key=True)
    assert vault.call_args.args[1] is old
    server = runtime.transport
    assert (server.host, server.pin) == (NEW, NEW_PIN)
    assert server.cafile == tmp_path/"Installer"/"public"/"ca.pem"
    assert credentials.call_args.args[0] is server
    guard.assert_called_once_with(server)
    verify.assert_called_once_with(server)
    verify.side_effect = ValueError("invalid public Server bundle")
    with pytest.raises(ValueError, match="bundle"):
        product.ProductRuntime(root/"state", old, "pipe", ("user", 1), None, ["test.test"],
                               synthetic=True, public_guard=guard, provision_policy_key=True)
    assert credentials.call_count == 1
