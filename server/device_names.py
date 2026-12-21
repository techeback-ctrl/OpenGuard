"""Parent-owned device names. A reservation has no credentials or device privileges."""
from contextlib import closing
import sqlite3
import unicodedata
import uuid

from server.commands import parent_identity
from server.db import connect
from shared.policy import valid_id

MAX_DEVICES = 500


class Unavailable(Exception):
    """The pending device was cancelled, paired or belongs to a different scope."""


def normalized_name(value):
    if not isinstance(value, str):
        return None
    name = " ".join(part for part in unicodedata.normalize("NFC", value).split(" ") if part)
    if not 1 <= len(name) <= 40 or not any(c.isalnum() for c in name):
        return None
    if not all(c.isalnum() or c in " -_.'()" for c in name):
        return None
    return name


def fallback(device):
    return "Máy Windows · " + device[:6].upper()


def registrations(db, fields, parent, child=None):
    rows = db.execute("""SELECT r.registration_id,r.child_id,r.display_name,r.device_id
        FROM device_registration r JOIN child c ON c.id=r.child_id
        WHERE c.parent_id=? AND (? IS NULL OR c.id=?) ORDER BY r.rowid""", (parent, child, child))
    for ident, scope, sealed, paired in rows:
        try:
            name = fields.open_device_name(parent, scope, ident, sealed)
        except ValueError:
            name = None
        yield ident, scope, name, paired


def directory(db, fields, parent, child=None):
    names, pending, unnamed = {}, {}, set()
    for ident, scope, name, device in registrations(db, fields, parent, child):
        if device and name:
            names[device] = name
        elif not device:
            pending.setdefault(scope, []).append((ident, name))
    # Older installations have no name. Use installation order, independent of status or last_seen.
    rows = db.execute("""SELECT d.device_id, row_number() OVER (PARTITION BY d.child_id ORDER BY d.rowid)
        FROM device d JOIN child c ON c.id=d.child_id
        WHERE c.parent_id=? AND (? IS NULL OR c.id=?)""", (parent, child, child))
    for ident, number in rows:
        if ident not in names:
            names[ident] = f"Máy Windows {number:02d}"
            unnamed.add(ident)
    return names, pending, unnamed


def names_for_parent(db, fields, parent, child=None):
    return directory(db, fields, parent, child)[0]


def names_for_child(db, fields, child):
    # Callers have already authenticated the specific child in the same read transaction.
    row = db.execute("SELECT parent_id FROM child WHERE id=?", (child,)).fetchone()
    return names_for_parent(db, fields, row[0], child) if row else {}


def page_names(enrollment, session):
    with closing(connect(enrollment.path)) as db:
        db.execute("BEGIN")
        parent = parent_identity(db, session, enrollment.clock())
        return names_for_parent(db, enrollment.fields, parent) if parent else {}


def clear_code(db, parent, child, registration):
    row = db.execute("""SELECT r.code_digest FROM device_registration r JOIN child c ON c.id=r.child_id
        WHERE r.registration_id=? AND c.parent_id=? AND r.child_id=? AND r.device_id IS NULL""",
                     (registration, parent, child)).fetchone()
    if not row:
        raise Unavailable
    if row[0] is not None:
        db.execute("DELETE FROM enrollment_binding WHERE code_digest=? AND device_id IS NULL", row)
        db.execute("DELETE FROM enrollment WHERE code_digest=? AND consumed_at IS NULL", row)


def cancel(db, parent, registration):
    row = db.execute("""SELECT r.child_id FROM device_registration r JOIN child c ON c.id=r.child_id
        WHERE c.parent_id=? AND r.registration_id=? AND r.device_id IS NULL""", (parent, registration)).fetchone()
    if not row:
        raise Unavailable
    clear_code(db, parent, row[0], registration)
    db.execute("DELETE FROM device_registration WHERE registration_id=? AND device_id IS NULL", (registration,))
    return 200, {}


def duplicate(db, fields, parent, child, name, exclude=None):
    names, pending, _ = directory(db, fields, parent, child)
    names.update(pending.get(child, []))
    return any(ident != exclude and other and name.casefold() == other.casefold()
               for ident, other in names.items())


def create(db, fields, parent, child, name):
    if not db.execute("SELECT 1 FROM child WHERE id=? AND parent_id=?", (child, parent)).fetchone():
        return 403, None
    count = db.execute("""SELECT
        (SELECT count(*) FROM device d JOIN child c ON c.id=d.child_id WHERE c.parent_id=?) +
        (SELECT count(*) FROM device_registration r JOIN child c ON c.id=r.child_id
         WHERE c.parent_id=? AND r.device_id IS NULL)""", (parent, parent)).fetchone()[0]
    if count >= MAX_DEVICES or duplicate(db, fields, parent, child, name):
        return 409, None
    ident = str(uuid.uuid4())
    sealed = fields.seal_device_name(parent, child, ident, name)
    db.execute("INSERT INTO device_registration VALUES (?,?,?,NULL,NULL)", (ident, child, sealed))
    return 201, {"registration_id": ident}


def rename(db, fields, parent, device, name):
    row = db.execute("""SELECT d.child_id FROM device d JOIN child c ON c.id=d.child_id
        WHERE c.parent_id=? AND d.device_id=?""", (parent, device)).fetchone()
    if not row:
        return 403, None
    child = row[0]
    if duplicate(db, fields, parent, child, name, device):
        return 409, None
    sealed = fields.seal_device_name(parent, child, device, name)
    db.execute("""INSERT INTO device_registration VALUES (?,?,?,NULL,?)
               ON CONFLICT(device_id) DO UPDATE SET display_name=excluded.display_name""",
               (device, child, sealed, device))
    return 200, {}


def update(enrollment, session, action, ident, value):
    name = normalized_name(value)
    if not valid_id(ident) or (action != "cancel" and not name):
        return 400, None
    try:
        with closing(connect(enrollment.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            parent = parent_identity(db, session, enrollment.clock())
            if not parent:
                return 403, None
            if action == "cancel":
                result = cancel(db, parent, ident)
            else:
                operation = {"create": create, "rename": rename}[action]
                result = operation(db, enrollment.fields, parent, ident, name)
            db.commit()
            return result
    except Unavailable:
        return 409, None
    except (sqlite3.Error, ValueError):
        return 503, None
