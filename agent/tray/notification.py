"""Native visible notification-area entry; failure never enables hidden monitoring."""
import time
import uuid


class NotificationIcon:
    def __init__(self):
        self.ready,self.restore,self.hwnd,self.atom=False,False,None,None
        self.name="OGKStatus-"+uuid.uuid4().hex
        self.shell,self.last_attempt=None,0.
        self._create()

    def _create(self):
        import win32api
        import win32con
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
            self.icon=win32gui.LoadIcon(0,win32con.IDI_APPLICATION)
            self._add()
        except Exception:
            self.close()

    def _add(self):
        import win32con
        import win32gui

        self.ready=False
        if self.hwnd is None:
            return
        self.last_attempt=time.monotonic()
        try:
            self.shell=win32gui.FindWindow("Shell_TrayWnd",None)
            if not self.shell:
                return
            value=win32gui.Shell_NotifyIcon(win32gui.NIM_ADD,
                (self.hwnd,0,win32gui.NIF_ICON|win32gui.NIF_MESSAGE|win32gui.NIF_TIP,
                 win32con.WM_USER+20,self.icon,"OpenGuard Kids - mo cua so trang thai"))
            self.ready=value is not False
        except Exception:
            self.ready=False

    def _message(self,hwnd,message,wparam,lparam):
        import win32con
        import win32gui

        if message==self.restart:
            if hwnd==self.hwnd:
                self._add()
            return 0
        if message==win32con.WM_USER+20:
            if (hwnd==self.hwnd and self.ready
                    and lparam in (win32con.WM_LBUTTONUP,win32con.WM_LBUTTONDBLCLK,win32con.WM_RBUTTONUP)):
                self.restore=True
            return 0
        return win32gui.DefWindowProc(hwnd,message,wparam,lparam)

    def poll(self):
        if self.hwnd is None:
            return False
        import win32gui

        try:
            win32gui.PumpWaitingMessages()
            shell=win32gui.FindWindow("Shell_TrayWnd",None)
            if not shell or shell!=self.shell:
                self.ready=False
            if not self.ready and shell and time.monotonic()-self.last_attempt>=2:
                self._add()
        except Exception:
            self.ready=False
        value,self.restore=self.restore,False
        return value

    def close(self):
        self.ready,self.restore=False,False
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
        if self.atom is not None:
            try:
                win32gui.UnregisterClass(self.name,self.instance)
            except Exception:
                pass
            self.atom=None


class VisibleSampler:
    def __init__(self,sampler,icon):
        self.sampler,self.icon=sampler,icon

    def read(self):
        value=self.sampler.read()
        if not self.icon.ready:
            value.update(visible=False,foreground=False,idle_sec=300)
        return value
