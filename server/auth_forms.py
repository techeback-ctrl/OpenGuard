"""Bounded native forms and a signed, expiring pre-login CSRF challenge."""
import hmac
import re
import secrets
from urllib.parse import parse_qsl

from server.report_ui import safe

NONCE = re.compile(r"[A-Za-z0-9_-]{43}")
CHALLENGE_SECONDS = 600


def same_origin(request):
    origins = request.headers.getlist("origin")
    return safe(request) and origins==[str(request.base_url).rstrip("/")]


async def read_form(request,required,*,optional=frozenset()):
    media = request.headers.get("content-type","").split(";")[0].strip().lower()
    if media!="application/x-www-form-urlencoded":
        return None
    raw = bytearray()
    try:
        async for chunk in request.stream():
            if len(raw)+len(chunk)>8192:
                return None
            raw.extend(chunk)
        pairs = parse_qsl(raw.decode("ascii"),keep_blank_values=True,strict_parsing=True,
                          max_num_fields=len(required | optional),encoding="utf-8",errors="strict")
        values = dict(pairs)
        return values if len(pairs)==len(values) and required <= set(values) <= required | optional else None
    except (ValueError,UnicodeError):
        return None


def signature(key,challenge):
    return hmac.digest(key,b"OGK-LOGIN-CSRF-V1\0"+challenge.encode("ascii"),"sha256").hex()


def new_challenge(auth):
    challenge = secrets.token_urlsafe(32)+"."+str(auth.clock()+CHALLENGE_SECONDS*1_000_000)
    return challenge,signature(auth.key,challenge)


def valid_challenge(auth,cookie,csrf):
    if not isinstance(cookie,str) or len(cookie)>80 or not cookie.isascii():
        return False
    nonce,separator,expiry = cookie.partition(".")
    if not separator or not NONCE.fullmatch(nonce) or not expiry.isdecimal():
        return False
    remaining = int(expiry)-auth.clock()
    return (0<remaining<=CHALLENGE_SECONDS*1_000_000 and isinstance(csrf,str)
            and csrf.isascii() and len(csrf)==64
            and hmac.compare_digest(signature(auth.key,cookie),csrf))
