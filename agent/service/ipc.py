"""Local read-only named-pipe protocol with Windows SID and session verification."""
import ctypes
import json
import os
import re
import threading
import time
from ctypes import wintypes

from agent.storage.acl import SYSTEM, attributes, current_sid, safe_sid
from shared.commands import decode_message

REQUEST_MAX = 1024
ADMINISTRATORS = "S-1-5-32-544"
REPLY_MAX = 131072
CLIENT_ACCESS = 0x120183  # data read/write, attributes, READ_CONTROL, SYNCHRONIZE
UNAVAILABLE = {"status":"unavailable","report":None,"last_success":None,"local_pending":None}


def service_pipe(name):
    """Single Lab service binding shared by Core and both standard-user clients."""
    if not isinstance(name, str) or not re.fullmatch(r"OpenGuardKidsLab(?:-[a-f0-9]{32})?", name):
        raise ValueError("explicit OGK Lab service name required")
    return "ogk-report-" + (name.partition("-")[2] or "lab")


def pipe_name(name):
    if not isinstance(name,str) or not re.fullmatch(r"ogk-report-[a-z0-9-]{1,64}",name):
        raise ValueError("explicit local OGK pipe name required")
    return "\\\\.\\pipe\\"+name


def identity(token):
    import win32security

    user = win32security.GetTokenInformation(token,win32security.TokenUser)[0]
    return (win32security.ConvertSidToStringSid(user),
            win32security.GetTokenInformation(token,win32security.TokenSessionId))


def caller():
    import win32api
    import win32con
    import win32security

    token = win32security.OpenProcessToken(win32api.GetCurrentProcess(),win32con.TOKEN_QUERY)
    try:
        return identity(token)
    finally:
        token.Close()


def pipe_caller(handle, stop, *, standard=False):
    import win32api
    import win32con
    import win32pipe
    import win32security

    win32security.ImpersonateNamedPipeClient(handle)
    try:
        token = win32security.OpenThreadToken(win32api.GetCurrentThread(),win32con.TOKEN_QUERY,True)
        try:
            principal = identity(token)
            if standard:
                groups = win32security.GetTokenInformation(token, win32security.TokenGroups)
                if principal[1] <= 0 or any(win32security.ConvertSidToStringSid(sid) == ADMINISTRATORS
                                             for sid, _ in groups):
                    raise PermissionError("interactive standard account required")
            return principal
        finally:
            token.Close()
    finally:
        try:
            win32security.RevertToSelf()
        except Exception:
            # A worker with an uncertain identity must never serve another request.
            stop.set()
            raise RuntimeError("IPC identity restoration failed") from None


def read_message(handle, limit, stop, timeout=8):
    import win32pipe
    import win32file

    deadline = time.monotonic()+timeout
    while not stop.is_set() and time.monotonic()<deadline:
        _, available, remaining = win32pipe.PeekNamedPipe(handle,0)
        if available:
            if available > limit or remaining > limit:
                raise ValueError("IPC frame too large")
            code, data = win32file.ReadFile(handle,limit)
            if code != 0 or not data:
                raise ValueError("incomplete IPC frame")
            return json.loads(data.decode("utf-8"),object_pairs_hook=unique_pairs)
        stop.wait(0.02)
    raise TimeoutError("IPC read unavailable")


def unique_pairs(pairs):
    result = {}
    for key,value in pairs:
        if key in result:
            raise ValueError("duplicate IPC field")
        result[key] = value
    return result


