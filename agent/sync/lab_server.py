"""Immutable transport configuration for explicitly provisioned synthetic Lab clients."""
from dataclasses import dataclass
from pathlib import Path

from agent.sync.credentials import Credentials
from shared.commands import valid_command_id
from shared.lab_address import private_ipv4
from shared.pinned_https import PinnedHTTPS
from shared.policy import valid_id, valid_key
from shared.transport_policy import trusted_pins


def local_path(value):
    """Reject network and device paths before any file or directory probe."""
    if not isinstance(value, (str, Path)) or str(value).replace("\\", "/").startswith("//"):
        raise ValueError("explicit local Lab path required")
    path = Path(value)
    if not path.is_absolute() or ".." in path.parts or "\0" in str(path):
        raise ValueError("explicit local Lab path required")
    return path


@dataclass(frozen=True, slots=True, repr=False)
class LabServer:
    host: str
    port: int
    cafile: Path
    pin: str | tuple[str, str]

    def __post_init__(self):
        private_ipv4(self.host)
        if type(self.port) is not int or not 1024 <= self.port <= 65535:
            raise ValueError("explicit Lab port required")
        ca = local_path(self.cafile)
        object.__setattr__(self, "pin", trusted_pins(self.pin))
        if ca.is_symlink() or not ca.is_file():
            raise ValueError("explicit Lab CA file required")
        object.__setattr__(self, "cafile", ca)

    def _client(self):
        return PinnedHTTPS(f"https://{self.host}:{self.port}", self.cafile, self.pin)

    def request(self, route, token, data=None):
        return self._client().request(route, token, data)

    def enrollment(self, route, data):
        return self._client().enrollment(route, data)


def valid_setup(transport, signing):
    if type(transport) is LabServer:
        return callable(signing)
    return transport.host in ("localhost", "127.0.0.1") and valid_key(signing)


def scoped_key(transport, credentials, scope, signing):
    if not valid_setup(transport, signing):
        raise ValueError("invalid Lab transport or policy key source")
    if type(transport) is not LabServer:
        return signing
    if (not isinstance(credentials, Credentials) or credentials.transport is not transport
            or not isinstance(scope, dict) or credentials.scope() != scope
            or not valid_command_id(scope.get("device_id")) or not valid_id(scope.get("child_id"))):
        raise ValueError("paired Lab device required")
    try:
        key = signing(scope["device_id"], scope["child_id"])
    except Exception:
        raise ValueError("device policy key unavailable") from None
    if not valid_key(key) or key == bytes(32):
        raise ValueError("device policy key unavailable")
    return key
