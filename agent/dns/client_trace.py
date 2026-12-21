"""Windows x64, live DNS Client 3011 only. No ETL file or event-log changes."""
import ctypes as c
import threading
import time
from uuid import UUID, uuid4

from agent.dns.browser_dns import BrowserQueries, DELIVERY_SECONDS

DNS = UUID("1c95126e-7eea-49a9-a3fe-a378b03ddb4d").bytes_le
U32, U64, PTR = c.c_uint32, c.c_uint64, c.c_void_p


class Properties(c.Structure):
    # EVENT_TRACE_PROPERTIES with space for an in-memory logger name.
    _fields_ = [("size", U32), ("provider", U32), ("history", U64), ("timestamp", U64),
                ("guid", c.c_byte*16), ("clock", U32), ("flags", U32),
                ("kb", U32), ("minimum", U32), ("maximum", U32), ("file_size", U32),
                ("mode", U32), ("flush", U32), ("enable", U32), ("age", U32),
                ("stats", U32*6), ("thread", PTR), ("file_offset", U32),
                ("name_offset", U32), ("name", c.c_wchar*512)]


class Logfile(c.Structure):
    # EVENT_TRACE_LOGFILEW (x64). CurrentEvent and LogfileHeader are output only.
    _fields_ = [("file", PTR), ("logger", c.c_wchar_p), ("timestamp", U64),
                ("buffers", U32), ("mode", U32), ("event", c.c_byte*88),
                ("header", c.c_byte*280), ("buffer_callback", PTR),
                ("stats", U32*3), ("callback", PTR), ("kernel", U32), ("context", PTR)]


class Record(c.Structure):
    _fields_ = [("prefix", c.c_byte*12), ("pid", U32), ("timestamp", U64),
                ("provider", c.c_byte*16), ("event", c.c_uint16), ("version", c.c_ubyte),
                ("rest", c.c_byte*41), ("extended_count", c.c_uint16), ("length", c.c_uint16),
                ("extended", PTR), ("data", PTR), ("context", PTR)]


class Filter(c.Structure):
    _fields_ = [("address", U64), ("size", U32), ("kind", U32)]


class Parameters(c.Structure):
    _fields_ = [("version", U32), ("properties", U32), ("control", U32),
                ("source", c.c_byte*16), ("filters", c.POINTER(Filter)), ("count", U32)]


def enable(api, handle, pid):
    # EVENT_FILTER_TYPE_PID and EVENT_FILTER_TYPE_EVENT_ID, include only 3011.
    process = U32(pid)
    ids = (c.c_uint16*3)(1, 1, 3011)
    filters = (Filter*2)(Filter(c.addressof(process), 4, 0x80000004),
                         Filter(c.addressof(ids), 6, 0x80000200))
    params = Parameters(version=2, filters=filters, count=2)
    status = api.EnableTraceEx2(handle, DNS, 1, 5, U64(0), U64(0), 1000, c.byref(params))
    if status:
        raise OSError(status, "DNS event filter unavailable")


class ClientTrace:
    def __init__(self):
        self.pending = BrowserQueries()
        self.pid = None
        self.session = U64()
        self.worker = None
        self.trace = None
        self.props = Properties(size=c.sizeof(Properties), clock=1, flags=0x20000,
                                kb=8, mode=0x100, flush=1, name_offset=Properties.name.offset)

    def _record(self, pointer):
        try:
            row = pointer.contents
            if (not self.pid or row.pid != self.pid or bytes(row.provider) != DNS or row.event != 3011
                    or row.version not in (1, 2) or not row.data or not 14 <= row.length <= 768):
                return
            # ProcessTrace converts the timestamp to FILETIME unless RAW_TIMESTAMP is set.
            age = time.time() - (row.timestamp / 10_000_000 - 11644473600)
            if -0.02 <= age < DELIVERY_SECONDS:
                self.pending.event(c.string_at(row.data, row.length), time.monotonic()-age)
        except Exception:
            # Never leak the event payload to stderr or affect resolution.
            return

    def start(self):
        import psutil
        pid = psutil.win_service_get("Dnscache").pid()
        if not pid or c.sizeof(PTR) != 8:
            return
        self.api = c.WinDLL("advapi32", use_last_error=True)
        self.api.OpenTraceW.restype = U64
        name = "OpenGuardKids-DNS-" + uuid4().hex
        status = self.api.StartTraceW(c.byref(self.session), name, c.byref(self.props))
        if status:
            raise OSError(status, "DNS correlation unavailable")
        try:
            self.callback = c.WINFUNCTYPE(None, c.POINTER(Record))(self._record)
            self.log = Logfile(logger=name, mode=0x10000100, callback=c.cast(self.callback, PTR))
            opened = self.api.OpenTraceW(c.byref(self.log))
            if opened == U64(-1).value:
                raise OSError("DNS trace unavailable")
            self.trace = U64(opened)
            enable(self.api, self.session, pid)
            self.pid = pid
            self.worker = threading.Thread(target=self._read, daemon=True, name="ogk-dns-client")
            self.worker.start()
        except Exception:
            self.close()
            raise

    def _read(self):
        try:
            self.api.ProcessTrace(c.byref(self.trace), 1, None, None)
        finally:
            self.pid = None

    def close(self):
        self.pid = None
        if self.session.value:
            self.api.ControlTraceW(self.session, None, c.byref(self.props), 1)
            self.session = U64()
        if self.trace is not None:
            self.api.CloseTrace(self.trace)
        if self.worker and self.worker.is_alive():
            self.worker.join(3)
        self.trace = None


def monitor(resolver, closed):
    """Start only during an eligible session; trace failure leaves DNS working."""
    retry = 0
    try:
        while not closed.wait(0.35):
            try:
                active = resolver._ready() and resolver.dns.observer() is not None
                trace = resolver.shared
                if trace and (not active or not trace.pid):
                    resolver.shared = None
                    trace.close()
                elif trace:
                    trace.pending.expire()
                elif active and time.monotonic() >= retry:
                    retry = time.monotonic() + 10
                    candidate = ClientTrace()
                    candidate.start()
                    if candidate.pid:
                        resolver.shared = candidate
            except Exception:
                if resolver.shared:
                    trace, resolver.shared = resolver.shared, None
                    trace.close()
    finally:
        if resolver.shared:
            trace, resolver.shared = resolver.shared, None
            trace.close()
