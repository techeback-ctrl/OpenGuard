"""Privileged Cloud installer adapter. Only launched inside private Program Files."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HOST = "openguardkids.eback.vn"
PAIR = "OpenGuard-Kids-Core-UI-Lab.zip"
LOCK = "requirements/agent-lab-windows-amd64-cp313.lock"


def configuration(sid, session, service, host, pin):
    if (not re.fullmatch(r"S-1-5-21-(?:[0-9]{1,10}-){3}[0-9]{1,10}", sid)
            or type(session) is not int or not 0 < session < 2**31
            or not re.fullmatch(r"OpenGuardKidsLab-[0-9a-f]{32}", service)
            or host != HOST or not re.fullmatch("[0-9a-f]{64}", pin)):
        raise ValueError("Invalid Cloud Lab binding")
    return dict(version=2, service_name=service, sid=sid, session=session, host=host,
                port=443, pin=pin, domains=["school.test", "game.test"], dns_port=53)


def require_binding(config, service, sid, session, host, pin, action):
    from agent.service.domain_update import PUBLIC, RAILWAY

    stored = config["host"], config["pin"]
    target = host, pin
    migrating = stored == RAILWAY and target == PUBLIC
    if (action not in ("start", "stop", "remove") or config["service_name"] != service
            or config["identity"][0] != sid or config["cloud"] is not True
            or config["port"] != 443 or (stored != target and not migrating)
            or (action == "start" and config["identity"][1] != session)):
        raise ValueError("Core binding changed")


def unpack_wheels(raw, revision, expected, folder):
    from tools import core_delivery as package

    package.verify_bytes(raw, expected, revision)
    values = package.members(package.members(raw)[package.CORE])
    wheels = folder/"wheels"
    wheels.mkdir()
    for name, content in values.items():
        if name.startswith("wheels/"):
            with (wheels/Path(name).name).open("xb") as stream:
                stream.write(content)
    lock = folder/"agent.lock"
    with lock.open("xb") as stream:
        stream.write(values[LOCK])
    return wheels, lock


def bootstrap(base, build):
    from tools.lab_setup import provision_runtime

    # Before imports of pywin32, the native host checked the directory, token,
    # pinned payload and session. No external wheels or user-supplied paths.
    raw = (base/"Delivery"/PAIR).read_bytes()
    with tempfile.TemporaryDirectory(dir=base, prefix="wheels-") as tmp:
        wheels, lock = unpack_wheels(raw, build.REVISION, build.PAIR_SHA, Path(tmp))
        provision_runtime(base/"Installer"/"venv", wheels, lock)


def with_admin_owner(operation):
    """Restrict new Core objects to Administrators and SYSTEM, including child processes."""
    import win32api
    import win32con
    import win32security as security
    from agent.service.ipc import ADMINISTRATORS

    token = security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY |
                                      win32con.TOKEN_ADJUST_DEFAULT)
    try:
        original = security.GetTokenInformation(token, security.TokenOwner)
        group = security.ConvertStringSidToSid(ADMINISTRATORS)
        security.SetTokenInformation(token, security.TokenOwner, group)
        try:
            operation()
        finally:
            security.SetTokenInformation(token, security.TokenOwner, original)
    finally:
        token.Close()


def register(base, build, value):
    from agent.service import core_installer, ipc
    from agent.storage.keys import write_new
    from tools import integrated_core

    core_installer.require_admin()
    config = base/"Config"
    payload = json.dumps(value, separators=(",", ":")).encode("ascii")
    write_new(config/"core.json", payload, ipc.ADMINISTRATORS)
    with_admin_owner(lambda: integrated_core.install(
        base/"Core", base/"Delivery", build.RECEIPT_SHA, build.REVISION, config))


def replace_program(base, root, build):
    from agent.service import core_host
    from tools import core_stage, integrated_core

    runtime, pair, checksum = integrated_core.verified_inputs(
        base/"Delivery", build.RECEIPT_SHA, build.REVISION)
    if checksum != build.PAIR_SHA:
        raise ValueError("wrong Core delivery")
    # Stage in an empty protected directory. The live vault and first-start
    # marker stay in place under their original SYSTEM-only ACLs.
    fresh = integrated_core.new_private_directory(base/"Installer"/"Fresh")
    integrated_core.extract_runtime(runtime, fresh)
    core_stage.stage(fresh, pair, checksum, build.REVISION)
    for part in ("python", core_host.STAGE_RECEIPT):
        (fresh/part).rename(root/part)
    fresh.rmdir()
    stage = core_host.verify_stage(root)
    if stage["revision"] != build.REVISION or stage["delivery_sha256"] != checksum:
        raise ValueError("wrong Core build")


def refresh(base, build, value):
    from agent.service import core_host, core_installer

    core_installer.require_admin()
    root, actual = core_host.configuration(base/"Core"/"core.json")
    require_binding(actual, value["service_name"], value["sid"], value["session"],
                    HOST, build.PIN, "start")
    with_admin_owner(lambda: replace_program(base, root, build))


def lifecycle(base, build, value, action):
    from agent.service import core_host, core_installer
    import win32service

    core_installer.require_admin()
    path = base/"Core"/"core.json"
    root, actual = core_host.configuration(path)
    require_binding(actual, value["service_name"], value["sid"], value["session"],
                    HOST, build.PIN, action)
    if action == "start":
        stage = core_host.verify_stage(root)
        if stage["revision"] != build.REVISION or stage["delivery_sha256"] != build.PAIR_SHA:
            raise ValueError("wrong Core build")
    if action == "remove" and not registered(win32service, value["service_name"]):
        return
    python = core_host.protected_file(root/"python"/"python.exe")
    subprocess.run([str(python), "-I", "-B", "-m", "agent.service.core_installer", action,
                    "--config", str(path), "--authorized-lab"], cwd=root, stdin=subprocess.DEVNULL,
                   check=True, timeout=180)


def registered(svc, name):
    import pywintypes
    from agent.service.core_installer import manager

    with manager(svc) as db:
        try:
            handle = svc.OpenService(db, name, svc.SERVICE_QUERY_STATUS)
        except pywintypes.error as error:
            if error.winerror == 1060:
                return False
            raise
        svc.CloseServiceHandle(handle)
        return True


def protected_location():
    import ctypes
    import winreg

    if sys.platform != "win32" or not ctypes.windll.shell32.IsUserAnAdmin():
        raise PermissionError("Administrator required")
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion") as key:
        folder = winreg.QueryValueEx(key, "ProgramFilesDir")[0]
    base = Path(folder)/"OpenGuardKidsCloudLab"
    if Path(sys.argv[0]) != base/"Installer"/"core.pyz" or Path.cwd() != base:
        raise PermissionError("Trusted installer location required")
    return base


def main():
    import cloud_build as build

    base = protected_location()
    action, sid, session, name = sys.argv[1:]
    value = configuration(sid, int(session), name, HOST, build.PIN)
    if action == "prepare":
        bootstrap(base, build)
    elif action == "register":
        register(base, build, value)
    elif action == "refresh":
        refresh(base, build, value)
    else:
        lifecycle(base, build, value, action)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        raise SystemExit(2) from None