def send(handle, value, limit):
    import win32file

    raw = json.dumps(value,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")
    if len(raw)>limit:
        raise ValueError("IPC reply too large")
    code,count = win32file.WriteFile(handle,raw)
    if code != 0 or count != len(raw):
        raise ValueError("incomplete IPC write")


def server_pid(handle):
    pid = wintypes.ULONG()
    function = ctypes.WinDLL("kernel32",use_last_error=True).GetNamedPipeServerProcessId
    function.argtypes = [wintypes.HANDLE,ctypes.POINTER(wintypes.ULONG)]
    function.restype = wintypes.BOOL
    if not function(int(handle),ctypes.byref(pid)):
        raise OSError("IPC server identity unavailable")
    return pid.value


def report_request(request, actual, expected, read_report):
    if actual != expected:
        return UNAVAILABLE.copy()
    if (not isinstance(request,dict) or set(request)!={"operation","period"}
            or request["operation"]!="report" or request["period"] not in ("day","week")):
        return UNAVAILABLE.copy()
    result = read_report(request["period"])
    if not isinstance(result,dict) or set(result)!=set(UNAVAILABLE):
        return UNAVAILABLE.copy()
    return result


def create_pipe(name, user_sid, request_limit=REQUEST_MAX):
    import win32pipe

    service = current_sid()
    sddl = "D:P"+"".join(f"(A;;GA;;;{sid})" for sid in sorted({service,SYSTEM}))
    if user_sid not in (service,SYSTEM):
        sddl += f"(A;;0x{CLIENT_ACCESS:x};;;{user_sid})"
    return win32pipe.CreateNamedPipe(pipe_name(name),3|0x80000,4|2|1|8,
                                     1,REPLY_MAX,request_limit,0,attributes(sddl))


class ReportPipe:
    require_standard = False
    request_limit = REQUEST_MAX

    def __init__(self,name,user_sid,session,read_report):
        self.name,self.user_sid = name,safe_sid(user_sid)
        if type(session) is not int or session<0 or not callable(read_report):
            raise ValueError("explicit Windows user/session binding required")
        self.expected,self.read_report = (self.user_sid,session),read_report

    def _connected(self, handle, stop):
        import pywintypes
        import win32pipe

        while not stop.is_set():
            try:
                result = win32pipe.ConnectNamedPipe(handle,None)
                if result in (None,0,535):
                    return True
            except pywintypes.error as error:
                if error.winerror == 535:
                    return True
                if error.winerror == 232:
                    try:
                        win32pipe.DisconnectNamedPipe(handle)
                    except pywintypes.error as disconnected:
                        if disconnected.winerror not in (232,233):
                            raise
                elif error.winerror != 536:
                    raise
            stop.wait(0.02)
        return False

    def dispatch(self,request,actual):
        return report_request(request,actual,self.expected,self.read_report)

    def serve(self, stop, ready):
        import pywintypes
        import win32pipe

        handle = create_pipe(self.name,self.user_sid,self.request_limit)
        try:
            ready.set()
            while self._connected(handle,stop):
                try:
                    request = read_message(handle,self.request_limit,stop)
                    actual = pipe_caller(handle, stop, standard=self.require_standard)
                    result = self.dispatch(request, actual)
                    send(handle,result,REPLY_MAX)
                    # Wait for the client to read/close, bounded by the read timeout.
                    try:
                        read_message(handle,REQUEST_MAX,stop,timeout=2)
                    except (pywintypes.error,TimeoutError,ValueError):
                        pass
                except (pywintypes.error,TimeoutError,ValueError,OSError,RecursionError):
                    pass
                finally:
                    try:
                        win32pipe.DisconnectNamedPipe(handle)
                    except pywintypes.error:
                        pass
        finally:
            handle.Close()


class ReportPipeClient:
    request_limit = REQUEST_MAX

    def __init__(self,name,expected_pid,*,before_send=None):
        if type(expected_pid) is not int or expected_pid<=0:
            raise ValueError("trusted service PID required")
        self.path,self.expected_pid = pipe_name(name),expected_pid
        self.before_send = before_send

    def read(self,period):
        if period not in ("day","week"):
            raise ValueError("invalid report period")
        result = self.exchange({"operation":"report","period":period})
        return result if isinstance(result,dict) and set(result)==set(UNAVAILABLE) else UNAVAILABLE.copy()

    def exchange(self,request,*,current=None):
        import win32file
        import win32pipe
        import pywintypes

        try:
            win32pipe.WaitNamedPipe(self.path,2000)
            handle = win32file.CreateFile(self.path,CLIENT_ACCESS,0,None,3,0x110000,None)
            try:
                if server_pid(handle)!=self.expected_pid:
                    return UNAVAILABLE.copy()
                win32pipe.SetNamedPipeHandleState(handle,3,None,None)
                if self.before_send is not None and self.before_send() is not True:
                    return UNAVAILABLE.copy()
                if current is not None and current() is not True:
                    return UNAVAILABLE.copy()
                send(handle,request,self.request_limit)
                return read_message(handle,REPLY_MAX,threading.Event())
            finally:
                handle.Close()
        except (pywintypes.error,ValueError,OSError,TimeoutError,RecursionError):
            return UNAVAILABLE.copy()
