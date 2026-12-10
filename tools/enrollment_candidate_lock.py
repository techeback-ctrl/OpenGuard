"""Resolve only the explicit Linux lab candidate wheels before isolated tests.

No application data or secrets are sent. Registry digests are candidates, not
independent provenance verification or release approval.
"""
import json
import pathlib
import urllib.request

from packaging.tags import sys_tags
from packaging.utils import parse_wheel_filename

CANDIDATES = {"cryptography": "51.0.1", "cffi": "2.1.1", "pycparser": "3.0"}


def json_request(url, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(url, data=data,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def select_wheel(name, version, ranks):
    registry = json_request(f"https://pypi.org/pypi/{name}/{version}/json")
    assert registry["info"]["version"] == version
    candidates = []
    for item in registry["urls"]:
        if item["yanked"] or item["packagetype"] != "bdist_wheel":
            continue
        _, _, _, tags = parse_wheel_filename(item["filename"])
        supported = [ranks[tag] for tag in tags if tag in ranks]
        if supported:
            candidates.append((min(supported), item["filename"], item["digests"]["sha256"]))
    if not candidates:
        raise RuntimeError(f"No compatible wheel: {name}")
    _, filename, sha = min(candidates)
    print(f"OGK_WHEEL {filename} {sha}")
    return f"{name}=={version} --hash=sha256:{sha}"


def main():
    ranks = {tag: i for i, tag in enumerate(sys_tags())}
    queries = [{"package": {"ecosystem": "PyPI", "name": name}, "version": version}
               for name, version in CANDIDATES.items()]
    result = json_request("https://api.osv.dev/v1/querybatch", {"queries": queries})
    if len(result["results"]) != len(queries) or any(x.get("vulns") for x in result["results"]):
        raise RuntimeError("Candidate advisory screening failed")
    print("OGK_OSV 3 candidate packages: no returned matches")
    lines = [select_wheel(name, version, ranks) for name, version in CANDIDATES.items()]
    base = pathlib.Path("docs/evidence/t002-network-transport/server/runtime/requirements.lock")
    pathlib.Path("/tmp/ogk-enrollment-candidate.lock").write_text(
        base.read_text() + "\n" + "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
