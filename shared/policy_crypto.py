"""AES-GCM encrypted policy storage. Caller supplies distinct external keys."""
import json
import secrets

from shared.policy import canonical, valid_key


def seal_json(value, key, aad):
    if not valid_key(key):
        raise ValueError("explicit 256-bit storage key required")
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    nonce = secrets.token_bytes(12)
    return b"\x01" + nonce + AESGCM(key).encrypt(nonce, canonical(value), aad)


def open_json(sealed, key, aad):
    if not valid_key(key) or not isinstance(sealed, bytes) or len(sealed) < 29 or sealed[0] != 1:
        raise ValueError("invalid encrypted policy")
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    try:
        return json.loads(AESGCM(key).decrypt(sealed[1:13], sealed[13:], aad))
    except (InvalidTag, ValueError, UnicodeError, RecursionError):
        raise ValueError("invalid encrypted policy") from None
