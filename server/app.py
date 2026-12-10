"""ASGI bootstrap; enrollment is enabled only with explicit lab configuration."""
from contextlib import closing

from server.device_channel import register_channel
from server.device_auth import DeviceAuth
from server.devices import Devices
from server.device_api import register_devices, register_policy
from server.policy import Policies
from server.enrollment import Enrollment, BINDING_MIGRATION
from server.auth_schema import ACCESS_MIGRATION
from server.schema import MIGRATIONS
from server.db import connect, migrate
from server.enrollment_api import register_enrollment
from server.privacy import create_private_app


def create_app(device_lookup=None, *, db_path=None, enrollment_key=None, consent_cipher=None,
               policy_keys=None, policy_storage_key=None):
    if (policy_keys is None) != (policy_storage_key is None) or (db_path is None and policy_keys is not None):
        raise ValueError("complete database policy configuration required")
    app = create_private_app(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    if db_path is not None:
        if device_lookup is not None:
            raise ValueError("external lookup cannot override database identity")
        enrollment = Enrollment(db_path, enrollment_key, consent_cipher)
        with closing(connect(db_path)) as db:
            migrate(db, MIGRATIONS + (ACCESS_MIGRATION, BINDING_MIGRATION))
        auth = DeviceAuth(db_path)
        register_enrollment(app, enrollment, auth)
        register_devices(app, Devices(db_path))
        if policy_keys is not None:
            register_policy(app, Policies(db_path, policy_keys, policy_storage_key))
        device_lookup = auth.lookup
    register_channel(app, device_lookup)
    return app
