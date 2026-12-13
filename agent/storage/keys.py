"""Create or reopen an explicitly scoped DPAPI-protected key in private storage."""
import re
import secrets

from agent.storage.acl import SYSTEM, attributes, current_sid, private_directory, verify_private
from agent.storage.crypto import protect_key, unprotect_key


def load_key(directory, name, *, initialize=False):
    if not isinstance(name,str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,39}",name):
        raise ValueError("invalid key name")
    root = private_directory(directory, create=initialize)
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
    write_new(path,blob,owner)
    verify_private(path,owner)
    return key

def write_new(path,blob,owner):
    import win32con
    import win32file

    sddl = "O:"+owner+"D:P"+"".join(f"(A;;FA;;;{sid})" for sid in sorted({owner,SYSTEM}))
    handle = win32file.CreateFile(str(path),win32con.GENERIC_WRITE,0,attributes(sddl),
                                  win32con.CREATE_NEW,win32con.FILE_ATTRIBUTE_NORMAL,None)
    try:
        result, count = win32file.WriteFile(handle,blob)
        if result != 0 or count != len(blob):
            raise ValueError("incomplete protected key write")
        win32file.FlushFileBuffers(handle)
    finally:
        handle.Close()
