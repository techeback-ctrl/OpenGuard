from datetime import timedelta
import pytest
from shared.interfaces import OS, Clock, Transport


def test_os(fake_os):
    assert isinstance(fake_os, OS)
    assert fake_os.idle_seconds() == 0
    fake_os.idle = 300
    assert fake_os.idle_seconds() == 300
    assert fake_os.status_visible()
    fake_os.visible = False
    assert not fake_os.status_visible()


def test_clock(fake_clock):
    assert isinstance(fake_clock, Clock)
    start = fake_clock.utc_now()
    fake_clock.advance(60)
    assert fake_clock.monotonic() == 60
    assert fake_clock.utc_now() == start + timedelta(seconds=60)
    fake_clock.wall -= timedelta(hours=1)
    assert fake_clock.monotonic() == 60
    assert fake_clock.utc_now() < start


def test_transport(fake_transport):
    assert isinstance(fake_transport, Transport)
    assert fake_transport.exchange(b'hello', timeout=1) == b'ok'
    fake_transport.online = False
    with pytest.raises(ConnectionError):
        fake_transport.exchange(b'hello', timeout=1)
    fake_transport.online = True
    fake_transport.delay = 2
    with pytest.raises(TimeoutError):
        fake_transport.exchange(b'hello', timeout=1)
