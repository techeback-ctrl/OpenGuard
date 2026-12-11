"""Separate Standard User, synthetic DNS and visible idle IPC only."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))

from agent.service.ipc import caller
from agent.tray.scm_client import ScmQuotaClient
from agent.dns.wire import exchange,clean_query
from dnslib import QTYPE,RCODE
from quota_probe import require,signal,denied
from tools.windows_lab_pytest import guard


def main():
    import win32security

    root,name,pipe,sid,session = sys.argv[1:]
    root = Path(root)
    require(caller()==(sid,int(session)),40)
    require(not win32security.CheckTokenMembership(None,win32security.ConvertStringSidToSid("S-1-5-32-544")),41)
    client = ScmQuotaClient(name,pipe)
    deadline = time.monotonic()+30
    while time.monotonic()<deadline:
        value = client.observe(signal(True))
        if value["mode"]=="allowed":
            break
        time.sleep(0.15)
    else:
        raise SystemExit(42)
    require(value["used_sec"]==0 and value["remaining_sec"]==180,43)
    endpoint = tuple(json.loads((root/"dns-endpoint.json").read_text(encoding="utf-8")))
    require(endpoint[0]=="127.0.0.1" and 1024<=endpoint[1]<=65535,44)
    for index,(domain,rcode) in enumerate((("ordinary.test",RCODE.NOERROR),
            ("game-01.games.test",RCODE.REFUSED),("school.test",RCODE.NOERROR))):
        client.observe(signal(True))
        require(exchange(clean_query(domain,QTYPE.A),endpoint,index==2).header.rcode==rcode,45+index)
    denied(root)
    require(client.observe(signal(False))["mode"]=="safe_stop",48)
    require(exchange(clean_query("game-01.games.test",QTYPE.A),endpoint).header.rcode==RCODE.NOERROR,49)


if __name__=="__main__":
    sys.addaudithook(guard)
    main()
