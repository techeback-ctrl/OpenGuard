"""Bounded Argon2id profile, unique salts, and keyed login lookup."""
import hmac
import re

IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9._@+\-]{2,127}",re.ASCII)


def normalize_identifier(value):
    if not isinstance(value,str) or len(value)>128 or not value.isascii():
        return None
    value = value.strip().lower()
    return value if IDENTIFIER.fullmatch(value) else None


def identifier_digest(key,value):
    normalized = normalize_identifier(value)
    if not isinstance(key,bytes) or len(key)!=32 or normalized is None:
        raise ValueError("invalid login configuration")
    return hmac.digest(key,b"OGK-PARENT-LOGIN-V1\0"+normalized.encode("ascii"),"sha256")


def valid_password(value,minimum=1):
    if not isinstance(value,str) or not minimum<=len(value)<=256:
        return False
    try:
        return len(value.encode("utf-8"))<=1024
    except UnicodeError:
        return False


def hasher():
    from argon2 import PasswordHasher,Type

    return PasswordHasher(time_cost=3,memory_cost=65536,parallelism=2,
                          hash_len=32,salt_len=16,type=Type.ID)


def supported_hash(encoded):
    from argon2 import Type,extract_parameters

    if not isinstance(encoded,str) or len(encoded)>512:
        return False
    try:
        value = extract_parameters(encoded)
    except (ValueError,TypeError):
        return False
    return (value.type==Type.ID and value.version==19 and value.time_cost==3
            and value.memory_cost==65536 and value.parallelism==2
            and value.hash_len==32 and value.salt_len==16)


def verify_password(engine,encoded,password):
    from argon2.exceptions import VerificationError,InvalidHashError

    try:
        return engine.verify(encoded,password)
    except (VerificationError,InvalidHashError,ValueError,TypeError):
        return False
