"""Generate a disposable Windows cross-platform lab lock from exact candidate versions.

Only platform-specific wheels and tzdata are new selections. Existing hashes
are retained for universal artifacts and pywin32. Registry match isn't approval.
"""
import json
from pathlib import Path
from urllib.request import urlopen

from packaging.tags import sys_tags
from packaging.utils import parse_wheel_filename

ROOT = Path("docs/evidence")
BASE = ROOT / "t002-network-transport"
REPLACE = {"pydantic-core", "cffi", "cryptography", "sqlalchemy"}
INPUTS = [BASE/"server/runtime/requirements.lock",
          BASE/"agent/runtime/requirements.lock",
          ROOT/"device-enrollment/requirements-linux-cp313.lock"]


def candidate(name, version):
    url = f"https://pypi.org/pypi/{name}/{version}/json"
    with urlopen(url, timeout=20) as response:
        data = json.load(response)
    priority = {tag:i for i,tag in enumerate(sys_tags())}
    choices = []
    for entry in data["urls"]:
        if entry["yanked"] or not entry["filename"].endswith(".whl"):
            continue
        _, _, _, tags = parse_wheel_filename(entry["filename"])
        ranks = [priority[t] for t in tags if t in priority]
        if ranks:
            choices.append((min(ranks),entry["filename"],entry["digests"]["sha256"]))
    if not choices:
        raise RuntimeError("no compatible exact-version wheel: "+name)
    _, filename, digest = min(choices)
    print(f"registry candidate {filename} sha256={digest}")
    return f"{name}=={version} --hash=sha256:{digest}"


def main(output):
    pins = {}
    for path in INPUTS:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            pair = line.split()[0]
            name, version = pair.split("==")
            if name in pins and pins[name].split()[0] != pair:
                raise RuntimeError("conflicting inherited version")
            pins[name] = candidate(name,version) if name in REPLACE else line
    pins["tzdata"] = candidate("tzdata","2025.2")
    output.write_text("\n".join(pins[name] for name in sorted(pins))+"\n",encoding="utf-8")


if __name__ == "__main__":
    import sys
    main(Path(sys.argv[1]))
