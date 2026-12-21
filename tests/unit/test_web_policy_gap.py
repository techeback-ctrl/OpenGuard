"""T050/T062 · missing version is not a policy replacement."""
import pytest

from tests.unit.test_web_popup import DENIED, LIMIT, MODEL, popup, probe


@pytest.mark.parametrize("restored", [1, 2])
def test_missing_version_pauses_until_known_policy(monkeypatch, restored):
    ui, dialog, client = popup(monkeypatch)
    ui.read.return_value = dict(DENIED, domains=["example.org"])
    try:
        probe(ui)
        for _ in range(2):
            ui.update(dict(MODEL, policy_version=None), LIMIT)
        dialog.return_value.close.assert_not_called()
        assert ui.paused and not ui.named
        ui.start()
        assert ui.request is None
        model = dict(MODEL, policy_version=restored)
        ui.update(model, LIMIT)
        if restored == 2:
            dialog.return_value.close.assert_called_once()
        else:
            ui.probe.result(timeout=2)
            ui.update(model, LIMIT)
            assert ui.named and not ui.paused
            dialog.return_value.close.assert_not_called()
    finally:
        ui.close()


def test_unknown_online_version_waits_for_confirmed_policy(monkeypatch):
    ui, dialog, client = popup(monkeypatch)
    try:
        ui.update(dict(MODEL, policy_version=None), LIMIT)
        assert ui.probe is None
        probe(ui)
        assert ui.dialog
    finally:
        ui.close()


def test_policy_gap_does_not_restart_lookup_timer(monkeypatch):
    ui, dialog, _ = popup(monkeypatch)
    try:
        probe(ui)
        ui.clock.return_value += 9
        ui.update(dict(MODEL, policy_version=None), LIMIT)
        ui.clock.return_value += 2
        ui.update(MODEL, LIMIT)
        assert dialog.return_value.replace.call_args.kwargs.get("retry") == ui.retry
        dialog.return_value.close.assert_not_called()
    finally:
        ui.close()
