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
