"""T075: real Server startup retention without a device request."""
import asyncio

from test_enrollment import lab as base_lab, endpoint
from test_offline_sync import lab, device, earlier_device, event, batch, counts, SERVER_KEY, DOMAINS
from server.events import Events
from shared.events import RETENTION_US


def test_startup_retention_no_sync(lab, earlier_device):
    # The fixture deliberately seeds an already expired row with an earlier
    # synthetic server clock. No request is sent during the lifecycle check.
    path, service, app = lab
    device = earlier_device
    now = service.clock()
    events = Events(path, SERVER_KEY, DOMAINS, lambda: now-2_000_000, consent=service.has_consent)
    old = event(device, now-RETENTION_US-1_000_000)
    assert events.ingest(device["access_token"], batch([old]))[0] == 200
    assert counts(lab) == (1,1,1)

    async def lifecycle():
        async with app.router.lifespan_context(app):
            assert counts(lab) == (0,0,0)

    asyncio.run(lifecycle())

def test_periodic_server_retention_without_requests(lab, device):
    import time
    from server.app import create_app

    path, service, _ = lab
    app = create_app(db_path=path, enrollment_key=service.key,
                     consent_cipher=service.cipher, event_storage_key=SERVER_KEY,
                     event_domains=DOMAINS, retention_interval=0.025)
    now = service.clock()
    events = Events(path, SERVER_KEY, DOMAINS, lambda: now, consent=service.has_consent)
    value = event(device, now-RETENTION_US+500_000)
    assert events.ingest(device["access_token"],batch([value]))[0] == 200

    async def lifecycle():
        async with app.router.lifespan_context(app):
            deadline = time.monotonic()+5
            while counts(lab)!=(0,0,0):
                assert time.monotonic()<deadline
                await asyncio.sleep(0.025)
            assert app.state.retention_scheduler.status == "ok"
        assert app.state.retention_scheduler._worker is None

    asyncio.run(lifecycle())
