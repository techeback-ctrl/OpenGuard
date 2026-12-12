"""Canonical one-time code shared by the issuer, the pipe and the Agent."""

ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
CODE_LENGTH = 8


def valid_pairing_code(code):
    return (isinstance(code, str) and len(code) == CODE_LENGTH
            and all(char in ALPHABET for char in code))
