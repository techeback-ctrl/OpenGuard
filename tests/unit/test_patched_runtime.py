"""Only inert synthetic tar members: no vendor code is executed by unit tests."""
import io
import tarfile

import pytest

from tools import patched_runtime as candidate


def archive(tmp_path, entries):
    path=tmp_path/"fixture.tar.gz"
    with tarfile.open(path,"w:gz") as output:
        for name,kind in entries:
            item=tarfile.TarInfo(name)
            if kind=="file":
                item.size=3
                output.addfile(item,io.BytesIO(b"abc"))
            elif kind=="directory":
                item.type=tarfile.DIRTYPE
                output.addfile(item)
            else:
                item.type=tarfile.SYMTYPE
                item.linkname="../outside"
                output.addfile(item)
    return path


@pytest.mark.parametrize("entries",[
    [("python/../escape","file")],
    [("python/C:/x","file")],
    [("python/CON.py","file")],
    [("python/name.","file")],
    [("python/Lib/a","link")],
    [("python/Lib/a","file"),("python/lib/A","file")],
    [("python/Lib","file"),("python/Lib/a","file")],
    [("other/python.exe","file")],
])
def test_untrusted_tar_members_fail_before_extraction(tmp_path,entries):
    path=archive(tmp_path,entries)
    target=tmp_path/"new"
    with pytest.raises(ValueError):
        candidate.extract(path,target,candidate.digest(path),required=set())
    assert not target.exists()


def test_exact_digest_and_new_directory_required(tmp_path):
    path=archive(tmp_path,[("python","directory"),("python/Lib","directory"),
                           ("python/Lib/test.py","file")])
    target=tmp_path/"new"
    with pytest.raises(ValueError,match="digest"):
        candidate.extract(path,target,"0"*64,required=set())
    assert not target.exists()
    candidate.extract(path,target,candidate.digest(path),required=set())
    assert (target/"Lib/test.py").read_bytes()==b"abc"
    with pytest.raises(FileExistsError):
        candidate.extract(path,target,candidate.digest(path),required=set())


def test_missing_required_runtime_fails_before_writes(tmp_path):
    path=archive(tmp_path,[("python/Lib/test.py","file")])
    target=tmp_path/"new"
    with pytest.raises(ValueError,match="required"):
        candidate.extract(path,target,candidate.digest(path))
    assert not target.exists()
