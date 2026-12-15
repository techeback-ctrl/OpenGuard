"""Runtime archive checks use inert bytes; vendor/native validation belongs to CI."""
import io
import json
from zipfile import ZipFile

import pytest

from tools import runtime_bundle as runtime
from tools.agent_bundle import write_entry


def fixture(extra=None, remove=None):
    data = {name: b"fixture" for name in runtime.REQUIRED}
    data.update({"Lib/ensurepip/_bundled/pip-26.2.2-py3-none-any.whl": b"wheel",
                 "tcl/tcl8.6/init.tcl": b"fixture", runtime.INFO: json.dumps(runtime.metadata()).encode(),
                 runtime.ATTESTATION: b'[{"fixture":true}]'})
    data.update(extra or {})
    if remove:
        data.pop(remove)
    output = io.BytesIO()
    with ZipFile(output,"w") as archive:
        for name, raw in sorted(data.items()):
            write_entry(archive,name,raw)
    return output.getvalue()


def verify(raw):
    return runtime.verify(raw,runtime.digest(raw))


def test_complete_runtime_is_bound_to_digest():
    raw = fixture()
    assert runtime.REQUIRED <= verify(raw).keys()
    with pytest.raises(ValueError,match="SHA-256"):
        runtime.verify(raw,"0"*64)


@pytest.mark.parametrize("name",["../python.exe","Lib/../python.exe","Lib/CON.py",
                                  "Lib/site-packages/user.py","Lib/a.pth","Lib/x.py:stream",
                                  "Lib/x.","DLLs/../other.dll","Scripts/pip.exe",
                                  "Python.exe","Lib/__pycache__/a.pyc"])
def test_unexpected_runtime_name_is_rejected(name):
    with pytest.raises(ValueError,match="entries"):
        verify(fixture({name:b"inert"}))


@pytest.mark.parametrize("name",["python.exe","Lib/venv/__init__.py","LICENSE.txt","DLLs/_tkinter.pyd"])
def test_incomplete_runtime_is_rejected(name):
    with pytest.raises(ValueError,match="entries"):
        verify(fixture(remove=name))


def test_runtime_cannot_claim_security_current():
    value = {**runtime.metadata(),"security_current":True}
    with pytest.raises(ValueError,match="metadata"):
        verify(fixture({runtime.INFO:json.dumps(value).encode()}))


def test_patched_runtime_pins_source_and_retains_notices():
    from tools import patched_runtime, runtime_licenses

    value = runtime.metadata()
    assert value["version"] == "3.13.18"
    assert value["upstream_archive_sha256"] == patched_runtime.SHA256
    assert value["upstream_repository"] == patched_runtime.REPOSITORY
    assert value["production_release_allowed"] is False
    assert runtime_licenses.PINNED.keys() == {
        name.split("/", 1)[1] for name in verify(fixture()) if name.startswith("licenses/")
    }
    for name in (runtime.ATTESTATION, "licenses/LICENSE.cpython.txt"):
        with pytest.raises(ValueError, match="entries"):
            verify(fixture(remove=name))


def test_previous_psf_metadata_is_refused():
    value = {**runtime.metadata(), "version": "3.13.17"}
    with pytest.raises(ValueError, match="metadata"):
        verify(fixture({runtime.INFO: json.dumps(value).encode()}))


def test_notice_blob_digest_and_inventory(tmp_path, monkeypatch):
    from tools import runtime_licenses

    raw = b"inert notice"
    monkeypatch.setattr(runtime_licenses, "PINNED", {"LICENSE": runtime_licenses.git_blob_id(raw)})
    path = tmp_path/"LICENSE"
    path.write_bytes(raw)
    assert runtime_licenses.verified_notices(tmp_path) == {"licenses/LICENSE": raw}
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="blob mismatch"):
        runtime_licenses.verified_notices(tmp_path)
