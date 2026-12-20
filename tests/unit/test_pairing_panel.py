"""Exercise the Windows pairing callbacks without opening a window or pipe."""
from concurrent.futures import Future
from unittest.mock import Mock

import pytest

from agent.service.setup_ipc import UNAVAILABLE, setup_dispatch
from agent.tray.setup import SetupPanel


WAITING = dict(UNAVAILABLE, state="unpaired", runtime="waiting", reason="waiting_for_pairing")
PAIRED = dict(WAITING, state="connected", paired=True, device_id="412e5159-bf41-4cef-ad42-d324bf0814e7")


def panel_for(code, *, consent=True, status=WAITING):
    panel = SetupPanel.__new__(SetupPanel)
    panel.deferred = False
    for name in ("submit", "code", "consent", "client", "parent", "connection", "policy",
                 "reason", "feedback", "form", "worker", "on_state", "stage", "back", "resume"):
        setattr(panel, name, Mock())
    panel.closed = panel.pairing = False
    panel.job = panel.future = None
    panel.retry_at = 0
    panel.worker.submit.return_value = Future()
    panel.consent.get.return_value = consent
    panel.code.get.return_value = code
    panel.show(status)
    return panel


@pytest.mark.parametrize("code", ["00000000", "ABCDEFGI", "ABCDEFG1", "ABCDEFGO", "ABCD!FGH",
                                    "ABCDEFß", "ABCDEFıH", "\u00a0ABCDEFGH", "ABC DEFG", "ABCDEFG"])
def test_invalid_input_never_reaches_ipc_and_feedback_survives_poll(code):
    panel = panel_for(code)
    panel.pair()
    panel.worker.submit.assert_not_called()
    message = panel.feedback.configure.call_args.kwargs["text"]
    assert code not in message and "8" in message
    panel.show(WAITING)
    assert panel.feedback.configure.call_args.kwargs["text"] == message
    panel.code.delete.assert_not_called()


@pytest.mark.parametrize("status,consent", [(WAITING, False), (UNAVAILABLE, True), (PAIRED, True),
                                            (dict(WAITING, runtime="failed"), True)])
def test_pair_requires_consent_and_waiting_service(status, consent):
    panel = panel_for("ABCDEFGH", consent=consent, status=status)
    panel.submit.configure.assert_called_with(state="disabled")
    panel.pair()
    panel.worker.submit.assert_not_called()


def test_single_flight_masks_code_and_clears_consent_after_success():
    panel = panel_for("  abcdef23\n")
    panel.submit.configure.assert_called_with(state="normal")
    panel.pair()
    panel.pair()
    panel.worker.submit.assert_called_once_with(panel.client.pair, "ABCDEF23", True)
    panel.code.delete.assert_called_with(0, "end")
    panel.consent.set.assert_called_with(False)
    panel.future.set_result(PAIRED)
    panel.poll()
    panel.form.pack_forget.assert_called_once()
    panel.feedback.configure.assert_called_with(text="")
    panel.submit.configure.assert_called_with(state="disabled")


@pytest.mark.parametrize("state", ["unpaired", "offline", "untrusted", "unavailable"])
def test_failed_pair_is_actionable_and_does_not_consume_second_code(state, monkeypatch):
    now = [100.0]
    monkeypatch.setattr("agent.tray.setup.monotonic", lambda: now[0])
    panel = panel_for("ABCDEFGH")
    panel.pair()
    result = dict(WAITING, state=state) if state != "unavailable" else UNAVAILABLE
    panel.future.set_result(result)
    panel.poll()
    message = panel.feedback.configure.call_args.kwargs["text"]
    assert message and "ABCDEFGH" not in message
    if state == "unpaired":
        assert "10" in message and "mã" in message
    if state in ("offline", "untrusted"):
        assert "hết hạn" not in message
        assert "phụ huynh" in message and "danh sách thiết bị" in message
    panel.code.get.return_value = "PRSTUVWX"
    panel.code.delete.reset_mock()
    panel.pair()
    panel.code.delete.assert_not_called()
    assert panel.worker.submit.call_count == 1
    if state != "unavailable":
        now[0] += 9.9
        panel.show(WAITING)
        panel.submit.configure.assert_called_with(state="disabled")
        now[0] = 110.0
    panel.show(WAITING)
    panel.submit.configure.assert_called_with(state="normal")
    assert "10 giây" not in panel.feedback.configure.call_args.kwargs["text"]


def test_consent_can_be_withdrawn_before_submit():
    panel = panel_for("ABCDEFGH", consent=False)
    panel.consent.get.return_value = True
    panel._update_submit()
    panel.submit.configure.assert_called_with(state="normal")
    panel.consent.get.return_value = False
    panel._update_submit()
    panel.submit.configure.assert_called_with(state="disabled")
    panel.pair()
    panel.worker.submit.assert_not_called()


@pytest.mark.parametrize("replacement", [None, 42])
def test_a_waiting_form_does_not_carry_code_or_consent_to_another_service(replacement):
    panel = panel_for("ABCDEFGH")
    panel.client.verified_pid = 23
    panel.show(WAITING)
    panel.code.delete.reset_mock()
    panel.consent.set.reset_mock()
    panel.show(WAITING)
    panel.code.delete.assert_not_called()
    panel.consent.set.assert_not_called()
    panel.client.verified_pid = replacement
    panel.show(UNAVAILABLE if replacement is None else WAITING)
    panel.code.delete.assert_called_once_with(0, "end")
    panel.consent.set.assert_called_once_with(False)
    panel.worker.submit.assert_not_called()


@pytest.mark.parametrize("code", [None, [], "ABCD1EFG", "ABCDEFß", "abcdefgh", "ABCDEFGH\n"])
def test_pipe_rejects_noncanonical_codes_before_provider(code):
    provider = Mock()
    identity = ("S-1-5-21-100", 7)
    request = {"operation": "pair", "code": code, "consent": True}
    assert setup_dispatch(request, identity, identity, provider) == UNAVAILABLE
    provider.pair.assert_not_called()


def test_back_clears_pairing_fields_before_returning_to_status():
    panel = panel_for("ABCDEFGH")
    panel.defer()
    panel.code.delete.assert_called_once_with(0, "end")
    panel.consent.set.assert_called_once_with(False)
    panel.pair()
    panel.worker.submit.assert_not_called()
    panel.show(WAITING)
    assert panel.deferred
    panel.consent.get.return_value = False
    panel.resume_pairing()
    panel.submit.configure.assert_called_with(state="disabled")
    panel.worker.submit.assert_not_called()
