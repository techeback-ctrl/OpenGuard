"""Product-only credential gate; original synthetic quota accounting unchanged."""
from agent.time.native_runtime import NativeQuota


class ManagedQuota(NativeQuota):
    activity=None

    def activity_policy(self,*,active=False):
        with self.lock:
            sample=self._sample(self.clock())
            if active and not sample.active:
                return None
            policy,_=self.runtime.verified_view(sample)
            return policy

    def tick(self):
        view=super().tick()
        producer=self.activity
        if producer is not None:
            with self.lock:
                sample=self._sample(self.clock())
                if view["collection"] is not True or not sample.managed:
                    producer.discard()
                else:
                    if not sample.active or view["restricted"]:
                        producer.foreground(None,None,False)
                    if view["warning_sec"]!=producer.warning or view["restricted"]!=producer.restricted:
                        policy=self.activity_policy()
                        producer.quota(policy["policy_id"] if policy else None,view)
        return view

    def clear(self,reason):
        super().clear(reason)
        if self.activity is not None:
            self.activity.discard()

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
