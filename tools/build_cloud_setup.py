"""Compile one Windows x64 Lab installer from verified offline inputs and public TLS files."""
import argparse
import hashlib
import io
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

from agent.sync.lab_server import LabServer
from agent.sync.server_bundle import check_core_bundle
from tools import build_core_admin_kit, core_delivery, runtime_bundle
from tools.agent_bundle import safe_source, write_entry
from tools.cloud_setup.admin import HOST, PAIR

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT/"tools"/"cloud_setup"
RUNTIME = "OpenGuard-Python-Runtime.zip"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def archive(data):
    buf = io.BytesIO()
    with ZipFile(buf, "w") as zip_file:
        for name, raw in sorted(data.items()):
            write_entry(zip_file, name, raw)
    return buf.getvalue()


def constants(**values):
    return "".join(f"{name} = {value!r}\n" for name, value in values.items()).encode("ascii")


def bridges(raw, expected, revision, pin, receipt):
    core_delivery.verify_bytes(raw, expected, revision)
    files = core_delivery.members(raw)
    admin = {k: v for k, v in core_delivery.members(files[core_delivery.CORE]).items()
             if k.endswith(".py") and k.startswith(("agent/", "shared/"))}
    admin.update(safe_source(ROOT, ROOT/name) for name in build_core_admin_kit.TOOLS)
    admin["tools/__init__.py"] = b""
    admin["__main__.py"] = safe_source(ROOT, SOURCES/"admin.py")[1]
    admin["cloud_build.py"] = constants(PIN=pin, PAIR_SHA=expected, RECEIPT_SHA=receipt, REVISION=revision)
    user = core_delivery.members(files[core_delivery.UI])
    user.pop("ogk_setup_ui.py")
    user["__main__.py"] = safe_source(ROOT, SOURCES/"user.py")[1]
    user["ui_build.py"] = constants(PAYLOAD_SHA=digest(user["payload.zip"]), REVISION=revision)
    return archive(admin), archive(user)


def trusted_files(folder, pin):
    if not re.fullmatch("[a-f0-9]{64}", pin):
        raise ValueError("Independent leaf digest required")
    server = LabServer(HOST, 443, folder/"ca.pem", pin, cloud=True)
    contents = {name: (folder/name).read_bytes() for name in ("ca.pem", "server.pem")}
    check_core_bundle(server)
    if any((folder/k).read_bytes() != v for k, v in contents.items()):
        raise ValueError("Public files changed during verification")
    return contents


def automation_dll(compiler):
    folder = Path(compiler).resolve().parents[2]/"assembly"/"GAC_MSIL"/"System.Management.Automation"
    return next(folder.glob("v4.0_3.0.0.0__*/System.Management.Automation.dll"))


def route_binary(args, work):
    output = work/"DnsRoute.exe"
    sources = sorted((ROOT/"tools/dns_route").glob("*.cs"))
    subprocess.run([str(args.compiler), "/nologo", "/target:exe", "/platform:x64", "/optimize+",
                    "/codepage:65001", "/warnaserror+", "/reference:System.Windows.Forms.dll",
                    "/reference:System.ServiceProcess.dll", "/reference:"+str(automation_dll(args.compiler)),
                    "/out:"+str(output), *map(str, sources)], check=True, timeout=90)
    return output.read_bytes()


def resources(args, work):
    trust = trusted_files(args.trust.resolve(), args.pin)
    runtime = runtime_bundle.checked_file(args.runtime)
    runtime_bundle.verify(runtime, args.runtime_sha256)
    path = work/PAIR
    expected = core_delivery.build(ROOT, path, args.wheelhouse, args.revision)
    pair = path.read_bytes()
    receipt = f"{expected}  {PAIR}\n{args.runtime_sha256}  {RUNTIME}\n".encode("ascii")
    admin, user = bridges(pair, expected, args.revision, args.pin, digest(receipt))
    return dict(trust, **{"runtime.zip": runtime, "pair.zip": pair, "core.pyz": admin,
                          "ui.pyz": user, "SHA256SUMS": receipt, "DnsRoute.exe": route_binary(args, work)})


def build_info(args, data):
    core_delivery.revision_id(args.revision)
    checks = "\n".join(f'        {{"{name}", "{digest(raw)}"}},' for name, raw in data.items())
    return f'''using System.Collections.Generic;
internal static class BuildInfo {{
    internal const string Revision = "{args.revision}";
    internal const string RuntimeSha256 = "{args.runtime_sha256}";
    internal const string Pin = "{args.pin}";
    internal const string Host = "{HOST}";
    internal static readonly Dictionary<string,string> Digests = new Dictionary<string,string> {{
{checks}
    }};
}}
'''


def compile_exe(args, work, data):
    info = work/"BuildInfo.cs"
    info.write_text(build_info(args, data), encoding="ascii")
    command = [str(args.compiler), "/nologo", "/target:winexe", "/platform:x64", "/optimize+",
               "/codepage:65001", "/define:CLOUD_SETUP", "/warnaserror+",
               "/reference:System.Windows.Forms.dll", "/reference:System.Drawing.dll",
               "/reference:System.IO.Compression.dll", "/reference:System.ServiceProcess.dll",
               "/win32manifest:"+str(SOURCES/"Cloud.manifest"), "/out:"+str(work/"Cloud.exe")]
    for name, raw in data.items():
        resource = work/name
        resource.write_bytes(raw)
        command.append(f"/resource:{resource},OGK.{name}")
    command.append("/reference:"+str(automation_dll(args.compiler)))
    sources = [ROOT/"tools/release/RuntimePack.cs", ROOT/"tools/dns_route/DnsCommands.cs",
               *sorted(SOURCES.glob("*.cs")), info]
    subprocess.run(command+list(map(str, sources)), check=True, timeout=180)
    verify = [str(work/"Cloud.exe"), "--check"]
    subprocess.run(verify, cwd=work, check=True, timeout=90)
    return (work/"Cloud.exe").read_bytes()


def build(args):
    if args.output.exists() or args.output.suffix.lower() != ".exe":
        raise ValueError("Choose a new EXE path")
    with tempfile.TemporaryDirectory(prefix="ogk-cloud-") as tmp:
        work = Path(tmp)
        data = resources(args, work)
        exe = compile_exe(args, work, data)
    with args.output.open("xb") as stream:
        stream.write(exe)
    return digest(exe)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("compiler", "wheelhouse", "runtime", "trust", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    for name in ("pin", "revision", "runtime-sha256"):
        parser.add_argument("--"+name, required=True)
    print(build(parser.parse_args()))


if __name__ == "__main__":
    main()
