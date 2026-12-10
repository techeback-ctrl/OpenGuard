"""T075: real Server startup retention without a device request."""
import asyncio

from test_enrollment import lab as base_lab, endpoint
from test_offline_sync import lab, device, event, batch, counts, SERVER_KEY, DOMAINS
from server.events import Events
from shared.events import RETENTION_US


def test_startup_retention_no_sync(lab, device):
    # The fixture deliberately seeds an already expired row with an earlier
    # synthetic server clock. No request is sent during the lifecycle check.
    path, service, app = lab
    now = service.clock()
    events = Events(path, SERVER_KEY, DOMAINS, lambda: now-2_000_000)
    old = event(device, now-RETENTION_US-1_000_000)
    assert events.ingest(device["access_token"], batch([old]))[0] == 200
    assert counts(lab) == (1,1,1)

    async def lifecycle():
        async with app.router.lifespan_context(app):
            assert counts(lab) == (0,0,0)

    asyncio.run(lifecycle())
