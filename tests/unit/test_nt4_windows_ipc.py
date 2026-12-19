"""NT4 native named-pipe acceptance; synthetic policy, no desktop or SCM claim."""
import json
import os
import subprocess
import sys
from unittest.mock import Mock

import pytest
from agent.policy.app_controller import AppController
from agent.policy.app_rules import AppIdentity
from agent.service.block_notices import NoticeStore
from agent.service.ipc import caller
from agent.service.request_ipc import RequestReportPipe, RequestPipeClient
from agent.tray.block_notice import notice_text
from agent.tray.scm_client import ScmQuotaClient
from test_dns_activity_scope import owned_dns
from test_nt4_integration import query
from test_quota_engine import BASE, command
from test_windows_native import running_pipe, name, dedicated_process_owner

pytestmark = pytest.mark.skipif(
    sys.platform != "win32" or os.getenv("OGK_WINDOWS_LAB") != "1",
    reason="explicit Windows synthetic Lab only")


def server(lab, pipe, principal):
    lab.service.notices = NoticeStore()
    channel = RequestReportPipe(pipe, *principal, lambda _: None, Mock())
    channel.read_block_notice = lab.service.read_block_notice
    return channel


def tray(pipe, pid):
    return ScmQuotaClient("OpenGuardKidsLab-" + pipe.rsplit("-", 1)[1],
                          pipe, lookup=lambda _: pid, confirmed=lambda: pid)


def test_A07_native_app(owned_dns):
    lab = owned_dns
    pipe = name()
    channel = server(lab, pipe, caller())
    lab.service.app_controller = AppController(lab.service._app_decision, synthetic=True)
    command(lab.engine, "lock", BASE + lab.clock.tick)
    identity = AppIdentity("ordinary.exe", "b"*64, "ordinary")
    assert lab.service.lab_application_admission(identity).state == "launch_denied"
    with running_pipe(channel):
        code = ("import json; from agent.service.request_ipc import RequestPipeClient; "
                f"print(json.dumps(RequestPipeClient({pipe!r},{os.getpid()}).read_notice()))")
        result = subprocess.run([sys.executable, "-c", code], capture_output=True,
                                text=True, timeout=15, check=True)
        value = json.loads(result.stdout)["notice"]
        assert value == {"kind": "app", "subject": "ordinary.exe", "reason": "manual"}
        assert notice_text(value) == ("Đã chặn ứng dụng: ordinary.exe",
                                     "Khóa thủ công đang có hiệu lực.",
                                     "Luật do phụ huynh đặt.")
        assert tray(pipe, os.getpid()).read_notice()["notice"] == value


def test_A07_native_dns_and_revocation(owned_dns):
    lab = owned_dns
    pipe = name()
    channel = server(lab, pipe, caller())
    with running_pipe(channel):
        client = tray(pipe, os.getpid())
        assert query(lab, "game.test") == 5
        value = client.read_notice()["notice"]
        assert value == {"kind": "domain", "subject": "game.test", "reason": "block_parent"}
        assert notice_text(value)[2] == "Luật do phụ huynh đặt."
        assert not lab.service.notices.publish(value, lab.service._notice_scope())
        lab.quota.clear("session_transition")
        assert client.read_notice() == {"notice": None}


def test_A07_native_identity_denial(owned_dns):
    lab = owned_dns
    pipe = name()
    user, session = caller()
    channel = server(lab, pipe, (user, session + 1))
    assert query(lab, "game.test") == 5
    with running_pipe(channel):
        assert RequestPipeClient(pipe, os.getpid()).read_notice() == {"notice": None}
        assert RequestPipeClient(pipe, os.getpid()+1000).read_notice() == {"notice": None}
        assert channel.dispatch({"operation": "block_notice"},
                                ("S-1-5-18", session)) == {"notice": None}
