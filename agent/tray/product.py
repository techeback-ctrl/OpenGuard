"""Windows Status UI with an independent child dashboard and tray lifetime."""
import argparse
from contextlib import suppress
from types import SimpleNamespace

from agent.tray.application_picker import TrayApplicationPicker
from agent.tray.app_popup import ApplicationPopups
from agent.tray.notification import NotificationIcon,VisibleSampler
from agent.tray.quota import QuotaPanel
from agent.tray.policy_notice import PolicyNotice
from agent.tray.game_guard import GameGuard
from agent.tray.child_dashboard import dashboard_clients, require_standard_user
from agent.tray.dashboard_process import DashboardProcess
from agent.tray.scm_client import ScmSetupClient, ScmQuotaClient, running_pid, service_pipe
from agent.tray.setup import SetupPanel, StartupNotice
from agent.time.windows_session import WindowsSampler


def child_enabled(button):
    return bool(button.instate(("!disabled",)))


class ProductWindow:
    def __init__(self,window,clients,dashboard):
        from tkinter import ttk

        self.window,self.clients=window,clients
        self.app_picker = getattr(clients, "app_picker", None)
        window.title("OpenGuard Kids - Trạng thái")
        window.geometry("680x650")
        window.minsize(420,480)
        self.startup = StartupNotice(window)
        self.menu = self.info = None
        self.icon=NotificationIcon(resident=True)
        self.quota,self.job=None,None
        self.web_popups = None
        self.dashboard=dashboard
        self.closed=False
        self.notice_shown = False
        self.policy_notice = PolicyNotice(window)
        self.setup=SetupPanel(window,clients.setup,self.on_state)
        self.setup.frame.pack(fill="x")
        self.icon_notice=ttk.Label(window,wraplength=560)
        self.icon_notice.pack(fill="x",padx=12)
        self.retry_icon = ttk.Button(window, text="Kiểm tra lại biểu tượng", command=self.recheck_icon)
        self.actions = ttk.Frame(window)
        self.actions.pack(side="bottom", anchor="e", padx=12, pady=8)
        self.child_button=ttk.Button(self.actions,text="Mở Góc của em",command=self.open_child,state="disabled")
        # Show the dashboard action only for an authorized, paired device.
        self.dashboard_notice=ttk.Label(window,wraplength=400)
        self.dashboard_notice.pack(anchor="w",padx=12)
        self.exit_button = ttk.Button(self.actions, text="Thoát ứng dụng", command=self.close)
        self.exit_button.pack(side="right")
        window.protocol("WM_DELETE_WINDOW",self.hide_to_tray)
        window.bind("<Destroy>",self.destroyed,add="+")
        self.tick()
        if self.app_picker is not None:
            self.app_picker.start()

    def on_state(self,model):
        if not hasattr(self,"child_button") or self.closed:
            return
        if self.info is not None:
            self.info.refresh(model)
        running=model["runtime"]=="running" and model["paired"]
        self.startup.show(running)
        allowed=(running and model["state"] in ("connected","offline")
                 and model["heartbeat"] not in ("untrusted","unauthorized"))
        self.dashboard.bind_device(model["device_id"] if allowed else None)
        self.policy_notice.update(model, allowed)
        self.child_button.state(("!disabled",) if allowed else ("disabled",))
        if allowed and not self.child_button.winfo_manager():
            self.child_button.pack(side="right", padx=(0, 8))
        elif not allowed:
            self.child_button.pack_forget()
        if running and self.quota is None:
            session = WindowsSampler(self.window.winfo_id(), tray=self.icon, taskbar=True)
            sampler = VisibleSampler(session, self)
            guard = GameGuard(app_status=self.clients.quota.app_status)
            requests = getattr(self.clients, "appeal_client", None)
            popups = ApplicationPopups(self.window, requests, lambda: self.clients.quota.read_schedule())
            self.quota=QuotaPanel(self.window,self.clients.quota.observe,sampler,guard=guard,
                                  appeal_client=requests, popups=popups,
                                  read_notice=self.clients.quota.read_notice,on_notice=self.show_block_notice)
            self.quota.frame.pack(fill="x")
        if not running:
            self.stop_web_popup()
            if self.quota is not None:
                self.quota.dispose()
                self.quota.frame.destroy()
                self.quota=None

    def poll_web_popup(self):
        """Only the window coordinates presentation priority. Guard decisions stay separate."""
        panel = getattr(self, "quota", None)
        if getattr(panel, "inactive", True):
            self.stop_web_popup()
            return
        try:
            if self.web_popups is None:
                if self.setup.model.get("dns_routed") is not True:
                    return
                from agent.tray.web_popup import WebPopups

                self.web_popups = WebPopups(self.window, self.clients.setup.read_web_notice,
                                            getattr(self.clients, "appeal_client", None))
            busy = getattr(panel.popups, "dialog", None) is not None
            self.web_popups.update(self.setup.model, panel.view, app_open=busy)
        except Exception:
            # Optional web UI must never stop the existing status timer.
            self.stop_web_popup()

    def stop_web_popup(self):
        popup, self.web_popups = getattr(self, "web_popups", None), None
        if popup is not None:
            with suppress(Exception):
                popup.close()

    def show_block_notice(self, app_message=None):
        if self.closed:
            return
        if app_message:
            self.icon.notify(app_message)
            return
        panel = getattr(self, "quota", None)
        view = getattr(panel, "view", None)
        text = "Mở OpenGuard Kids để xem thông báo."
        notice = getattr(getattr(panel, "block_notice", None), "value", None)
        if isinstance(notice, dict):
            from agent.tray.block_notice import notice_text
            text = " ".join(notice_text(notice))
        elif isinstance(view, dict):
            from agent.tray.quota import quota_text
            _, status, detail = quota_text(view)
            text = (status + " " + detail).strip()
        self.icon.notify(text)
        if self.window.state() == "iconic":
            self.window.title("OpenGuard Kids · " + ("Có thông báo chặn" if isinstance(notice, dict) else text[:80]))

    def visible(self):
        if self.closed:
            return False
        state = self.window.state()
        if state == "withdrawn":
            return self.notice_shown and self.icon.visible()
        if state == "iconic":
            return self.notice_shown
        return self.startup.visible()

    def hide_to_tray(self):
        if self.closed or not self.icon.visible():
            return
        if not self.startup.visible() and not self.notice_shown:
            return
        self.notice_shown = True
        self.window.withdraw()

    def open_child(self):
        if self.closed or not child_enabled(self.child_button):
            return
        message="" if self.dashboard.open() else "Chưa mở được Góc của em. Vui lòng thử lại."
        self.dashboard_notice.configure(text=message)

    def restore(self):
        if not self.closed:
            self.window.deiconify()
            self.window.lift()
            self.window.title("OpenGuard Kids - Trạng thái")

    def show_info(self, kind):
        from agent.tray.tray_info import TrayInfo

        if self.closed:
            return
        if self.info is not None and self.info.window.winfo_exists():
            if self.info.kind == kind:
                self.info.window.deiconify()
                self.info.window.lift()
                return
            self.info.window.destroy()
        self.info = TrayInfo(self.window, kind, self.setup.model)

    def show_menu(self, point):
        import tkinter as tk

        if self.closed:
            return
        if self.menu is not None:
            self.menu.destroy()
        self.menu = tk.Menu(self.window, tearoff=False)
        self.menu.add_command(label="Mở OpenGuard Kids", command=self.restore)
        self.menu.add_command(label="Góc của em", command=self.open_child,
                              state="normal" if child_enabled(self.child_button) else "disabled")
        self.menu.add_command(label="Trạng thái kết nối", command=lambda: self.show_info("connection"))
        self.menu.add_command(label="Thông tin phiên bản", command=lambda: self.show_info("version"))
        try:
            self.menu.tk_popup(*point)
        finally:
            self.menu.grab_release()

    def recheck_icon(self):
        if not self.closed and self.startup.visible() and self.icon.recheck():
            self.retry_icon.pack_forget()

    def tick(self):
        if self.closed:
            return
        if self.window.state() in ("normal", "zoomed") and self.window.title() != "OpenGuard Kids - Trạng thái":
            self.window.title("OpenGuard Kids - Trạng thái")
        if self.dashboard.reap() not in (None,0):
            self.dashboard_notice.configure(text="Góc của em đã dừng. Bạn có thể mở lại.")
        if self.icon.poll():
            self.restore()
        if self.startup.visible():
            self.notice_shown = True
        if self.app_picker is not None:
            self.app_picker.set_visible(self.visible())
        point = self.icon.take_menu()
        if isinstance(point, tuple):
            self.show_menu(point)
            if self.closed:
                return
        if self.icon.stopped:
            message = "Chưa kết nối được khay Windows. Bạn có thể thu nhỏ bằng nút – trên thanh tiêu đề."
            if not self.retry_icon.winfo_manager():
                self.retry_icon.pack(after=self.icon_notice, pady=4)
        elif not self.icon.ready:
            message = "Đang kiểm tra khay Windows. Bạn có thể thu nhỏ bằng nút – trên thanh tiêu đề."
        else:
            message = ""
        self.icon_notice.configure(text=message)
        self.poll_web_popup()
        self.job=self.window.after(200,self.tick)

    def dispose(self,*,destroy_widgets=True):
        if self.closed:
            return
        self.closed=True
        if self.app_picker is not None:
            self.app_picker.stop.set()
        job,self.job=self.job,None
        if job is not None:
            self.window.after_cancel(job)
        self.dashboard.bind_device(None)
        self.stop_web_popup()
        self.setup.dispose()
        quota,self.quota=self.quota,None
        if quota is not None:
            quota.dispose()
        self.icon.close()
        if destroy_widgets:
            self.policy_notice.dismiss()
            if self.menu is not None:
                self.menu.destroy()
            if self.info is not None and self.info.window.winfo_exists():
                self.info.window.destroy()
            for widget in (self.startup,self.setup.frame,self.icon_notice,self.child_button,self.dashboard_notice,
                           self.retry_icon,self.exit_button,self.actions):
                widget.destroy()
            if quota is not None:
                quota.frame.destroy()

    def close(self):
        self.dispose()
        self.window.destroy()

    def destroyed(self,event):
        if event.widget is self.window:
            self.dispose(destroy_widgets=False)


