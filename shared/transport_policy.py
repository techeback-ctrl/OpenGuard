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


def verify_peer_pin(der, expected_sha256):
    if (not der or not isinstance(expected_sha256, str)
            or not re.fullmatch(r"[a-f0-9]{64}", expected_sha256)
            or not hmac.compare_digest(hashlib.sha256(der).hexdigest(), expected_sha256)):
        raise ssl.SSLCertVerificationError("peer certificate pin mismatch")
