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


@pytest.fixture
def synthetic_agent_storage(monkeypatch):
    """Real SQLite state with process-local test keys and simulated Windows identity."""
    import secrets
    from agent.service import components, ipc, product
    from agent.storage import credential_vault

    keys = {}
    def directory(path, *, create=True):
        if create is True:
            path.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not path.is_dir():
            raise ValueError("missing private directory")
        return path
    def load(path, name, *, initialize):
        # Match load_key: initialize allows creation but reopens an existing key.
        if initialize and name not in keys:
            keys[name] = secrets.token_bytes(32)
        return keys[name]
    monkeypatch.setattr(ipc, "safe_sid", lambda value: value)
    monkeypatch.setattr(product, "private_directory", directory)
    for module in (components, credential_vault):
        monkeypatch.setattr(module, "private_directory", directory)
        monkeypatch.setattr(module, "verify_private", lambda *_: None)
        monkeypatch.setattr(module, "current_sid", lambda: "synthetic-owner")
        monkeypatch.setattr(module, "load_key", load)
    return keys
