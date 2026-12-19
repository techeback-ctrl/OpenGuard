"""Scoped, signed policy publication and read-only device retrieval in the lab."""
import json
from contextlib import closing

from server.db import connect
from server.device_auth import consented_device, now_us
from server.nt6_catalog import latest_catalog
from shared.policy import binding, canonical, sign_policy, valid_key, verify_policy
from shared.policy_crypto import open_json, seal_json


class Policies:
    def __init__(self, path, key_for_device, storage_key, clock=now_us, *, consent=None):
        if not callable(key_for_device) or not valid_key(storage_key):
            raise ValueError("explicit policy key provider and storage key required")
        self.path, self.key_for_device = path, key_for_device
        self.storage_key, self.clock = storage_key, clock
        self.consent = consent

    def _key(self, device):
        key = self.key_for_device(device)
        if not valid_key(key) or key == self.storage_key:
            raise ValueError("device signing key unavailable")
        return key

    def publish(self, value):
        """Internal synthetic fixture publication, not a parent write endpoint."""
        from shared.policy import validate_policy

        validate_policy(value)
        device, child = value["scope"]["device_id"], value["scope"]["child_id"]
        version = value["version"]
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("""SELECT policy_version FROM device WHERE device_id=?
                                AND child_id=? AND status='active'""", (device, child)).fetchone()
            if row is None or version <= row[0]:
                raise ValueError("invalid publication scope or stale revision")
            signed = self.store_revision(db,value)
            db.commit()
            return signed

    def store_revision(self,db,value):
        """Shared signed write; caller owns the transaction and authorization."""
        if not db.in_transaction:
            raise ValueError("policy publication requires a transaction")
        current_catalog = latest_catalog(db)
        if current_catalog is not None:
            value = {**value, "safety_constraints": {"nt6_required": True, "nt6_catalog": current_catalog}}
        device,child = value["scope"]["device_id"],value["scope"]["child_id"]
        signed = sign_policy(value,self._key(device))
        version,aad = value["version"],binding(value)
        rules = {k:value[k] for k in ("app_rules","domain_rules")}
        db.execute("""INSERT INTO policy_version VALUES (?,?,?,?,?,?,?,?,?)""",
                   (value["policy_id"],device,child,version,
                    canonical(value["quota"]).decode("ascii"),value["schedule"],
                    seal_json(rules,self.storage_key,aad+b"rules"),
                    seal_json(value["safety_constraints"],self.storage_key,aad+b"safety"),
                    bytes.fromhex(signed["integrity_marker"])))
        db.execute("UPDATE device SET policy_version=? WHERE device_id=?",(version,device))
        return signed

    def read_revision(self,db,device,child,version):
        if version==0:
            return None
        row = db.execute("""SELECT * FROM policy_version
                            WHERE device_id=? AND child_id=? AND version=?""",
                         (device,child,version)).fetchone()
        if row is None:
            raise ValueError("missing policy revision")
        return self._envelope(row)

    def _envelope(self, row):
        pid, device, child, version, quota, schedule, rules, safety, marker = row
        value = {"policy_id": pid, "version": version, "scope": {"device_id": device, "child_id": child},
                 "quota": json.loads(quota), "schedule": schedule}
        aad = binding(value)
        decoded_rules = open_json(rules, self.storage_key, aad + b"rules")
        if not isinstance(decoded_rules, dict) or set(decoded_rules) != {"app_rules", "domain_rules"}:
            raise ValueError("invalid stored policy rules")
        value.update(decoded_rules)
        value["safety_constraints"] = open_json(safety, self.storage_key, aad + b"safety")
        value["integrity_marker"] = marker.hex()
        verify_policy(value, self._key(device), device, child)
        return value

    def provision_key(self, token):
        """Read only the active, consented bearer device's derived key."""
        with closing(connect(self.path)) as db:
            db.execute("BEGIN")
            row = consented_device(db, token, self.clock(), self.consent)
            if row is None:
                return 401, None
            try:
                key = self._key(row[0])
                if key == bytes(32):
                    raise ValueError("device signing key unavailable")
                return 200, {"device_id": row[0], "child_id": row[1], "policy_key": key.hex()}
            except (ValueError, TypeError, KeyError):
                return 503, None

    def latest(self, token):
        with closing(connect(self.path)) as db:
            db.execute("BEGIN")
            identity = consented_device(db, token, self.clock(), self.consent)
            if identity is None:
                return 401, None
            device, child, version, _ = identity
            if version == 0:
                return 404, None
            row = db.execute("""SELECT * FROM policy_version
                              WHERE device_id=? AND child_id=? AND version=?""",
                             (device, child, version)).fetchone()
            if row is None:
                return 503, None
            try:
                return 200, self._envelope(row)
            except (ValueError, TypeError, AttributeError, KeyError):
                return 503, None
