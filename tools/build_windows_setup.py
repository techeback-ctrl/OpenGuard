"""Build native x64 Standard User UI bootstrap from the exact verified paired delivery."""
import argparse
import hashlib
import subprocess
from pathlib import Path

from tools import core_delivery

ROOT = Path(__file__).resolve().parents[1]


def compile_setup(delivery, expected, revision, output, compiler, work, runtime=None):
    raw = Path(delivery).read_bytes()
    core_delivery.verify_bytes(raw, expected, revision)
    ui = core_delivery.members(raw)[core_delivery.UI]
    runtime_sha = ""
    if runtime is not None:
        from tools import runtime_bundle
        packed = Path(runtime).read_bytes()
        runtime_sha = runtime_bundle.digest(packed)
        runtime_bundle.verify(packed, runtime_sha)
    work = Path(work)
    work.mkdir(exist_ok=False)
    payload = work/"payload.pyz"
    payload.write_bytes(ui)
    info = work/"BuildInfo.cs"
    info.write_text('internal static class BuildInfo {\n'
                    f'    internal const string Revision = "{revision}";\n'
                    f'    internal const string UiSha256 = "{hashlib.sha256(ui).hexdigest()}";\n'
                    f'    internal const string RuntimeSha256 = "{runtime_sha}";\n'
                    '}\n', encoding="ascii")
    if Path(output).exists():
        raise FileExistsError("setup already exists")
    command = [str(compiler), "/nologo", "/codepage:65001", "/target:winexe", "/platform:x64", "/optimize+",
               "/reference:System.Windows.Forms.dll", "/reference:System.Drawing.dll",
               "/reference:System.IO.Compression.dll", "/reference:System.IO.Compression.FileSystem.dll",
               "/win32manifest:"+str(ROOT/"tools/release/Setup.manifest"),
               "/resource:"+str(payload)+",OGK.UI.pyz", "/out:"+str(output),
               str(ROOT/"tools/release/Setup.cs"), str(ROOT/"tools/release/RuntimePack.cs"), str(info)]
    subprocess.run(command, check=True, timeout=120)
    return hashlib.sha256(Path(output).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("delivery", "output", "compiler", "work"):
        parser.add_argument("--"+name, required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--runtime", type=Path)
    args = parser.parse_args()
    print(compile_setup(args.delivery, args.sha256, args.revision, args.output, args.compiler, args.work, args.runtime))


if __name__ == "__main__":
    main()
