"""Windows SCM adapter. No auto-install, autostart, restart policy or enforcement.

An authorized installer must provide the already validated runtime factory;
this module does not register a service or change machine settings.
"""
import platform
import sys
import threading

from agent.service import ipc
from agent.storage.acl import own_created_objects, verify_private


def _require_lan_host():
    windows = sys.getwindowsversion() if sys.platform == "win32" else None
    if (windows is None or windows.major != 10 or windows.product_type != 1 or windows.build < 10240
            or sys.maxsize <= 2**32 or platform.machine().lower() not in ("amd64", "x86_64")
            or ipc.caller() != (ipc.SYSTEM, 0)):
        raise PermissionError("Windows Client x64 LocalSystem Lab host required")


def _private_inputs(state, cafile):
    from agent.sync.lab_config import inspect_state, local_path, public_file

    root = local_path(state)
    inspect_state(root)
    ca, _ = public_file(cafile)
    verify_private(root.parent, ipc.ADMINISTRATORS, directory=True)
    verify_private(ca.parent, ipc.ADMINISTRATORS, directory=True)
    verify_private(ca, ipc.ADMINISTRATORS)
    return root, ca


def _guard_public_bundle(server):
    """Require administrator-owned public material again at first use/consent."""
    from agent.sync.lab_config import public_file

    files = [server.cafile, server.cafile.with_name("server.pem")]
    if isinstance(server.pin, tuple):
        files.append(server.cafile.with_name("server-next.pem"))
    try:
        verify_private(server.cafile.parent, ipc.ADMINISTRATORS, directory=True)
        for path in files:
            checked, _ = public_file(path)
            verify_private(checked, ipc.ADMINISTRATORS)
    except Exception:
        raise ValueError("untrusted Core public configuration") from None


def lan_service_class(state, *, host, port, cafile, pin, service_name, identity, domains,
                      require_existing, policy_key_for=None, provision_policy_key=False,
                      synthetic=False, dns_upstream=None, cloud=False):
    """Create a class for a trusted Lab host. Never install or dispatch it here."""
    from agent.service.product import ProductRuntime, require_lan_identity
    from agent.sync.lab_config import checked_domains

    require_lan_identity(synthetic, identity)
    ipc.service_pipe(service_name)
    if (type(require_existing) is not bool or type(provision_policy_key) is not bool or
            (policy_key_for is not None if provision_policy_key else not callable(policy_key_for))):
        raise ValueError("explicit Service storage mode and device key source required")
    domains = checked_domains(domains)

    def compose():
        root, ca = _private_inputs(state, cafile)
        core = ProductRuntime.for_lan_lab(
            root, host=host, port=port, cafile=ca, pin=pin, service_name=service_name, identity=identity,
            policy_key_for=policy_key_for, domains=domains, initialize=not require_existing,
            synthetic=synthetic, dns_upstream=dns_upstream, public_guard=_guard_public_bundle,
            provision_policy_key=provision_policy_key, **({"cloud": True} if cloud else {}))
        if (require_existing and not provision_policy_key and core.credentials.scope()
                and not (root/"runtime").is_dir()):
            raise ValueError("paired runtime missing on Service restart")
        return core

    return service_class(compose, name=service_name, preflight=_require_lan_host)


def dispatch_lan_service(**configuration):
    """Trusted, already provisioned host entrypoint, not a Service installer.

    Only a LocalSystem Windows Client process may enter the native dispatcher.
    A caller supplies an existing scoped resolver or explicitly enables the
    authenticated, DPAPI-backed provisioning mode. Never accept raw key input.
    """
    _require_lan_host()
    cls = lan_service_class(**configuration)
    import servicemanager

    servicemanager.Initialize()
    servicemanager.PrepareToHostSingle(cls)
    servicemanager.StartServiceCtrlDispatcher()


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


def _run_service(service, factory, preflight, abort_start=None):
    if service.stop.is_set():
        return
    if preflight is not None:
        preflight()
    if service.stop.is_set():
        return
    with own_created_objects():
        if service.stop.is_set():
            return
        service.runtime = factory()
        try:
            if not service.stop.is_set():
                service.runtime.run(service.stop, service.ready)
            elif abort_start is not None:
                abort_start(service.runtime)
        finally:
            service.runtime = None


def service_class(runtime_factory, *, name="OpenGuardKidsLab", preflight=None, abort_start=None):
    import win32service
    import win32serviceutil

    class OpenGuardService(win32serviceutil.ServiceFramework):
        _svc_name_ = name
        _svc_display_name_ = "OpenGuard Kids - authorized Lab service"

        def __init__(self,args):
            super().__init__(args)
            self.stop = threading.Event()
            self.ready = threading.Event()
            self.runtime = None

        def SvcStop(self):
            self.stop.set()
            self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)

        def GetAcceptedControls(self):
            return (super().GetAcceptedControls() | win32service.SERVICE_ACCEPT_SESSIONCHANGE
                    | win32service.SERVICE_ACCEPT_POWEREVENT)

        def SvcOtherEx(self,control,event_type,data):
            return forward_control(self.runtime,control,event_type,data)

        def SvcDoRun(self):
            _run_service(self, runtime_factory, preflight, abort_start)

    return OpenGuardService
