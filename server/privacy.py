"""Construct a FastAPI app with native telemetry explicitly disabled."""
import inspect


def create_private_app(**kwargs):
    """No listener, exporter or global provider is configured here."""
    if "telemetry" in kwargs:
        raise ValueError("telemetry overrides are forbidden")
    from fastapi import FastAPI

    if "telemetry" not in inspect.signature(FastAPI).parameters:
        raise RuntimeError("FastAPI telemetry configuration unsupported")
    return FastAPI(telemetry={"tracing": False, "metrics": False, "logs": False,
                              "operation_spans": False, "auto_configure": False}, **kwargs)
