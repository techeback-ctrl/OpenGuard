"""Inert archive tests for the separate runtime producer/consumer boundary."""
import json

import pytest

from tools import runtime_bundle as runtime
from tools import runtime_handoff as handoff
from test_runtime_bundle import fixture

REV = "a"*40


@pytest.fixture
def exchange(tmp_path):
    source=tmp_path/"producer"
    source.mkdir()
    (source/handoff.ARCHIVE).write_bytes(fixture())
    destination=tmp_path/"consumer"
    destination.mkdir()
    result=handoff.produce(source,REV)
    return source,destination,result


def accept(exchange,revision=REV,**changes):
    source,destination,receipt=exchange
    return handoff.accept(source,destination,revision,
                          changes.get("receipt_sha",receipt["receipt_sha256"]),
                          changes.get("runtime_sha",receipt["runtime_sha256"]))


def test_runtime_handoff_is_revision_bound_and_exact(exchange):
    source,destination,receipt=exchange
    accept(exchange)
    assert {path.name for path in destination.iterdir()}=={handoff.ARCHIVE,handoff.RECEIPT}
    for name in (handoff.ARCHIVE,handoff.RECEIPT):
        assert (destination/name).read_bytes()==(source/name).read_bytes()
    data=json.loads((destination/handoff.RECEIPT).read_bytes())
    assert data["source_revision"]==REV
    assert data["runtime_sha256"]==receipt["runtime_sha256"]
    assert data["runtime"]==runtime.metadata()


@pytest.mark.parametrize("change",["runtime","receipt","revision","digest","extra","missing"])
def test_invalid_handoff_writes_nothing(exchange,change):
    source,destination,receipt=exchange
    revision=REV
    kwargs={}
    if change=="runtime":
        with (source/handoff.ARCHIVE).open("ab") as stream:
            stream.write(b"changed")
    elif change=="receipt":
        with (source/handoff.RECEIPT).open("ab") as stream:
            stream.write(b"changed")
    elif change=="revision":
        revision="b"*40
    elif change=="digest":
        kwargs["runtime_sha"]="0"*64
    elif change=="extra":
        (source/"unexpected.exe").write_bytes(b"inert")
    elif change=="missing":
        (source/handoff.ARCHIVE).unlink()
    with pytest.raises((ValueError,OSError)):
        accept(exchange,revision,**kwargs)
    assert not list(destination.iterdir())


def test_receipt_cannot_be_rebound_by_rehashing(exchange):
    source,destination,receipt=exchange
    path=source/handoff.RECEIPT
    data=json.loads(path.read_bytes())
    data["runtime"]["production_release_allowed"]=True
    changed=json.dumps(data,sort_keys=True).encode()
    path.write_bytes(changed)
    with pytest.raises(ValueError):
        accept(exchange,receipt_sha=runtime.digest(changed))
    assert not list(destination.iterdir())


@pytest.mark.parametrize("name",["ARCHIVE","RECEIPT"])
def test_existing_delivery_file_is_never_overwritten(exchange,name):
    _,destination,_=exchange
    target=destination/getattr(handoff,name)
    target.write_bytes(b"existing")
    with pytest.raises(FileExistsError):
        accept(exchange)
    assert target.read_bytes()==b"existing"
    assert list(destination.iterdir())==[target]


def test_producer_rejects_existing_receipt(exchange):
    source,_,_=exchange
    with pytest.raises(FileExistsError):
        handoff.produce(source,REV)

def test_release_workflow_has_separate_hosted_runtime_and_builder_jobs():
    from pathlib import Path

    workflow=(Path(__file__).resolve().parents[2]/".github/workflows/release-candidate.yml").read_text()
    producer=workflow.split("\n  runtime-provision:\n",1)[1].split("\n  windows-delivery:\n",1)[0]
    builder=workflow.split("\n  windows-delivery:\n",1)[1].split("\n  isolated-lan:\n",1)[0]
    assert "runs-on: windows-2022" in producer and "runs-on: windows-2022" in builder
    assert "gh attestation verify $archive --repo astral-sh/python-build-standalone" in producer
    assert "Start-Process -FilePath $vendor" not in producer
    assert producer.index("gh attestation verify") < producer.index("tools.runtime_bundle --archive")
    assert "Start-Process -FilePath $vendor" not in builder and "Invoke-WebRequest" not in builder
    assert "needs: runtime-provision" in builder
    assert "tools.runtime_handoff accept" in builder
    assert "needs.runtime-provision.outputs.runtime_sha256" in builder
    assert "needs.runtime-provision.outputs.receipt_sha256" in builder
    assert builder.count("Build-PythonEvidence.ps1 -Mode Verify")==3
    assert builder.index("tools.runtime_handoff accept")<builder.index("tools.build_windows_setup")
    assert builder.index("server_package_smoke.py")<builder.index("Upload unsigned release candidate")
