"""Real pairing and rotating access credentials over pinned HTTPS."""
import ssl
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from server.db import connect
from server.device_auth import DeviceAuth
from shared.pinned_https import PinnedHTTPS,RemoteRejected
from test_enrollment import lab,endpoint,issue
from tools.lab_tls import certificate_pin


class MemoryVault:
    def __init__(self):
        self.value=None
        self.fingerprint="a"*64

    def read(self):
        return None if self.value is None else self.value.copy()

    def save(self,previous,value):
        assert self.value==previous
        self.value=value.copy()


def wire(endpoint,tmp_path,pin=None):
    root=tmp_path/"certs"
    return PinnedHTTPS(f"https://localhost:{endpoint[0]}",root/"ca.pem",
                       pin or certificate_pin(root).hex())


def test_pair_refresh_restart_and_revoke(lab,endpoint,tmp_path):
    from agent.sync.credentials import Credentials

    now=[100.0]
    vault=MemoryVault()
    transport=wire(endpoint,tmp_path)
    manager=Credentials(transport,vault,clock=lambda:now[0])
    _,code=issue(lab,endpoint)
    assert manager.status()["state"]=="unpaired"
    assert manager.pair(code["pairing_code"],False)["state"]=="unpaired"
    assert manager.pair(code["pairing_code"],True)["state"]=="connected"
    scope=vault.read()
    first=manager()
    auth = DeviceAuth(lab[0], consent=lab[1].has_consent)
    assert auth.lookup(first)[0]==scope["device_id"]
    assert set(scope)=={"device_id","child_id","refresh_token"}
    assert first not in str(scope) and first not in str(manager.status())
    now[0]+=779
    assert manager()==first
    now[0]+=1
    with ThreadPoolExecutor(max_workers=4) as pool:
        values=list(pool.map(lambda _:manager(),range(4)))
    assert len(set(values))==1 and values[0]!=first
    assert auth.lookup(first) is None
    assert vault.read()["refresh_token"]!=scope["refresh_token"]
    assert manager.pair(code["pairing_code"],True)["state"]=="connected"
    restarted=Credentials(transport,vault,clock=lambda:now[0])
    third=restarted()
    assert third and third!=values[0] and auth.lookup(values[0]) is None
    with closing(connect(lab[0])) as db:
        db.execute("UPDATE device_credential SET revoked_at=0 WHERE device_id=?",(scope["device_id"],))
        assert db.execute("SELECT count(*) FROM device").fetchone()==(1,)
    now[0]+=780
    assert restarted() is None
    assert restarted.status()["state"]=="reauthorize"
    assert restarted() is None


def test_pair_bad_pin_and_code(lab,endpoint,tmp_path):
    from agent.sync.credentials import Credentials

    vault=MemoryVault()
    _,code=issue(lab,endpoint)
    bad=Credentials(wire(endpoint,tmp_path,"0"*64),vault)
    assert bad.pair(code["pairing_code"],True)["state"]=="untrusted"
    assert vault.read() is None
    good=Credentials(wire(endpoint,tmp_path),vault)
    assert good.pair("!!!!!!!!",True)["state"]=="unpaired"
    assert good.pair(code["pairing_code"],True)["state"]=="connected"


def test_refresh_lost_reply_is_not_automatic_reenrollment(lab,endpoint,tmp_path):
    from agent.sync.credentials import Credentials

    real=wire(endpoint,tmp_path)
    vault=MemoryVault()
    now=[0.0]
    _,code=issue(lab,endpoint)
    manager=Credentials(real,vault,clock=lambda:now[0])
    assert manager.pair(code["pairing_code"],True)["state"]=="connected"

    class LostReply:
        def enrollment(self,route,data):
            value=real.enrollment(route,data)
            if route=="/auth/device/refresh":
                raise OSError("fixture lost response")
            return value

    manager.transport=LostReply()
    now[0]=780
    assert manager() is None
    assert manager.status()["state"]=="offline"
    manager.transport=real
    now[0]+=10
    assert manager() is None
    assert manager.status()["state"]=="reauthorize"
    with closing(connect(lab[0])) as db:
        assert db.execute("SELECT count(*) FROM device").fetchone()==(1,)
