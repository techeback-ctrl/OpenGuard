"""Order TLS writes and reads during the synchronous WebSocket upgrade."""
from threading import Event

from websockets.sync.client import ClientConnection


class UpgradeFirstConnection(ClientConnection):
    """Start the reader after the HTTP request, including on fast loopback TLS."""

    def __init__(self, *args, **kwargs):
        # ClientConnection starts its reader in __init__, before handshake().
        self._upgrade_written = Event()
        super().__init__(*args, **kwargs)

    def recv_events(self):
        self._upgrade_written.wait()
        super().recv_events()

    def send_data(self):
        try:
            super().send_data()
        finally:
            if not self._upgrade_written.is_set():
                self._upgrade_written.set()

    def close_socket(self):
        # Validation can fail before send_data. Never strand the reader on join.
        self._upgrade_written.set()
        super().close_socket()
