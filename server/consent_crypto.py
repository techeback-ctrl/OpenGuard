"""AES-256-GCM consent receipts. Keys must be supplied by the operator."""
import json
import secrets


class ConsentCipher:
    def __init__(self, key):
        if not isinstance(key, bytes) or len(key) != 32:
            raise ValueError("consent encryption requires a 32-byte key")
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM

        self._cipher = AESGCM(key)

    def seal(self, receipt, binding):
        nonce = secrets.token_bytes(12)
        data = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()
        return b"\x01" + nonce + self._cipher.encrypt(nonce, data, binding)

    def open(self, sealed, binding):
        if len(sealed) < 29 or sealed[0] != 1:
            raise ValueError("unsupported consent receipt")
        data = self._cipher.decrypt(sealed[1:13], sealed[13:], binding)
        return json.loads(data)
