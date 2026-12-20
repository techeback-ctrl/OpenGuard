"""Tray information is read only and uses verified state."""
import struct
from pathlib import Path
import tomllib

import pytest

from agent.service.setup_ipc import UNAVAILABLE
from agent.tray.brand import icon_resource
from agent.tray.tray_info import VERSION, connection_lines, version_lines


def test_version_is_the_project_version():
    source = Path(__file__).resolve().parents[2] / "pyproject.toml"
    assert tomllib.loads(source.read_text("utf8"))["project"]["version"] == VERSION
    assert VERSION in version_lines()[1]


@pytest.mark.parametrize("size", [16, 20, 24, 32, 48, 64, 128])
def test_shield_alpha_and_mask(size):
    data = icon_resource(size)
    assert struct.unpack_from("<IiiHH", data) == (40, size, size * 2, 1, 32)
    assert len(data) == 40 + size * size * 4 + (size + 31) // 32 * 4 * size
    assert data[43] == 0
    assert data[43 + (size // 2 * size + size // 2) * 4] == 255


def test_connection_info_does_not_echo_identifiers_or_invalid_responses():
    model = dict(UNAVAILABLE, state="connected", runtime="running", paired=True, heartbeat="online",
                 device_id="412e5159-bf41-4cef-ad42-d324bf0814e7")
    text = " ".join(connection_lines(model))
    assert "Đã xác nhận kết nối" in text and model["device_id"] not in text
    assert connection_lines(dict(model, extra="unexpected")) == connection_lines(UNAVAILABLE)
