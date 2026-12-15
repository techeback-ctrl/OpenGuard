"""Pinned upstream source notices; independent legal review remains required."""
import hashlib
import json
from pathlib import Path

# Exact Git blob IDs from Astral release 20261211; retain the complete notice set.
SOURCE_COMMIT = "8e4de408f39222dad5101bdc04cf8bab9e8e49b5"
PINNED = {
    "LICENSE": "a612ad9813b006ce81d1ee438dd784da99a54007",
    "LICENSE.bdb.txt": "0601b45e01c6bda505d9d6697c77a28edf378722",
    "LICENSE.bzip2.txt": "a5c4cdbc3f5e894f765d903f3c5939d7aa009615",
    "LICENSE.cpython.txt": "1007a80520a7ff53a8dd5d8847bd4c0a34d46442",
    "LICENSE.expat.txt": "ce9e5939291e45f9633f540efc6ae58a26c041ef",
    "LICENSE.fontconfig.txt": "cd5fca1a03b03a815bfb8c4e8ea40a022b38507d",
    "LICENSE.freetype.txt": "b9e8cbd66ffff526113350953f4a2f4252a92f49",
    "LICENSE.libX11.txt": "b065516e4437c493f9cbf32cc7d15db60f68bc74",
    "LICENSE.libXau.txt": "64492ad8091f917787b14f12ba236e56de7addd2",
    "LICENSE.libXft.txt": "e506314ae848bec9da14fd7cd461ba27ac1f6a53",
    "LICENSE.libXrender.txt": "7316ea6cb7618512e9bf6fac5b0d592f352e1c6e",
    "LICENSE.libedit.txt": "52c8707dc590da3ef3b8a487475e4fe0b191f976",
    "LICENSE.libffi.txt": "acb2f7a07d7c5093f258ce7f6e8711fa63e68747",
    "LICENSE.liblzma.txt": "2d7885199716b722b52832f73fa75285459b08ae",
    "LICENSE.libuuid.txt": "ec87a77f17f3f9415bd05ae1fb21c6009765f8b1",
    "LICENSE.libxcb.txt": "54bfbe5b02074d0c276959c9140072ccba0dc670",
    "LICENSE.mpdecimal.txt": "c7688a928cd5292e5c2a729431fab7b30fd44a05",
    "LICENSE.ncurses.txt": "3a229753681327c4089d8fdaf9293658c7befe4a",
    "LICENSE.openssl-3.txt": "49cc83d2ee29d13453188217f0e4edd70c7f842f",
    "LICENSE.sqlite.txt": "68b36ebd1990e92998ca64a30af0a726357ebdea",
    "LICENSE.tcl.txt": "d8049cd9e7ca055f7e584a76f88861a294b30c9c",
    "LICENSE.tix.txt": "5323a3fc39f6c196065fc49803b6777410b02c92",
    "LICENSE.zlib-ng.txt": "e866d7ac18620a2229727e3a0512ab688176cbd8",
    "LICENSE.zlib.txt": "b7a69d058e616651eae27b3f90c0b7fd36c099b2",
    "LICENSE.zstd.txt": "75800288cc243f164b9d130f125e2ffae28f8e39",
    "python-licenses.rst": "cfc2a2335573b7a9e93a3b5266737081e1deef2a",
}


def git_blob_id(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def verified_notices(root):
    root = Path(root)
    if {p.name for p in root.iterdir()} != set(PINNED):
        raise ValueError("upstream notice inventory mismatch")
    result = {}
    for name, expected in PINNED.items():
        path = root/name
        if not path.is_file() or path.is_symlink() or path.stat().st_size > 1024*1024:
            raise ValueError("invalid upstream notice file")
        raw = path.read_bytes()
        if git_blob_id(raw) != expected:
            raise ValueError("upstream notice blob mismatch")
        result["licenses/"+name] = raw
    return result


if __name__ == "__main__":
    print(json.dumps(PINNED, sort_keys=True))
