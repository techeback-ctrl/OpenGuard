"""Windows SCM adapter. No auto-install, autostart, restart policy or enforcement.

An authorized installer must provide the already validated runtime factory;
this module does not register a service or change machine settings.
"""
import threading
from agent.storage.acl import own_created_objects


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

        def SvcStop(self):
            self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
            self.stop.set()

        def SvcDoRun(self):
            with own_created_objects():
                runtime = runtime_factory()
                runtime.run(self.stop,self.ready)

    return OpenGuardService
