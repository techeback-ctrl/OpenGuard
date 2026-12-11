"""Actual Windows nslookup to the isolated DNS Lab port, no system DNS change."""
import os
import subprocess
import sys

import pytest

from dns_fixture import dns_lab

pytestmark = pytest.mark.skipif(sys.platform!="win32" or os.getenv("OGK_WINDOWS_LAB")!="1"
    or os.getenv("GITHUB_ACTIONS")!="true",reason="explicit hosted Windows DNS Lab")


@pytest.mark.parametrize("name,target",[("www.google.com","forcesafesearch.google.com"),
    ("www.bing.com","strict.bing.com")])
def test_nslookup_safesearch_cname(name,target):
    trace = []
    with dns_lab(trace=trace) as (endpoint,proxy,resolver,state):
        result = subprocess.run(["nslookup",f"-port={endpoint[1]}","-vc","-nosearch",
                                 "-timeout=2","-retry=1","-type=CNAME",name+".","127.0.0.1"],
                                capture_output=True,text=True,timeout=15,errors="replace")
        assert result.returncode==0, "nslookup failed"
        assert target in result.stdout.lower(), (result.stdout,result.stderr,trace)
        assert any(row[0].lower()==name+"." and row[1]==5 and row[2] and row[3]==0 for row in trace)
        print("nslookup verified synthetic CNAME "+name+" -> "+target,flush=True)
