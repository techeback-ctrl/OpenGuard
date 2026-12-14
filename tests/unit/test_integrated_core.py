"""Exercise integrated sequencing without installing or impersonating LocalSystem."""
from unittest.mock import Mock

import pytest

from tools import integrated_core as install


@pytest.fixture
def operations(monkeypatch,tmp_path):
    calls=[]
    root=tmp_path/"core"
    python=root/"python"/"python.exe"
    def record(name,value=None):
        def call(*args):
            calls.append(name)
            return value
        return Mock(side_effect=call)
    prepare=record("prepare",python)
    stage=record("stage")
    register=record("register")
    monkeypatch.setattr(install,"prepare",prepare)
    monkeypatch.setattr(install.core_stage,"stage",stage)
    monkeypatch.setattr(install,"register",register)
    return root,calls,prepare,stage,register


def sequence(root):
    return install.sequence(root,b"runtime","pair.zip","a"*64,"b"*40,b"config",{"ca.pem":b"ca"})


def test_registration_is_last_and_does_not_start(operations):
    root,calls,prepare,stage,register=operations
    assert sequence(root)==root/"python"/"python.exe"
    assert calls==["prepare","stage","register"]
    register.assert_called_once_with(root/"python"/"python.exe",root)


@pytest.mark.parametrize("index",[2,3,4])
def test_failed_step_never_proceeds_to_next(operations,index):
    root,calls,*_=operations
    operations[index].side_effect=OSError("fixture failure")
    with pytest.raises(OSError):
        sequence(root)
    assert calls==["prepare","stage","register"][:index-2]


def test_admin_guard_precedes_package_reads(monkeypatch,tmp_path):
    read=Mock()
    monkeypatch.setattr(install.core_installer,"require_admin",Mock(side_effect=PermissionError))
    monkeypatch.setattr(install,"verified_inputs",read)
    with pytest.raises(PermissionError):
        install.install(tmp_path/"core",tmp_path,"a"*64,"b"*40,tmp_path)
    read.assert_not_called()


def test_existing_root_is_not_reinstalled(monkeypatch,tmp_path):
    read=Mock()
    monkeypatch.setattr(install.core_installer,"require_admin",lambda:None)
    monkeypatch.setattr(install.core_host,"protected_directory",lambda path:path)
    monkeypatch.setattr(install,"verified_inputs",read)
    with pytest.raises(FileExistsError):
        install.install(tmp_path,tmp_path,"a"*64,"b"*40,tmp_path)
    read.assert_not_called()

def test_receipt_mismatch_prevents_archive_reads(monkeypatch,tmp_path):
    read=Mock(return_value=b"invalid receipt")
    monkeypatch.setattr(install.core_host,"protected_directory",lambda p:p)
    monkeypatch.setattr(install,"read_bounded",read)
    with pytest.raises(ValueError,match="checksum receipt mismatch"):
        install.verified_inputs(tmp_path,"0"*64,"b"*40)
    read.assert_called_once_with(tmp_path/"SHA256SUMS",32768)


def test_input_validation_occurs_before_any_root_creation(monkeypatch,tmp_path):
    monkeypatch.setattr(install.core_installer,"require_admin",lambda:None)
    monkeypatch.setattr(install.core_host,"protected_directory",lambda p:p)
    monkeypatch.setattr(install,"verified_inputs",Mock(return_value=(b"runtime",tmp_path/"pair.zip","a"*64)))
    monkeypatch.setattr(install,"config_inputs",Mock(side_effect=ValueError("unapproved scope")))
    sequence=Mock()
    monkeypatch.setattr(install,"sequence",sequence)
    target=tmp_path/"core"
    with pytest.raises(ValueError,match="unapproved scope"):
        install.install(target,tmp_path,"a"*64,"b"*40,tmp_path)
    assert not target.exists()
    sequence.assert_not_called()
