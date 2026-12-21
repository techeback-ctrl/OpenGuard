"""Parent-owned synthetic onboarding. No additional table or public registration."""
import hmac
import sqlite3
import unicodedata
import uuid
from contextlib import closing
from ipaddress import ip_address

from server import dashboard
from server.audit_store import append_audit
from server.commands import parent_identity
from server.db import connect
from shared.commands import valid_command_id
from shared.policy import canonical, valid_id
from shared.policy_crypto import seal_json


def profile_key(events):
    return hmac.digest(events.mac, b"OGK-PROFILE-AUDIT-V1", "sha256")


def profile_aad(ident, child, purpose):
    return canonical(["profile", ident, child, purpose])


def normalized_alias(value):
    name = unicodedata.normalize("NFC", value).strip(" ")
    if not 1 <= len(name) <= 40 or not any(c.isalpha() for c in name):
        return None
    if not all(c.isalnum() or c in " -'" for c in name):
        return None
    return name


class Profiles:
    def __init__(self, enrollment, events):
        self.enrollment = enrollment
        self.key = profile_key(events)

    def create(self, session, form, source):
        alias = normalized_alias(form["alias"])
        if not alias or form["age_band"] != "6-11" or not valid_command_id(form["creation_id"]):
            return 400
        try:
            source = str(ip_address(source))
        except ValueError:
            return 400
        try:
            with closing(connect(self.enrollment.path)) as db:
                db.execute("BEGIN IMMEDIATE")
                stamp = self.enrollment.clock()
                parent = parent_identity(db, session, stamp)
                if not parent:
                    return 403
                # A retry uses the same child ID even after audit expiry. Never trust a supplied owner.
                binding = canonical([parent, form["creation_id"]]).decode("ascii")
                child = self.enrollment.keyed(b"profile-create-v1", binding).hex()[:32]
                return self._store(db, parent, child, alias, form["age_band"], source, stamp)
        except (sqlite3.Error, ValueError):
            return 503

    def rename(self, session, child, alias):
        alias = normalized_alias(alias)
        if alias is None or not valid_id(child):
            return 400
        try:
            with closing(connect(self.enrollment.path)) as db:
                db.execute("BEGIN IMMEDIATE")
                parent = parent_identity(db, session, self.enrollment.clock())
                if parent is None:
                    return 403
                row = db.execute("SELECT display_alias FROM child WHERE id=? AND parent_id=?",
                                 (child, parent)).fetchone()
                if row is None:
                    return 403
                fields = self.enrollment.fields
                try:
                    current = fields.open_alias(child, parent, row[0])
                except ValueError:
                    current = None
                if current != alias:
                    db.execute("UPDATE child SET display_alias=? WHERE id=? AND parent_id=?",
                               (fields.seal_alias(child, parent, alias), child, parent))
                db.commit()
                return 303
        except (sqlite3.Error, ValueError):
            return 503

    def _store(self, db, parent, child, alias, band, source, stamp):
        fields = self.enrollment.fields
        existing = db.execute("SELECT display_alias,age_band FROM child WHERE parent_id=? AND id=?",
                              (parent, child)).fetchone()
        if existing:
            same = (fields.open_alias(child, parent, existing[0]) == alias
                    and fields.open_band(child, existing[1]) == band)
            return 303 if same else 409
        count = db.execute("SELECT count(*) FROM child WHERE parent_id=?", (parent,)).fetchone()[0]
        if count >= dashboard.MAX_CHILDREN:
            return 409
        db.execute("INSERT INTO child(id,parent_id,display_alias,age_band,timezone) VALUES (?,?,?,?,?)",
                   (child, parent, fields.seal_alias(child, parent, alias),
                    fields.seal_band(child, band), "Asia/Ho_Chi_Minh"))
        ident = "profile:" + str(uuid.uuid4())
        # Record the existence transition without copying profile fields into history.
        values = (source, None, {"status": "created"})
        sealed = tuple(seal_json(v, self.key, profile_aad(ident, child, purpose))
                       for v, purpose in zip(values, ("ip", "old", "new")))
        append_audit(db, fields, ident, parent, child, None, stamp, sealed)
        db.commit()
        return 303
