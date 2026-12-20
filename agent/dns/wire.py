"""DNS wire subset for bounded loopback Lab requests (IN A/AAAA/CNAME)."""
import secrets
import socket
import struct
import time

from dnslib import DNSRecord,DNSHeader,DNSQuestion,QTYPE,RCODE,DNSError,RR,CNAME

from shared.domain_categories import normalize

MAX_WIRE = 4096
UDP_MAX = 512
TIMEOUT = 1.0
TYPES = (QTYPE.A,QTYPE.AAAA,QTYPE.CNAME)


def parse_query(wire):
    if not 12<=len(wire)<=MAX_WIRE:
        raise ValueError("invalid DNS size")
    query = DNSRecord.parse(wire)
    if (query.header.qr or query.header.opcode or len(query.questions)!=1
            or query.rr or query.auth or any(r.rtype!=QTYPE.OPT for r in query.ar)
            or query.q.qclass!=1):
        raise ValueError("unsupported DNS query")
    return query


def clean_query(name,qtype):
    # Fresh transaction ID, ordinary IN question; never forward EDNS options,
    # source user identity, cookies, arbitrary additional records or flags.
    return DNSRecord(DNSHeader(id=secrets.randbelow(65536),rd=1),
                     q=DNSQuestion(name,qtype,1))


def error_reply(query,rcode):
    response = query.reply(ra=1,aa=0)
    response.header.rcode = rcode
    return response


def malformed_reply(wire):
    ident = int.from_bytes(wire[:2],"big") if len(wire)>=2 else 0
    return DNSRecord(DNSHeader(id=ident,qr=1,rcode=RCODE.FORMERR)).pack()


def read_exact(sock,length,deadline):
    data = bytearray()
    while len(data)<length:
        left = deadline-time.monotonic()
        if left<=0:
            raise TimeoutError("DNS frame timed out")
        sock.settimeout(left)
        chunk = sock.recv(length-len(data))
        if not chunk:
            raise EOFError("DNS frame closed")
        data.extend(chunk)
    return bytes(data)


def read_frame(sock,deadline):
    size = struct.unpack("!H",read_exact(sock,2,deadline))[0]
    if not 12<=size<=MAX_WIRE:
        raise ValueError("invalid DNS frame")
    return read_exact(sock,size,deadline)


def frame(wire):
    if not 12<=len(wire)<=MAX_WIRE:
        raise ValueError("invalid DNS frame")
    return struct.pack("!H",len(wire))+wire


def exchange(query,endpoint,tcp=False):
    if endpoint[0] not in ("127.0.0.1","::1"):
        raise ValueError("explicit loopback DNS exchange required")
    return _exchange(query, endpoint, tcp)


def _exchange(query, endpoint, tcp):
    raw = query.pack()
    kind = socket.SOCK_STREAM if tcp else socket.SOCK_DGRAM
    family = socket.AF_INET6 if endpoint[0]=="::1" else socket.AF_INET
    with socket.socket(family,kind) as sock:
        sock.settimeout(TIMEOUT)
        sock.connect(endpoint)
        if tcp:
            sock.sendall(frame(raw))
            result = read_frame(sock,time.monotonic()+TIMEOUT)
        else:
            sock.send(raw)
            result = sock.recv(MAX_WIRE+1)
    if len(result)>MAX_WIRE:
        raise ValueError("oversized upstream")
    reply = DNSRecord.parse(result)
    if (not reply.header.qr or reply.header.opcode or reply.header.id!=query.header.id
            or len(reply.questions)!=1 or reply.q!=query.q):
        raise ValueError("mismatched resolver response")
    return reply


def resolve_upstream(name,qtype,endpoint):
    query = clean_query(name,qtype)
    reply = exchange(query,endpoint)
    if reply.header.tc:
        reply = exchange(query,endpoint,True)
    if reply.header.tc:
        raise ValueError("resolver returned truncated TCP reply")
    return reply
