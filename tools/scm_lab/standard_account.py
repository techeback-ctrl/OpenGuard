"""Disposable non-admin local account and real process for authorized hosted Lab."""
import ctypes
import secrets
import subprocess
import sys
import uuid
from contextlib import contextmanager
from ctypes import wintypes

import pytest


@contextmanager
def standard_account():
    import pywintypes
    import win32net
    import win32netcon
    import win32profile
    import win32security

    name = "ogklab"+uuid.uuid4().hex[:12]
    password = "A9!"+secrets.token_urlsafe(24)+"z"
    win32net.NetUserAdd(None,1,{"name":name,"password":password,"priv":win32netcon.USER_PRIV_USER,
                              "flags":win32netcon.UF_SCRIPT|win32netcon.UF_NORMAL_ACCOUNT})
    sid = None
    try:
        sid = win32security.LookupAccountName(None,name)[0]
        users = win32security.LookupAccountSid(None,win32security.ConvertStringSidToSid("S-1-5-32-545"))[0]
        try:
            win32net.NetLocalGroupAddMembers(None,users,0,[{"sid":sid}])
        except pywintypes.error as error:
            if error.winerror!=1378:
                raise
        yield name,password,win32security.ConvertSidToStringSid(sid)
    finally:
        try:
            if sid is not None:
                try:
                    win32profile.DeleteProfile(win32security.ConvertSidToStringSid(sid),None,None)
                except pywintypes.error as error:
                    if error.winerror not in (2,3):
                        raise
        finally:
            win32net.NetUserDel(None,name)


class StartupInfo(ctypes.Structure):
    _fields_ = [("cb",wintypes.DWORD),("lpReserved",wintypes.LPWSTR),
                ("lpDesktop",wintypes.LPWSTR),("lpTitle",wintypes.LPWSTR),
                *[(k,wintypes.DWORD) for k in ("dwX","dwY","dwXSize","dwYSize",
                   "dwXCountChars","dwYCountChars","dwFillAttribute","dwFlags")],
                ("wShowWindow",wintypes.WORD),("cbReserved2",wintypes.WORD),
                ("lpReserved2",ctypes.c_void_p),
                *[(k,wintypes.HANDLE) for k in ("hStdInput","hStdOutput","hStdError")]]


class ProcessInfo(ctypes.Structure):
    _fields_ = [("hProcess",wintypes.HANDLE),("hThread",wintypes.HANDLE),
                ("dwProcessId",wintypes.DWORD),("dwThreadId",wintypes.DWORD)]


def create_process(name,password,script,args):
    info, startup = ProcessInfo(),StartupInfo()
    startup.cb = ctypes.sizeof(startup)
    command = ctypes.create_unicode_buffer(subprocess.list2cmdline(
        [sys.executable,"-I",str(script),*map(str,args)]))
    advapi = ctypes.WinDLL("advapi32",use_last_error=True)
    create = advapi.CreateProcessWithLogonW
    create.argtypes = [wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.DWORD,
                       wintypes.LPCWSTR,wintypes.LPWSTR,wintypes.DWORD,ctypes.c_void_p,
                       wintypes.LPCWSTR,ctypes.POINTER(StartupInfo),ctypes.POINTER(ProcessInfo)]
    create.restype = wintypes.BOOL
    # Load the distinct user's profile for positive DPAPI control. Password is
    # passed in memory, never in a command line, log, config, or result.
    if not create(name,".",password,1,sys.executable,command,0x08000000,None,
                  str(script.parent),ctypes.byref(startup),ctypes.byref(info)):
        raise OSError(ctypes.get_last_error(),"standard account launch failed")
    return info


@contextmanager
def user_process(account,script,args):
    import win32api
    import win32event
    import win32process

    info = create_process(account[0],account[1],script,args)
    try:
        yield info.hProcess
    finally:
        try:
            if win32event.WaitForSingleObject(info.hProcess,0)!=0:
                win32api.TerminateProcess(info.hProcess,1)
                win32event.WaitForSingleObject(info.hProcess,5000)
        finally:
            win32api.CloseHandle(info.hThread)
            win32api.CloseHandle(info.hProcess)


def wait_success(handle,timeout=60):
    import win32event
    import win32process

    if win32event.WaitForSingleObject(handle,timeout*1000)!=0:
        pytest.fail("standard-user probe timed out",pytrace=False)
    code = win32process.GetExitCodeProcess(handle)
    if code!=0:
        pytest.fail(f"standard-user probe failed at stage {code}",pytrace=False)
