"""Non-enforcing ASGI bootstrap; device routes deny by default."""
from fastapi import FastAPI

from server.device_channel import register_channel


def create_app(device_lookup=None):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    register_channel(app, device_lookup)
    return app
