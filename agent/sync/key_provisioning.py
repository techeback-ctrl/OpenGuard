"""Core-only first provisioning; existing protected key is never replaced."""
from agent.sync.credentials import view_request
from shared.policy import valid_hash


class ProvisionedPolicyKey:
    def __init__(self, credentials):
        self.credentials = credentials

    def __call__(self, device, child):
        credentials = self.credentials
        scope = {"device_id": device, "child_id": child}
        with credentials.lock:
            if credentials.scope() != scope:
                raise ValueError("paired device policy key required")
            key = credentials.vault.policy_key(credentials.record)
            if key is not None:
                return key
            token = credentials()
            if token is None:
                raise ValueError("device policy key unavailable")
            reply = view_request(credentials.transport, credentials, token, "/device/policy-key")
            if (set(reply) != {"device_id", "child_id", "policy_key"}
                    or any(reply[name] != value for name, value in scope.items())
                    or not valid_hash(reply["policy_key"]) or reply["policy_key"] == "0"*64):
                raise ValueError("invalid scoped policy key")
            key = bytes.fromhex(reply["policy_key"])
            credentials.vault.save_policy_key(credentials.record, key)
            return key
