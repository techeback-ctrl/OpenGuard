"""One Edge native message per process. No tab, URL, hostname or credential fields."""
import json
import os
from pathlib import Path
import struct
import sys

from agent.service.ipc import service_pipe
from agent.service.setup_ipc import SetupClient
from agent.tray.child_dashboard import dashboard_clients, require_standard_user
from agent.tray.scm_client import running_pid
from agent.tray.time_request import request_time
from shared.commands import decode_message

ORIGIN = "chrome-extension://cmamjkpkhhicikcmjfkbnmodlplgfnce/"
RESULTS = {"quota", "accepted", "pending", "offline", "busy", "uncertain", "rejected"}


def respond(op, status, client):
    state = status()
    if state.get("quota") is True:
        if op == "check" and state.get("recent") is True:
            return "quota"
        if op == "extra_time":
            return request_time(client, lambda: status().get("quota") is True)
    return "unavailable"


def handle(op):
    require_standard_user()
    base = Path(os.environ["LOCALAPPDATA"]) / "OpenGuardKidsCloudLab"
    with (base / "service.txt").open(encoding="ascii") as marker:
        service = marker.read(101)
    pipe = service_pipe(service)
    pid = running_pid(service)
    if not pid:
        return "unavailable"

    def current():
        return running_pid(service) == pid

    channel = SetupClient(pipe + "-setup", pid, before_send=current)

    def status():
        value = channel.exchange({"operation": "web_notice"})
        if current() and isinstance(value, dict) and set(value) == {"quota", "recent"}:
            return value
        return {}

    requests = dashboard_clients(service, pid).requests if op == "extra_time" else None
    return respond(op, status, requests)


def serve(source, dest, origin, handler=handle):
    status = "unavailable"
    try:
        size, = struct.unpack("<I", source.read(4))
        if origin == ORIGIN and 0 < size <= 64:
            raw = source.read(size)
            message = decode_message(raw.decode("utf-8"))
            if len(raw) == size and message in ({"op":"check"}, {"op":"extra_time"}):
                result = handler(message["op"])
                if result in RESULTS:
                    status = result
    except Exception:
        # The native channel must never receive Python diagnostics or device details.
        pass
    raw = json.dumps({"status":status}).encode("ascii")
    dest.write(struct.pack("<I", len(raw)) + raw)
    dest.flush()


if __name__ == "__main__":
    serve(sys.stdin.buffer, sys.stdout.buffer, sys.argv[1] if len(sys.argv) == 2 else "")
