"""Exercise real Tk controls off screen using only in-memory status replies."""
import tkinter as tk
from time import monotonic
from types import SimpleNamespace
from unittest.mock import Mock

from agent.service.setup_ipc import UNAVAILABLE
from agent.tray.setup import SetupPanel, StartupNotice

WAITING = dict(UNAVAILABLE, state="unpaired", runtime="waiting", reason="waiting_for_pairing")
CONNECTED = dict(WAITING, paired=True, device_id="412e5159-bf41-4cef-ad42-d324bf0814e7",
                 state="connected", runtime="running", heartbeat="online", reason="quota_available")


def settle(root, panel):
    end = monotonic() + 3
    while panel.future is not None:
        assert monotonic() < end
        root.update()
    root.update_idletasks()


def main():
    root = tk.Tk()
    root.geometry("680x650+-4500+0")
    root.attributes("-alpha", 0)
    notice = StartupNotice(root)
    client = SimpleNamespace(status=Mock(return_value=WAITING), pair=Mock(return_value=CONNECTED))
    panel = SetupPanel(root, client, lambda m: notice.show(m["runtime"] == "running"))
    panel.frame.pack(fill="x")
    try:
        settle(root, panel)
        assert panel.form.winfo_ismapped() and "2 / 3" in panel.stage["text"]
        assert panel.code["show"] and panel.submit["state"] == "disabled"
        panel.code.insert(0, "ABCDEFGH")
        panel.consent.set(True)
        panel.back.invoke()
        root.update()
        assert not panel.code.get() and not panel.consent.get() and panel.resume.winfo_ismapped()
        panel.resume.invoke()
        panel.code.insert(0, "ABCDEFGH")
        panel.consent.set(True)
        panel._update_submit()
        panel.submit.invoke()
        settle(root, panel)
        client.pair.assert_called_once_with("ABCDEFGH", True)
        assert "3 / 3" in panel.stage["text"] and not panel.form.winfo_ismapped()
        assert not panel.code.get() and not panel.consent.get()
        panel.show(UNAVAILABLE)
        assert "3 / 3" not in panel.stage["text"]
        print("Tk OK: waiting, back, consent, pair, confirmed, unavailable")
    finally:
        panel.dispose()
        root.destroy()


if __name__ == "__main__":
    main()
