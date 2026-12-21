"""Native visible notification-area entry; failure never enables hidden monitoring."""
import ctypes
from ctypes import wintypes
import time
import uuid

from agent.tray.brand import create_icon

RETRY_SECONDS = 2


class IconIdentifier(ctypes.Structure):
    """NOTIFYICONIDENTIFIER for our HWND, uID 0 and GUID_NULL."""
    _fields_ = [("cbSize", ctypes.c_uint32), ("hWnd", wintypes.HWND),
                ("uID", ctypes.c_uint32), ("guidItem", ctypes.c_uint32 * 4)]


def icon_bounds(hwnd):
    get_rect = ctypes.windll.shell32.Shell_NotifyIconGetRect
    get_rect.argtypes = [ctypes.POINTER(IconIdentifier), ctypes.POINTER(wintypes.RECT)]
    get_rect.restype = ctypes.c_int32
    target = IconIdentifier(ctypes.sizeof(IconIdentifier), hwnd, 0)
    rect = wintypes.RECT()
    if get_rect(ctypes.byref(target), ctypes.byref(rect)) != 0:
        return None
    return rect.left, rect.top, rect.right, rect.bottom


def on_taskbar(gui, shell, bounds):
    if not shell or not bounds or not gui.IsWindowVisible(shell):
        return False
    left, top, right, bottom = bounds
    x1, y1, x2, y2 = gui.GetWindowRect(shell)
    if not (x1 <= left < right <= x2 and y1 <= top < bottom <= y2):
        return False
    # Explorer may return the entire padded taskbar button (e.g. 32 x 48).
    # Test the centered glyph, not the transparent border of the button.
    if right - left != bottom - top:
        size = max(16, ctypes.windll.user32.GetSystemMetrics(49))
        if 0 < size <= min(right-left, bottom-top):
            left, top = (left+right-size)//2, (top+bottom-size)//2
            right, bottom = left+size, top+size
    points = (((left + right)//2, (top + bottom)//2), (left, top), (right-1, top),
              (left, bottom-1), (right-1, bottom-1))
    for point in points:
        window = gui.WindowFromPoint(point)
        if not window or (window != shell and not gui.IsChild(shell, window)):
            return False
    return True


def in_notification_area(gui, shell, bounds):
    """Validate the current icon against the taskbar or Explorer's open flyout."""
    if not bounds or not shell or not gui.IsWindowVisible(shell):
        return False
    if on_taskbar(gui, shell, bounds):
        return True
    for name in ("TopLevelWindowForOverflowXamlIsland", "NotifyIconOverflowWindow"):
        popup = gui.FindWindow(name, None)
        if not popup or popup == shell or not on_taskbar(gui, popup, bounds):
            continue
        from win32process import GetWindowThreadProcessId

        owner = GetWindowThreadProcessId(shell)[1]
        if owner and owner == GetWindowThreadProcessId(popup)[1]:
            return True
    return False


class NotificationIcon:
    def __init__(self, *, resident=False):
        self.resident = resident
        self.ready,self.restore,self.hwnd,self.atom=False,False,None,None
        self.icon = self.menu_position = None
        self.name="OGKStatus-"+uuid.uuid4().hex
        self.shell, self.registered = None, False
        self.stopped, self.retried, self.deadline = False, False, None
        self._create()

    def _create(self):
        import win32api
        import win32gui

        self.instance=win32api.GetModuleHandle(None)
        self.restart=win32gui.RegisterWindowMessage("TaskbarCreated")
        cls=win32gui.WNDCLASS()
        cls.hInstance=self.instance
        cls.lpszClassName=self.name
        cls.lpfnWndProc=self._message
        try:
            self.atom=win32gui.RegisterClass(cls)
            self.hwnd=win32gui.CreateWindow(self.atom,"OGK Status",0,0,0,0,0,0,0,self.instance,None)
            self.icon = create_icon()
            self._add()
            self._validate()
        except Exception:
            self.close()

    def _add(self):
        import win32con
        import win32gui

        previous = self.shell if self.registered else None
        self.ready, self.registered = False, False
        if self.hwnd is None or self.stopped:
            return
        try:
            self.shell=win32gui.FindWindow("Shell_TrayWnd",None)
            if not self.shell:
                return
            fields = (self.hwnd, 0, win32gui.NIF_ICON | win32gui.NIF_MESSAGE | win32gui.NIF_TIP,
                      win32con.WM_USER + 20, self.icon, "OpenGuard Kids")
            if previous == self.shell:
                try:
                    value = win32gui.Shell_NotifyIcon(win32gui.NIM_MODIFY, fields)
                    if value is None or value:
                        self.registered = True
                        return
                except Exception:
                    pass  # Explorer may have discarded the entry. Try adding it once.
            value = win32gui.Shell_NotifyIcon(win32gui.NIM_ADD, fields)
            self.registered = value is None or bool(value)
        except Exception:
            self.registered = False

    def _lost(self):
        self.menu_position = None
        self.ready, self.restore = False, False
        if self.deadline is None:
            self.deadline = time.monotonic() + RETRY_SECONDS
        return False

    def _stop(self):
        self.menu_position = None
        self.ready, self.restore, self.stopped = False, False, True
        return False

    def _validate(self):
        import win32gui

        if self.stopped or self.hwnd is None:
            return False
        try:
            if (self.registered and self.shell and win32gui.FindWindow("Shell_TrayWnd", None) == self.shell
                    and self._reachable(win32gui)):
                self.ready, self.retried, self.deadline = True, False, None
                return True
        except Exception:
            pass
        return self._lost()

    def _reachable(self, gui):
        if not self.resident:
            return in_notification_area(gui, self.shell, icon_bounds(self.hwnd))
        # The overflow flyout may be closed. Validate the actual Explorer entry
        # instead of treating occlusion or a missing rectangle as removal.
        fields = (self.hwnd, 0, gui.NIF_TIP, 0, 0, "OpenGuard Kids")
        result = gui.Shell_NotifyIcon(gui.NIM_MODIFY, fields)
        return result is None or bool(result)

    def visible(self):
        # The sampler can withdraw visibility but cannot resume it.
        return self.ready and self._validate()

    def recheck(self):
        """One user-requested check of the existing icon after a visibility stop."""
        if not self.stopped or self.deadline is None or not self.hwnd or not self.registered:
            return False
        self.stopped = False
        if not self._validate():
            return self._stop()
        return True

    def _message(self,hwnd,message,wparam,lparam):
        import win32con
        import win32gui

        if message==self.restart:
            if self.resident and self.hwnd and hwnd == self.hwnd and self.stopped and self.deadline is not None:
                self.stopped, self.retried, self.deadline = False, False, None
            if hwnd==self.hwnd and not self.stopped:
                self.registered = False
                self._lost()
            return 0
        if message==win32con.WM_USER+20:
            if hwnd == self.hwnd and self.hwnd and wparam == 0:
                if lparam == win32con.WM_RBUTTONUP and self.registered:
                    self.menu_position = win32gui.GetCursorPos()
                elif self.ready and lparam in (win32con.WM_LBUTTONUP, win32con.WM_LBUTTONDBLCLK,
                                               getattr(win32con, "NIN_BALLOONUSERCLICK", 0x405)):
                    self.restore = True
            return 0
        return win32gui.DefWindowProc(hwnd,message,wparam,lparam)

    def notify(self, text):
        """Best-effort Windows balloon. Never activate the status window."""
        if not self.registered or not self.hwnd:
            return False
        try:
            import win32gui
            fields = (self.hwnd, 0, win32gui.NIF_INFO, 0, 0, "", text[:255], 10000,
                      "OpenGuard Kids", win32gui.NIIF_INFO)
            return win32gui.Shell_NotifyIcon(win32gui.NIM_MODIFY, fields) is not False
        except Exception:
            return False

    def take_menu(self):
        point, self.menu_position = self.menu_position, None
        # Opening the UI never authorizes collection or restarts the service.
        return point if self.registered and self.hwnd else None

    def poll(self):
        if self.hwnd is None or self.stopped:
            return False
        import win32gui

        if self.deadline is not None:
            last = self.deadline if self.retried else self.deadline + RETRY_SECONDS
            if time.monotonic() >= last:
                return self._stop()
        try:
            if win32gui.PumpWaitingMessages():
                self.deadline = None
                return self._stop()
            self._validate()
        except Exception:
            return self._lost()
        if not self.ready and time.monotonic() >= self.deadline:
            if self.retried:
                return self._stop()
            self.retried = True
            self.deadline += RETRY_SECONDS
            self._add()
            if time.monotonic() >= self.deadline:
                return self._stop()
            self._validate()
        value,self.restore=self.restore,False
        return value

    def close(self):
        self.ready,self.restore=False,False
        self.stopped, self.registered = True, False
        import win32gui

        if self.hwnd is not None:
            try:
                win32gui.Shell_NotifyIcon(win32gui.NIM_DELETE,(self.hwnd,0))
            except Exception:
                pass
            try:
                win32gui.DestroyWindow(self.hwnd)
            except Exception:
                pass
            self.hwnd=None
        if self.icon is not None:
            try:
                win32gui.DestroyIcon(self.icon)
            except Exception:
                pass
            self.icon = None
        if self.atom is not None:
            try:
                win32gui.UnregisterClass(self.name,self.instance)
            except Exception:
                pass
            self.atom=None


class VisibleSampler:
    def __init__(self, sampler, icon, *indicators):
        self.sampler = sampler
        self.indicators = (icon, *indicators)

    def _visible(self):
        return all(indicator.visible() for indicator in self.indicators)

    def read(self):
        if self._visible():
            value = self.sampler.read()
            if self._visible():
                return value
        return {"visible":False, "locked":True, "foreground":False,
                "idle_sec":300, "sampled_ns":time.monotonic_ns()}
