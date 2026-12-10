"""Minimal non-enforcing ASGI application bootstrap."""
from fastapi import FastAPI


def create_app():
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app
