"""One approved domain transition. Never learn trust from network responses."""
from agent.sync.lab_server import LabServer

RAILWAY = ("openguard-server-openguard-lab.up.railway.app",
           "3dda5543f6c6f30a4532f859c0da5201e3d7b82b04cfefacba56d16abd6d447d")
PUBLIC = ("openguardkids.eback.vn",
          "f66704bc182a40ab287737310ec6eaf96847a93c0dd7e3faeb219953447ea1b6")


def connection_for_update(state, original):
    if (type(original) is not LabServer or not original.cloud or original.port != 443
            or (original.host, original.pin) != RAILWAY):
        return original
    if state.name != "state" or state.parent.name != "Core":
        raise ValueError("expected an installed Core")
    ca = state.parent.parent/"Installer"/"public"/"ca.pem"
    return LabServer(PUBLIC[0], 443, ca, PUBLIC[1], cloud=True)
