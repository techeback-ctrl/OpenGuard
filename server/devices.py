"""Current device presence only; no heartbeat history or quota grants."""
from contextlib import closing
from collections import OrderedDict
from shared.commands import DAY_US, VN_OFFSET_US, local_day
from datetime import date

from server.db import connect
from server.audit_store import pending_previews
from server.device_auth import consented_device, now_us

HEARTBEAT_SECONDS = 60
# Lab presence tolerance: three missed periods. Not a policy validity TTL.
OFFLINE_US = 3 * HEARTBEAT_SECONDS * 1_000_000


def presence(last_seen, now, status="active"):
    if status != "active":
        return "revoked"
    if last_seen is None or not 0 <= now - last_seen < OFFLINE_US:
        return "offline"
    return "online"


def valid_heartbeat(data):
    required = {"status", "policy_version", "quota_period", "quota_used_sec"}
    if not isinstance(data, dict) or not required <= data.keys() <= required | {"device_id", "remaining_sec"}:
        return False
    if "remaining_sec" in data and (type(data["remaining_sec"]) is not int
                                    or not 0 <= data["remaining_sec"] <= 2**31-1):
        return False
    if "device_id" in data and (not isinstance(data["device_id"], str)
                                or not 1 <= len(data["device_id"]) <= 128):
        return False
    if not isinstance(data["status"], str) or data["status"] not in ("online", "idle", "locked"):
        return False
    if type(data["policy_version"]) is not int or not 0 <= data["policy_version"] < 2**63:
        return False
    if type(data["quota_used_sec"]) is not int or not 0 <= data["quota_used_sec"] <= 86400:
        return False
    try:
        period = data["quota_period"]
        return isinstance(period, str) and len(period) == 10 and date.fromisoformat(period).isoformat() == period
    except ValueError:
        return False


class Devices:
    def __init__(self, path, clock=now_us, *, fields=None, consent=None):
        self.path, self.clock, self.fields = path, clock, fields
        self.consent = consent
        self.balances = OrderedDict()

    def update_balance(self, device, child, latest, data, now):
        self.balances.pop(device, None)
        while self.balances and (len(self.balances) >= 10000 or
                                 next(iter(self.balances.values()))[0] <= now-OFFLINE_US):
            self.balances.popitem(last=False)
        if (latest and data["policy_version"] == latest and data["quota_period"] == local_day(now)
                and "remaining_sec" in data):
            self.balances[device] = (now, child, latest, data["remaining_sec"], data["status"] == "online")

    def attach_balances(self, model):
        now = model["server_time_utc"]
        for child in model["children"]:
            for device in child["devices"]:
                value = self.balances.get(device["device_id"])
                if (value and device["presence"] == "online" and local_day(value[0]) == local_day(now)
                        and value[:3] == (device["last_seen"], child["child_id"], device["published_version"])):
                    seen = value[0]
                    midnight = seen + DAY_US - (seen + VN_OFFSET_US) % DAY_US
                    device.update(remaining_sec=value[3], balance_running=value[4],
                                  balance_until_us=min(seen + OFFLINE_US, midnight))

    def heartbeat(self, token, data):
        if not valid_heartbeat(data):
            return 400, None
        with closing(connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            now = self.clock()
            row = consented_device(db, token, now, self.consent)
            if row is None:
                return 401, None
            device, child, latest, last_seen = row
            if data.get("device_id", device) != device:
                return 403, None
            if data["policy_version"] > latest or (last_seen is not None and now < last_seen):
                return 409, None
            try:
                pending = [] if self.fields is None else pending_previews(db, self.fields, device, child, now)
            except ValueError:
                return 503, None
            db.execute("UPDATE device SET last_seen=? WHERE device_id=?", (now, device))
            db.commit()
            self.update_balance(device, child, latest, data, now)
            return 200, {"server_time_utc": now, "latest_policy_version": latest, "pending_commands": pending}
