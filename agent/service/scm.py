"""Windows SCM adapter. No auto-install, autostart, restart policy or enforcement.

An authorized installer must provide the already validated runtime factory;
this module does not register a service or change machine settings.
"""
import threading
from agent.storage.acl import own_created_objects


def forward_control(runtime,control,event_type,data):
    import win32service

    if runtime is None:
        return 0
    if control==win32service.SERVICE_CONTROL_SESSIONCHANGE and data:
        callback = getattr(runtime,"on_session_event",None)
        if callback is not None:
            callback(data[0],event_type)
    elif control==win32service.SERVICE_CONTROL_POWEREVENT:
        callback = getattr(runtime,"on_power_event",None)
        if callback is not None:
            callback(event_type)
    return 0


def service_class(runtime_factory):
    import win32service
    import win32serviceutil

    class OpenGuardService(win32serviceutil.ServiceFramework):
        _svc_name_ = "OpenGuardKidsLab"
        _svc_display_name_ = "OpenGuard Kids - authorized Lab service"

        def __init__(self,args):
            super().__init__(args)
            self.stop = threading.Event()
            self.ready = threading.Event()
            self.runtime = None

        def SvcStop(self):
            self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
            self.stop.set()

        def GetAcceptedControls(self):
            return (super().GetAcceptedControls() | win32service.SERVICE_ACCEPT_SESSIONCHANGE
                    | win32service.SERVICE_ACCEPT_POWEREVENT)

        def SvcOtherEx(self,control,event_type,data):
            return forward_control(self.runtime,control,event_type,data)

        def SvcDoRun(self):
            with own_created_objects():
                self.runtime = runtime_factory()
                try:
                    self.runtime.run(self.stop,self.ready)
                finally:
                    self.runtime = None

    return OpenGuardService
