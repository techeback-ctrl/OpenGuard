"""Create or reopen an explicitly scoped DPAPI-protected key in private storage."""
import os
import re
import secrets

from agent.storage.acl import current_sid, private_directory, verify_private
from agent.storage.crypto import protect_key, unprotect_key


def load_key(directory, name, *, initialize=False):
    if not isinstance(name,str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}",name):
        raise ValueError("invalid key name")
    root = private_directory(directory)
    path = root/(name+".dpapi")
    owner = current_sid()
    if path.exists():
        verify_private(path,owner)
        with path.open("rb") as stream:
            return unprotect_key(stream.read(16385),name)
    if initialize is not True:
        raise ValueError("protected key missing")
    if any(root.glob("*.db*")):
        raise ValueError("refusing to replace missing key for existing database")
    key = secrets.token_bytes(32)
    blob = protect_key(key,name)
    with path.open("xb") as stream:
        stream.write(blob)
        stream.flush()
        os.fsync(stream.fileno())
    verify_private(path,owner)
    return key