def clients_for(service_name):
    pipe=service_pipe(service_name)
    setup=ScmSetupClient(service_name,pipe)
    quota=ScmQuotaClient(service_name,pipe,confirmed=setup.quota_pid)
    app_picker = TrayApplicationPicker(service_name, pipe, setup.quota_pid)

    def appeal_client():
        pid = setup.quota_pid()
        if not pid:
            return None

        def lookup(name):
            return running_pid(name) if setup.quota_pid() == pid else None

        return dashboard_clients(service_name, pid, lookup=lookup).requests

    return SimpleNamespace(setup=setup, quota=quota, app_picker=app_picker, appeal_client=appeal_client)


def main():
    from agent.tray.brand import application_window

    parser=argparse.ArgumentParser(description="Visible authorized OpenGuard Windows Lab UI")
    parser.add_argument("--service",required=True)
    args=parser.parse_args()
    try:
        require_standard_user()
    except Exception:
        parser.error("Cần tài khoản Windows Standard User trong phiên tương tác.")
    clients=clients_for(args.service)
    root=application_window()
    ui=ProductWindow(root,clients,DashboardProcess(args.service,clients.setup))
    try:
        root.mainloop()
    finally:
        ui.dispose()


if __name__=="__main__":
    from multiprocessing import freeze_support

    freeze_support()
    main()
