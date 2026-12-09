from datetime import datetime, timedelta, timezone
import pytest


class FakeOS:
    idle = 0
    visible = True

    def idle_seconds(self):
        return self.idle

    def status_visible(self):
        return self.visible


class FakeClock:
    def __init__(self):
        self.wall = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.elapsed = 0.0

    def utc_now(self):
        return self.wall

    def monotonic(self):
        return self.elapsed

    def advance(self, seconds):
        if seconds < 0:
            raise ValueError('negative elapsed time')
        self.elapsed += seconds
        self.wall += timedelta(seconds=seconds)


class FakeTransport:
    online = True
    delay = 0

    def exchange(self, payload, *, timeout):
        if not self.online:
            raise ConnectionError('offline')
        if timeout <= 0 or self.delay > timeout:
            raise TimeoutError('deadline exceeded')
        return b'ok'


@pytest.fixture
def fake_os():
    return FakeOS()


@pytest.fixture
def fake_clock():
    return FakeClock()


@pytest.fixture
def fake_transport():
    return FakeTransport()
