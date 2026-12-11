"""Minimal transient observation from a trusted, consent-bound Lab sampler."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Sample:
    managed: bool
    foreground: bool
    locked: bool
    sleeping: bool
    visible: bool
    idle_sec: int
    nt6: bool = False

    def __post_init__(self):
        flags = (self.managed,self.foreground,self.locked,self.sleeping,self.visible,self.nt6)
        if any(type(v) is not bool for v in flags) or type(self.idle_sec) is not int or self.idle_sec<0:
            raise ValueError("strict synthetic session sample required")

    @property
    def active(self):
        return (self.managed and self.foreground and not self.locked and not self.sleeping
                and self.visible and self.idle_sec<300 and not self.nt6)
