"""Authorized local provisioning for an existing auth-enabled OGK database."""
import argparse
import getpass
import os
import sqlite3
import sys
from pathlib import Path
from contextlib import closing

from server.auth import provision_parent
from server.db import connect
from server.private_schema import PROTECTED


def main():
    parser = argparse.ArgumentParser(description="Provision a parent account in an existing Lab database.")
    parser.add_argument("--db",required=True,type=Path)
    args = parser.parse_args()
    if not sys.stdin.isatty() or not sys.stderr.isatty() or not args.db.is_file():
        parser.error("existing database and interactive terminal required")
    try:
        key = bytes.fromhex(os.environ.get("OGK_PARENT_AUTH_KEY",""))
        if len(key)!=32:
            raise ValueError("invalid key")
        identifier = input("Login identifier: ")
        password = getpass.getpass("Password (10 or more characters): ")
        if password!=getpass.getpass("Confirm password: "):
            raise ValueError("password mismatch")
        # Check schema without creating or upgrading a database behind the operator.
        with closing(connect(args.db)) as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version not in (PROTECTED[7], PROTECTED[8]):
                raise ValueError("authentication schema required")
        parent = provision_parent(args.db,key,identifier,password)
    except (ValueError,sqlite3.Error,EOFError):
        raise SystemExit("Account provisioning rejected; check configuration and identifier.") from None
    print("Parent created. ID: "+parent)


if __name__=="__main__":
    main()
