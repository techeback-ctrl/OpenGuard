"""Fail closed on an incompatible FastAPI or telemetry override."""
import sys
from types import SimpleNamespace

import pytest

from server import privacy


class FakeFastAPI:
    def __init__(self, *, telemetry=None, **kwargs):
        self.telemetry = telemetry
        self.kwargs = kwargs


def test_all_signals_explicitly_disabled(monkeypatch):
    monkeypatch.setitem(sys.modules, "fastapi", SimpleNamespace(FastAPI=FakeFastAPI))
    app = privacy.create_private_app(title="synthetic")
    assert app.telemetry == {"tracing": False, "metrics": False, "logs": False,
                             "operation_spans": False, "auto_configure": False}
    assert app.kwargs == {"title": "synthetic"}


@pytest.mark.parametrize("override", [None, {}, {"tracing": True}])
def test_caller_cannot_override_privacy(monkeypatch, override):
    monkeypatch.setitem(sys.modules, "fastapi", SimpleNamespace(FastAPI=FakeFastAPI))
    with pytest.raises(ValueError, match="telemetry"):
        privacy.create_private_app(telemetry=override)


def test_unsupported_fastapi_fails_closed(monkeypatch):
    monkeypatch.setitem(sys.modules, "fastapi", SimpleNamespace(FastAPI=lambda **kw: object()))
    with pytest.raises(RuntimeError, match="telemetry"):
        privacy.create_private_app()


def test_config_is_fresh_per_app(monkeypatch):
    monkeypatch.setitem(sys.modules, "fastapi", SimpleNamespace(FastAPI=FakeFastAPI))
    first = privacy.create_private_app()
    first.telemetry["tracing"] = True
    assert privacy.create_private_app().telemetry["tracing"] is False
