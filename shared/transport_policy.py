"""Small TLS peer policy; no network, credential or machine configuration."""
import hashlib
import hmac
import re
import ssl


def client_context(cafile):
    context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH, cafile=cafile)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    return context


def trusted_pins(value):
    """Accept an exact leaf digest or an immutable, preprovisioned pair."""
    def valid(digest):
        return type(digest) is str and re.fullmatch(r"[a-f0-9]{64}", digest) is not None

    if valid(value):
        return value
    if type(value) is tuple and len(value) == 2 and all(map(valid, value)) and value[0] != value[1]:
        # The vault authenticates the whole set, independent of which leaf is live.
        return tuple(sorted(value))
    raise ssl.SSLCertVerificationError("invalid configured certificate pin")


def verify_peer_pin(der, expected_sha256):
    pins = trusted_pins(expected_sha256)
    if not isinstance(der, bytes) or not der:
        raise ssl.SSLCertVerificationError("missing peer certificate")
    actual = hashlib.sha256(der).hexdigest()
    allowed = (pins,) if isinstance(pins, str) else pins
    matched = False
    for pin in allowed:
        matched |= hmac.compare_digest(actual, pin)
    if not matched:
        raise ssl.SSLCertVerificationError("peer certificate pin mismatch")
