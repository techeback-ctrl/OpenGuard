"""Exercise the real Tk card without showing a notification on the desktop."""
import sys
from unittest.mock import Mock

import pytest


@pytest.mark.skipif(sys.platform != "win32", reason="Windows Tk")
def test_only_header_dismisses_after_study_request(monkeypatch):
    import tkinter as tk
    from agent.tray.popup_model import app_card
    from agent.tray.popup_view import PopupView

    root = tk.Tk()
    root.withdraw()
    show = tk.Toplevel.deiconify
    def transparent(win):
        win.attributes("-alpha", 0)
        show(win)
    monkeypatch.setattr(tk.Toplevel, "deiconify", transparent)
    dismiss, study, extra = Mock(), Mock(), Mock()
    card = app_card("quota_exhausted", "paint.exe")
    try:
        popup = PopupView(root, card, extra, dismiss, study=study)
        root.update()
        assert len(popup.footer.pack_slaves()) == 2
        popup.footer.pack_slaves()[1].event_generate("<Button-1>")
        root.update()
        assert popup.footer.pack_slaves() == [popup.primary]
        popup.primary.event_generate("<Button-1>")
        study.assert_called_once_with()
        extra.assert_not_called()
        popup.feedback("Đang gửi…")
        popup.feedback("Đã gửi cho bố mẹ.")
        assert not popup.footer.winfo_manager()
        dismiss.assert_not_called()
        from agent.tray.web_popup import WEB_CARD
        window = popup.window
        popup.replace(WEB_CARD, extra, dismiss)
        root.update()
        assert popup.window is window and popup.window.winfo_ismapped()
        assert popup.study is None and popup.footer.pack_slaves() == [popup.primary]
        check_retry(popup, extra, dismiss, root)
        from dataclasses import replace
        identified = replace(WEB_CARD, subtitle="alibabacloud.com", domains=("alibabacloud.com",))
        popup.replace(identified, extra, dismiss, study=study)
        root.update()
        assert popup.window is window and popup.window.winfo_ismapped()
        assert any(w.cget("text") == "alibabacloud.com" for w in popup.content.winfo_children())
        assert len(popup.footer.pack_slaves()) == 2
        assert popup.dismiss_button.cget("text") == "×"
        popup.dismiss_button.invoke()
        dismiss.assert_called_once_with()
    finally:
        root.destroy()


def check_retry(popup, extra, dismiss, root):
    from agent.tray.web_popup import WEB_CARD
    retry = Mock()
    popup.replace(WEB_CARD, extra, dismiss, retry=retry)
    root.update()
    control = popup.footer.pack_slaves()[1]
    assert control.itemcget(2, "text") == "Thử lại"
    control.event_generate("<Button-1>")
    retry.assert_called_once_with()
    extra.assert_not_called()
