"""A rotating access credential reconnects pinned WSS and preserves durable ACK."""
import threading
import time

from agent.sync.command_journal import CommandJournal
from agent.sync.credentials import Credentials
from agent.sync.managed import RotatingCommandClient
from test_agent_credentials import MemoryVault,wire
from test_enrollment import lab as base_lab,endpoint,issue
from test_commands import lab,payload,submit,status


def eventually(check,timeout=10):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        if check():
            return
        time.sleep(.05)
    raise AssertionError("rotating connection condition not reached")


def test_wss_credential_rotation(lab,endpoint,tmp_path):
    transport=wire(endpoint,tmp_path)
    now=[0.]
    manager=Credentials(transport,MemoryVault(),clock=lambda:now[0])
    _,code=issue(lab,endpoint)
    assert manager.pair(code["pairing_code"],True)["state"]=="connected"
    scope=manager.scope()
    journal=CommandJournal(tmp_path/"rotation.db",scope["device_id"],scope["child_id"],b"j"*32,synthetic=True)
    client=RotatingCommandClient(f"wss://localhost:{endpoint[0]}/commands",transport.cafile,transport.pin,journal)
    stop=threading.Event()
    result=[]
    worker=threading.Thread(target=lambda:result.append(client.run(stop,manager,lambda:True)))
    worker.start()
    try:
        first=payload(scope,"add15")
        assert submit(lab,endpoint,first)[0]==202
        eventually(lambda:status(endpoint,first["command_id"])[1]["status"]=="applied")
        old=manager()
        now[0]=780.
        assert manager()!=old
        second=payload(scope,"add15")
        assert submit(lab,endpoint,second)[0]==202
        eventually(lambda:status(endpoint,second["command_id"])[1]["status"]=="applied")
        assert journal.state()["bonus_sec"]==1800
    finally:
        stop.set()
        worker.join(15)
        assert not worker.is_alive() and result==["stopped"]
