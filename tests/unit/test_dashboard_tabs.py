import sys

import pytest

from agent.tray.child_cards import theme


@pytest.mark.skipif(sys.platform != "win32", reason="Windows Tk dashboard")
def test_dashboard_tab_dimensions():
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.withdraw()
    try:
        theme(root)
        tabs = ttk.Notebook(root)
        for name in ("Báo cáo", "Yêu cầu", "Lịch sử"):
            tabs.add(ttk.Frame(tabs), text=name)
        tabs.pack()
        root.geometry("+30000+30000")
        root.deiconify()
        layouts = []
        for i in range(3):
            tabs.select(i)
            root.update()
            spans = [tabs.identify(x, 15) for x in range(tabs.winfo_width())]
            indices = [tabs.index(f"@{x},15") for x, hit in enumerate(spans) if hit and hit != "client"]
            layouts.append([indices.count(j) for j in range(3)])
        assert layouts[0] == layouts[1] == layouts[2]
        assert min(layouts[0]) > 0 and len(set(layouts[0])) == 1
    finally:
        root.destroy()
