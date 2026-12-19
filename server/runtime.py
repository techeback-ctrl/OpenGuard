"""Single-process HTTPS/WSS for an isolated Lab. Loopback unless explicitly configured."""
import argparse
import hmac
import ipaddress
import logging
import os
from pathlib import Path
import re
import sqlite3
import ssl
import sys
from contextlib import closing
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import uvicorn
from cryptography import x509
from cryptography.x509.verification import PolicyBuilder, Store, VerificationError

from server.app import create_app
from server.consent_crypto import ConsentCipher
from server.lab_endpoint import LOOPBACK, LabEndpoint
from server.private_schema import PROTECTED
from shared.commands import valid_command_id
from shared.policy import valid_key

NAMES = ("ENROLLMENT", "CONSENT", "PARENT_AUTH", "POLICY_STORAGE",
         "POLICY_SIGNING", "COMMAND_STORAGE", "EVENT_STORAGE")


def read_keys(env):
    values = {}
    for name in NAMES:
        value = env.get(f"OGK_{name}_KEY", "")
        if not re.fullmatch(r"[0-9a-fA-F]{64}", value):
            raise ValueError("invalid key configuration")
        values[name] = bytes.fromhex(value)
    if len(set(values.values())) != len(NAMES) or bytes(32) in values.values():
        raise ValueError("independent keys required")
    return values


def policy_key(root, device):
    if not valid_key(root) or not valid_command_id(device):
        raise ValueError("invalid signing scope")
    return hmac.digest(root, b"OGK-POLICY-DEVICE-V1\0" + device.encode("ascii"), "sha256")


def local_context(directory, host=LOOPBACK):
    ca, leaf, key = (directory / name for name in ("ca.pem", "server.pem", "server.key"))
    if any(path.is_symlink() or not path.is_file() for path in (ca, leaf, key)):
        raise ValueError("TLS files required")
    if os.name == "posix" and key.stat().st_mode & 0o077:
        raise ValueError("private TLS key required")
    authorities = x509.load_pem_x509_certificates(ca.read_bytes())
    chain = x509.load_pem_x509_certificates(leaf.read_bytes())
    if len(authorities) != 1 or not chain:
        raise ValueError("one lab authority and a server certificate required")
    builder = PolicyBuilder().store(Store(authorities))
    builder.build_server_verifier(x509.IPAddress(ipaddress.ip_address(host))).verify(chain[0], chain[1:])
    if host == LOOPBACK:
        builder.build_server_verifier(x509.DNSName("localhost")).verify(chain[0], chain[1:])
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(leaf, key, password=lambda: b"")
    return context


def check_database(path, initialize):
    if not path.is_absolute() or path.is_symlink() or not path.parent.is_dir():
        raise ValueError("absolute private database path required")
    if os.name == "posix" and path.parent.stat().st_mode & 0o077:
        raise ValueError("private database directory required")
    for suffix in ("-wal", "-shm", "-journal"):
        sidecar = path.with_name(path.name + suffix)
        if sidecar.is_symlink() or (initialize and sidecar.exists()):
            raise ValueError("unexpected SQLite sidecar")
    if initialize:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        return
    if not path.is_file():
        raise ValueError("initialize the database first")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA user_version").fetchone() != (PROTECTED[8],):
            raise ValueError("full protected database required")


def database_app(db, keys, provision_policy_keys, *, nt6_operator_token=None):
    signing = keys["POLICY_SIGNING"]
    if nt6_operator_token is not None and nt6_operator_token.lower() in {key.hex() for key in keys.values()}:
        raise ValueError("independent NT6 operator credential required")
    return create_app(db_path=db, enrollment_key=keys["ENROLLMENT"],
                     consent_cipher=ConsentCipher(keys["CONSENT"]), parent_auth_key=keys["PARENT_AUTH"],
                     policy_keys=lambda device: policy_key(signing, device),
                     policy_storage_key=keys["POLICY_STORAGE"], command_storage_key=keys["COMMAND_STORAGE"],
                     event_storage_key=keys["EVENT_STORAGE"], event_domains=("school.test", "game.test"),
                     provision_policy_keys=provision_policy_keys, nt6_operator_token=nt6_operator_token)


def configuration(db, tls_dir, port, env, *, initialize=False, lab_ip=None, peers=(), provision_policy_keys=False):
    endpoint = LabEndpoint.parse(port, lab_ip, peers)
    if type(provision_policy_keys) is not bool or (provision_policy_keys and endpoint.host == LOOPBACK):
        raise ValueError("policy provisioning requires explicit isolated LAN configuration")
    keys = read_keys(env)
    context = local_context(tls_dir, endpoint.host)
    # Require the pinned protocol implementation and report calendar before touching SQLite.
    from uvicorn.protocols.websockets.websockets_sansio_impl import WebSocketsSansIOProtocol
    ZoneInfo("Asia/Ho_Chi_Minh")
    check_database(db, initialize)
    app = database_app(db, keys, provision_policy_keys, nt6_operator_token=env.get("OGK_NT6_OPERATOR_TOKEN"))
    config = uvicorn.Config(endpoint.protect(app), host=endpoint.host, port=port, workers=1, lifespan="on",
                            ssl_context_factory=lambda *_: context, proxy_headers=False,
                            server_header=False, access_log=False, log_config=None, ws_max_size=16384,
                            ws="websockets-sansio",
                            ws_per_message_deflate=False, timeout_graceful_shutdown=10)
    config.load()
    if config.ws_protocol_class is not WebSocketsSansIOProtocol:
        raise RuntimeError("WSS unavailable")
    return config


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description="Isolated OGK Lab. Default 127.0.0.1.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--init", action="store_true", help="Create a new empty Lab DB without listening.")
    mode.add_argument("--serve", action="store_true", help="Run an existing initialized Lab DB.")
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--tls-dir", required=True, type=Path)
    parser.add_argument("--port", type=int, default=8443)
    parser.add_argument("--lab-ip", action="append", help="One assigned private IPv4 in an authorized Lab.")
    parser.add_argument("--allow-peer", action="append", default=[], help="One approved private IPv4 per client.")
    parser.add_argument("--provision-policy-keys", action="store_true",
                        help="Enable scoped key delivery on the explicitly authorized private LAN.")
    args = parser.parse_args()
    # Only this dedicated CLI process configures diagnostics. F4 audit is stored by the app.
    logging.disable(logging.CRITICAL)
    try:
        if args.lab_ip and len(args.lab_ip) != 1:
            raise ValueError("select exactly one Lab IP")
        config = configuration(args.db, args.tls_dir, args.port, os.environ, initialize=args.init,
                               lab_ip=args.lab_ip[0] if args.lab_ip else None, peers=args.allow_peer,
                               provision_policy_keys=args.provision_policy_keys)
        if args.serve:
            uvicorn.Server(config).run()
    except (ImportError, SystemExit, ZoneInfoNotFoundError):
        sys.exit("Server startup failed. Check the local port and dependencies.")
    except (ValueError, OSError, RuntimeError, sqlite3.Error, VerificationError):
        sys.exit("Server configuration rejected. Check private paths, keys, certificate and database mode.")


if __name__ == "__main__":
    main()
