"""Actual DPAPI protected credential vault with real TLS rotation on Windows."""
import os
import sys

import pytest

from agent.storage.acl import own_created_objects
from agent.storage.credential_vault import CredentialVault
from agent.sync.credentials import Credentials
from test_agent_credentials import wire
from test_enrollment import lab,endpoint,issue

pytestmark=pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1",
                              reason="explicit Windows synthetic Lab only")


def test_vault_reopen_and_bound_origin(lab,endpoint,tmp_path):
    transport=wire(endpoint,tmp_path)
    root=tmp_path/"credential-private"
    with own_created_objects():
        vault=CredentialVault(root,transport,initialize=True)
        manager=Credentials(transport,vault)
        _,code=issue(lab,endpoint)
        assert manager.pair(code["pairing_code"],True)["state"]=="connected"
        before=vault.read()
        token=manager()
        raw=b"".join(p.read_bytes() for p in root.iterdir() if p.is_file())
        assert token.encode() not in raw and before["refresh_token"].encode() not in raw
        assert code["pairing_code"].encode() not in raw and vault.fingerprint.encode() not in raw
        reopened=CredentialVault(root,transport)
        assert reopened.read()==before and reopened.fingerprint==vault.fingerprint
        restarted=Credentials(transport,reopened)
        assert restarted()!=token and reopened.read()["refresh_token"]!=before["refresh_token"]
        with pytest.raises(ValueError):
            CredentialVault(root,wire(endpoint,tmp_path,"0"*64))
        with pytest.raises(ValueError):
            reopened.save(before,before)


def test_device_policy_key_is_protected_and_survives_native_refresh(lab, endpoint, tmp_path):
    import secrets

    root = tmp_path/"protected-policy"
    transport = wire(endpoint, tmp_path)
    with own_created_objects():
        vault = CredentialVault(root, transport, initialize=True)
        credentials = Credentials(transport, vault)
        _, code = issue(lab, endpoint)
        assert credentials.pair(code["pairing_code"], True)["paired"]
        key = secrets.token_bytes(32)
        vault.save_policy_key(credentials.record, key)
        vault.authorize_runtime(credentials.record, initialize=True)
        reopened = CredentialVault(root, transport, runtime_exists=True)
        assert reopened.policy_key(reopened.read()) == key
        manager = Credentials(transport, reopened)
        assert manager() and reopened.policy_key(manager.record) == key
        from agent.storage.acl import current_sid, verify_private
        verify_private(root, current_sid(), directory=True)
        for file in root.iterdir():
            if file.is_file():
                verify_private(file, current_sid())
                raw = file.read_bytes()
                assert key not in raw and key.hex().encode() not in raw
        with pytest.raises(ValueError, match="replacement"):
            reopened.save_policy_key(manager.record, b"z"*32)


def test_new_binding_isolated_before_first_runtime(lab, endpoint, tmp_path):
    import uuid

    root = tmp_path/"protected-repair"
    transport = wire(endpoint, tmp_path)
    with own_created_objects():
        vault = CredentialVault(root, transport, initialize=True)
        manager = Credentials(transport, vault)
        _, code = issue(lab, endpoint)
        assert manager.pair(code["pairing_code"], True)["paired"]
        old = vault.read()
        with pytest.raises(ValueError, match="rejected binding"):
            manager.pairing_after_rejection()
        vault.save_policy_key(old, b"x"*32)
        vault.authorize_runtime(old, initialize=True)
        with pytest.raises(ValueError, match="new device"):
            vault.replace_revoked(old, old)
        new = dict(old, device_id=str(uuid.uuid4()))
        vault.replace_revoked(old, new)
        with pytest.raises(ValueError):
            vault.replace_revoked(old, new)
        reopened = CredentialVault(root, transport, runtime_exists=True)
        assert reopened.read() == new and not reopened.runtime_exists
        assert reopened.runtime_name == vault.runtime_name != "runtime"
        assert reopened.policy_key(new) is None
