"""Pure observation and transport ports; no platform or network imports."""
from datetime import datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class OS(Protocol):
    def idle_seconds(self) -> float:
        """Nonnegative idle duration in the managed session."""
        ...

    def status_visible(self) -> bool:
        """Whether the required status UI is available to that session."""
        ...


@runtime_checkable
class Clock(Protocol):
    def utc_now(self) -> datetime:
        """Timezone-aware UTC wall time; may jump, not trusted server time."""
        ...

    def monotonic(self) -> float:
        """Elapsed-time source; differences valid within one clock lifetime."""
        ...


@runtime_checkable
class Transport(Protocol):
    def exchange(self, payload: bytes, *, timeout: float) -> bytes:
        """Bounded exchange; raise ConnectionError or TimeoutError on failure.

        Concrete adapters must enforce authentication and TLS peer policy.
        This port does not define a wire format or authorize remote actions.
        """
        ...
