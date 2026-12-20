"""Wizard steps must reflect validated service state, never a shortcut."""
from agent.service.setup_ipc import UNAVAILABLE
from agent.tray import setup


def test_pairing_step_rejects_ambiguous_status():
    assert "đã ghép nối" not in setup.wizard_title(UNAVAILABLE).lower()
    waiting = dict(UNAVAILABLE, state="unpaired", runtime="waiting")
    assert "2 / 3" in setup.wizard_title(waiting)
    assert "Tạo mã ghép nối" in setup.status_text(waiting)[1]
    assert "3 / 3" not in setup.wizard_title(dict(waiting, paired=True))


def test_finished_step_distinguishes_pairing_and_connectivity():
    paired = dict(UNAVAILABLE, paired=True, state="offline", runtime="running",
                  device_id="412e5159-bf41-4cef-ad42-d324bf0814e7")
    assert "3 / 3" in setup.wizard_title(paired)
    assert "trực tuyến" not in setup.wizard_title(paired)
    assert "3 / 3" not in setup.wizard_title(dict(paired, state="reauthorize"))
    assert "3 / 3" not in setup.wizard_title(dict(paired, runtime="failed"))
