"""Product-only credential gate; original synthetic quota accounting unchanged."""
from agent.time.native_runtime import NativeQuota


class ManagedQuota(NativeQuota):
    def sync(self,stop,credentials):
        missing=False
        while not stop.is_set():
            token=credentials()
            if token is None:
                if not missing:
                    self.runtime.invalidate("credential_unavailable")
                self.clear("credential_unavailable")
                missing=True
            else:
                self.network(token)
                missing=False
            stop.wait(1)
