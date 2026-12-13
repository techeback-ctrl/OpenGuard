"""Protected Windows directory creation and DACL validation for private Agent data."""
import sys
from pathlib import Path
from contextlib import contextmanager
from threading import RLock

SYSTEM = "S-1-5-18"
_OWNER_LOCK = RLock()


def current_sid():
    import win32api
    import win32con
    import win32security

    token = win32security.OpenProcessToken(win32api.GetCurrentProcess(),win32con.TOKEN_QUERY)
    try:
        return win32security.ConvertSidToStringSid(
            win32security.GetTokenInformation(token,win32security.TokenUser)[0])
    finally:
        token.Close()


@contextmanager
def own_created_objects():
    """Set only this dedicated process token's default owner to its own user.

    SQLite creates WAL/SHM itself; elevated Windows tokens may otherwise use
    Administrators as default owner. Keep the exact private DACL and restore
    the prior owner on exit. Never enable privileges or grant a new principal.
    """
    import win32api
    import win32con
    import win32security

    with _OWNER_LOCK:
        token = win32security.OpenProcessToken(win32api.GetCurrentProcess(),
                    win32con.TOKEN_QUERY | win32con.TOKEN_ADJUST_DEFAULT)
        try:
            before = win32security.GetTokenInformation(token,win32security.TokenOwner)
            user = win32security.GetTokenInformation(token,win32security.TokenUser)[0]
            win32security.SetTokenInformation(token,win32security.TokenOwner,user)
            try:
                yield
            finally:
                win32security.SetTokenInformation(token,win32security.TokenOwner,before)
        finally:
            token.Close()


def attributes(sddl):
    import pywintypes
    import win32security

    sa = pywintypes.SECURITY_ATTRIBUTES()
    sa.SECURITY_DESCRIPTOR = win32security.ConvertStringSecurityDescriptorToSecurityDescriptor(sddl,1)
    sa.bInheritHandle = False
    return sa


def safe_sid(value):
    import win32security

    sid = win32security.ConvertStringSidToSid(value)
    if win32security.ConvertSidToStringSid(sid) != value:
        raise ValueError("noncanonical SID")
    return value


def reject_reparse(path):
    import win32file

    if win32file.GetFileAttributes(str(path)) & 0x400:
        raise ValueError("reparse point is not private storage")


def verify_private(path, owner, *, directory=False):
    import win32security

    reject_reparse(path)
    info = win32security.GetNamedSecurityInfo(str(path),win32security.SE_FILE_OBJECT,
             win32security.OWNER_SECURITY_INFORMATION | win32security.DACL_SECURITY_INFORMATION)
    actual = win32security.ConvertSidToStringSid(info.GetSecurityDescriptorOwner())
    if actual not in (owner,SYSTEM):
        raise ValueError("unexpected storage owner")
    dacl = info.GetSecurityDescriptorDacl()
    if dacl is None or dacl.GetAceCount() == 0:
        raise ValueError("missing private DACL")
    control, _ = info.GetSecurityDescriptorControl()
    if directory and not control & 0x1000:
        raise ValueError("unprotected directory DACL")
    allowed = set()
    for i in range(dacl.GetAceCount()):
        (kind, _), mask, sid = dacl.GetAce(i)
        name = win32security.ConvertSidToStringSid(sid)
        if kind != 0 or name not in (owner,SYSTEM) or mask & 0x1F01FF != 0x1F01FF:
            raise ValueError("unexpected storage ACE")
        allowed.add(name)
    if allowed != {owner,SYSTEM}:
        raise ValueError("incomplete private DACL")


def private_directory(path, *, create=True):
    if sys.platform != "win32":
        raise ValueError("Windows private directory required")
    import win32file

    path = Path(path).absolute()
    owner = safe_sid(current_sid())
    reject_reparse(path.parent)
    if create is True and not path.exists():
        principals = sorted({owner,SYSTEM})
        sddl = "O:"+owner+"D:P"+"".join(f"(A;OICI;FA;;;{sid})" for sid in principals)
        win32file.CreateDirectory(str(path),attributes(sddl))
    if not path.is_dir():
        raise ValueError("private storage is not a directory")
    verify_private(path,owner,directory=True)
    return path
