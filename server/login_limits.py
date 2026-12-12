"""Bounded ephemeral IP rate limit; no raw address or attempt history."""
import hmac
import time
from ipaddress import ip_address
from threading import Lock

IP_LIMIT = 20
GLOBAL_LIMIT = 60
WINDOW_SEC = 60


class LoginLimiter:
    def __init__(self,key,clock=time.monotonic):
        self.key,self.clock = key,clock
        self.lock = Lock()
        self.window = None
        self.total = 0
        self.counts = {}

    def allow(self,source):
        try:
            address = ip_address(source)
            if getattr(address,"ipv4_mapped",None) is not None:
                address = address.ipv4_mapped
        except (ValueError,TypeError):
            return False
        identity = hmac.digest(self.key,b"OGK-LOGIN-RATE-V1\0"+address.packed,"sha256")
        with self.lock:
            window = int(self.clock()//WINDOW_SEC)
            if self.window is None or window>self.window:
                self.window,self.total,self.counts = window,0,{}
            if window!=self.window or self.total>=GLOBAL_LIMIT:
                return False
            count = self.counts.get(identity,0)
            if count>=IP_LIMIT:
                return False
            self.counts[identity] = count+1
            self.total += 1
            return True
