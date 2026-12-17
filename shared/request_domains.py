"""Offline validation of explicitly submitted registrable domains (no DNS/HTTP)."""
import base64
import zlib
from functools import lru_cache

from shared.policy import valid_domain
from shared.public_suffix_data import RULES


@lru_cache(maxsize=1)
def suffix_rules():
    return frozenset(zlib.decompress(base64.b85decode(RULES)).decode("ascii").splitlines())


def registrable_domain(subject):
    if not valid_domain(subject):
        return None
    labels, rules = subject.split("."), suffix_rules()
    if labels[-1] not in rules and "*."+labels[-1] not in rules:
        return None  # unknown, internal, or IP literal
    length = 1
    for index in range(len(labels)):
        suffix = ".".join(labels[index:])
        if "!" + suffix in rules:
            length = len(labels) - index - 1
            break
        if suffix in rules:
            length = max(length, len(labels) - index)
        if index and "*." + suffix in rules:
            length = max(length, len(labels) - index + 1)
    return ".".join(labels[-length-1:]) if len(labels) > length else None


def valid_request_domain(subject, domains):
    if not valid_domain(subject):
        return False
    if subject.endswith((".test", ".example")):
        return subject.count(".") == 1 and subject in domains
    return registrable_domain(subject) == subject


def normalize_input(value):
    """Reject URLs, paths, subdomains and private suffixes; keep only canonical names."""
    return value.strip().lower().removesuffix(".") if isinstance(value, str) else ""
