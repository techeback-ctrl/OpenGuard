"""Synchronous authenticated WSS client for the scoped OGK lab transport."""
import logging
import re
import ssl
from urllib.parse import urlsplit

from shared.transport_policy import trusted_pins, verify_peer_pin


class PinnedContext(ssl.SSLContext):
    """Verify the exact peer before returning the TLS socket to WebSocket code."""

    def __new__(cls, cafile, pin):
        return super().__new__(cls, ssl.PROTOCOL_TLS_CLIENT)

    def __init__(self, cafile, pin):
        self._pin = trusted_pins(pin)
        self.minimum_version = ssl.TLSVersion.TLSv1_2
        self.verify_mode = ssl.CERT_REQUIRED
        self.check_hostname = True
        self.load_verify_locations(cafile=cafile)

    def wrap_socket(self, sock, *args, **kwargs):
        if args or kwargs.get("do_handshake_on_connect", True) is not True:
            raise ValueError("immediate verified TLS handshake required")
        peer = super().wrap_socket(sock, **kwargs)
        try:
            verify_peer_pin(peer.getpeercert(binary_form=True), self._pin)
        except BaseException:
            peer.close()
            raise
        return peer


def open_pinned_wss(uri, cafile, pin, access_token):
    """Return an authenticated connection; no proxy, downgrade or TOFU."""
    return _open_channel(uri, cafile, pin, access_token, "/commands")


def open_policy_wss(uri, cafile, pin, access_token):
    return _open_channel(uri, cafile, pin, access_token, "/policy-updates")


def _open_channel(uri, cafile, pin, access_token, path):
    target = urlsplit(uri)
    if (target.scheme != "wss" or not target.hostname or target.username is not None
            or target.password is not None or target.path != path
            or target.query or target.fragment):
        raise ValueError("explicit WSS channel required")
    pin = trusted_pins(pin)
    if not isinstance(access_token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", access_token):
        raise ValueError("invalid access credential")
    from websockets.sync.client import connect
    from shared.wss_client import UpgradeFirstConnection

    # Library debug logging may contain Authorization; do not emit wire logs.
    logger = logging.Logger("ogk.pinned_wss")
    logger.disabled = True
    return connect(uri, ssl=PinnedContext(cafile, pin), proxy=None,
                   create_connection=UpgradeFirstConnection,
                   additional_headers={"Authorization": "Bearer " + access_token},
                   open_timeout=5, close_timeout=5, max_size=16384,
                   compression=None, logger=logger)
