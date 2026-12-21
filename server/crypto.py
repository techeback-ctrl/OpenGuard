"""Server-only Lab keys for profile and audit fields, separate from pairing MACs."""
import hmac

from shared.policy import canonical
from shared.policy_crypto import open_json, seal_json


class PrivateFields:
    def __init__(self, root):
        if not isinstance(root, bytes) or len(root) < 32:
            raise ValueError("explicit Server key required")
        self._alias = hmac.digest(root, b"OGK-CHILD-ALIAS-V1", "sha256")
        self._device = hmac.digest(root, b"OGK-DEVICE-NAME-V1", "sha256")
        self._band = hmac.digest(root, b"OGK-CHILD-AGE-V1", "sha256")
        self._actor = hmac.digest(root, b"OGK-AUDIT-ACTOR-V1", "sha256")
        self._receipt = hmac.digest(root, b"OGK-RECEIPT-ACTOR-V1", "sha256")

    def seal_alias(self, child, parent, value):
        return seal_json(_text(value), self._alias, canonical(["child.display_alias", child, parent]))

    def open_alias(self, child, parent, value):
        return _text(open_json(value, self._alias, canonical(["child.display_alias", child, parent])))

    def seal_device_name(self, parent, child, ident, value):
        return seal_json(_text(value), self._device, canonical(["device.name", parent, child, ident]))

    def open_device_name(self, parent, child, ident, value):
        return _text(open_json(value, self._device, canonical(["device.name", parent, child, ident])))

    def seal_band(self, child, value):
        return seal_json(_text(value), self._band, canonical(["child.age_band", child]))

    def open_band(self, child, value):
        return _text(open_json(value, self._band, canonical(["child.age_band", child])))

    def seal_actor(self, ident, child, device, stamp, actor):
        scope = canonical(["audit_entry.actor", ident, child, device, stamp])
        return seal_json(_text(actor), self._actor, scope)

    def open_actor(self, ident, child, device, stamp, value):
        scope = canonical(["audit_entry.actor", ident, child, device, stamp])
        return _text(open_json(value, self._actor, scope))

    def receipt_actor(self, digest, child, generation, actor):
        data = canonical([digest.hex(), child, generation, _text(actor)])
        return hmac.digest(self._receipt, data, "sha256")


def _text(value):
    if not isinstance(value, str) or not value:
        raise ValueError("invalid private field")
    return value
