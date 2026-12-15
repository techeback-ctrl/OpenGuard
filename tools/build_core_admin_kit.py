"""Assemble administrator-reviewed staging sources from a verified paired Core/UI package."""
import argparse
from pathlib import Path

from tools import core_delivery
from tools.agent_bundle import safe_source, write_bundle

TOOLS = ("tools/core_stage.py", "tools/core_delivery.py", "tools/agent_bundle.py",
         "tools/lab_setup.py", "tools/lab_setup_layout.py", "tools/runtime_bundle.py",
         "tools/patched_runtime.py", "tools/runtime_licenses.py", "tools/integrated_core.py")
KIND = "windows-core-admin-stage-toolkit"


def build(root, package, expected, revision, destination):
    raw = Path(package).read_bytes()
    core_delivery.verify_bytes(raw, expected, revision)
    data = core_delivery.members(core_delivery.members(raw)[core_delivery.CORE])
    data.pop("MANIFEST.json")
    data.update(safe_source(root, root/path) for path in TOOLS)
    data["tools/__init__.py"] = b""
    with Path(destination).open("xb") as stream:
        write_bundle(stream, data, KIND)
    return core_delivery.digest(Path(destination).read_bytes())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(build(Path(__file__).resolve().parents[1], args.package, args.sha256, args.revision, args.output))


if __name__ == "__main__":
    main()
