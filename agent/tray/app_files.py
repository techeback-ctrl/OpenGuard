"""Local executable verification shared by the picker and the application guard."""
import hashlib
import os
import stat

from agent.policy.app_rules import NAME
from agent.sync.lab_config import checked_stat, existing_directory, local_path

MAX_ENTRIES = 1600
MAX_EXE_BYTES = 512 * 1024 * 1024


def local_file(path, limit):
    path = local_path(path)
    if not all(existing_directory(parent) for parent in reversed(path.parents)):
        raise ValueError("local application directory required")
    info = checked_stat(path)
    if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= limit:
        raise ValueError("unsupported application file")
    return info


def same_file_version(before, after):
    return (os.path.samestat(before, after) and before.st_size == after.st_size
            and before.st_mtime_ns == after.st_mtime_ns)


def executable_identity(path, current, *, progress=None):
    if not current() or not NAME.fullmatch(path.name):
        return None
    try:
        before = local_file(path, MAX_EXE_BYTES)
        with path.open("rb") as stream:
            if not same_file_version(before, os.fstat(stream.fileno())) or stream.read(2) != b"MZ":
                return None
            digest, size = hashlib.sha256(b"MZ"), 2
            if progress and same_file_version(before, progress["version"]):
                digest, size = progress["digest"], progress["size"]
                stream.seek(size)
            while size < before.st_size and current():
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    return None
                size += len(chunk)
                if size > before.st_size:
                    return None
                digest.update(chunk)
            if not same_file_version(before, os.fstat(stream.fileno())):
                return None
        if progress is not None:
            progress.update(version=before, digest=digest, size=size)
        if size == before.st_size and current() and same_file_version(before, local_file(path, MAX_EXE_BYTES)):
            return {"name": path.name, "sha256": digest.hexdigest()}
    except (OSError, ValueError):
        pass
    return None
