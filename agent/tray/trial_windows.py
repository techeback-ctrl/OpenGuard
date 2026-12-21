"""Two explicit lab launches, never adopt another session or existing browser."""
import hashlib
from pathlib import Path
import multiprocessing
import sys
import time

from agent.policy.app_rules import AppIdentity
from agent.policy.domain_rules import DomainState
from agent.policy.edge_lab import EdgeLabPlayer

LABELS = {"app": "ứng dụng mẫu", "video": "YouTube thử"}
REASONS = {"quota_exhausted": "Đã hết thời gian sử dụng hôm nay.",
           "schedule": "Ngoài lịch sử dụng.", "manual": "Phụ huynh đã khóa thiết bị."}


class TrialProcess:
    def __init__(self, kind, view):
        if kind == "video":
            state = DomainState(1, view["mode"], ())
            self.player = EdgeLabPlayer(lambda: state)
            if not self.player.start():
                raise ValueError("player unavailable")
            self.process = self.player.process
            self.identity = self.player.identity
        else:
            self.player = None
            exe = Path(sys._base_executable)
            with exe.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            self.identity = AppIdentity(exe.name, digest, "ordinary")
            self.process = multiprocessing.get_context("spawn").Process(target=demo, daemon=True)
            self.process.start()

    def running(self):
        return self.player.running() if self.player else self.process.is_alive()

    def request_close(self):
        import win32con
        import win32gui
        import win32process
        from agent.service.ipc import caller
        from agent.time.windows_session import default_input_desktop, session_active
        from agent.tray.browser_windows import same_user

        expected = caller()
        pid = self.process.pid
        cls = "Chrome_WidgetWin_1" if self.player else "TkTopLevel"

        def close(hwnd, _):
            if (win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == cls
                    and win32process.GetWindowThreadProcessId(hwnd)[1] == pid
                    and same_user(pid, expected) and session_active(expected[1])
                    and default_input_desktop() and self.running()
                    and win32process.GetWindowThreadProcessId(hwnd)[1] == pid):
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            return True

        win32gui.EnumWindows(close, None)

    def cleanup(self):
        if self.player:
            self.player.cleanup()
        elif not self.running():
            self.process.close()


class TrialWindows:
    def __init__(self):
        self.active, self.sent, self.closed = {}, {}, set()
        self.grace_start = None
        self.duration = ""
        self.last_result = ""

    def launch(self, kind, view):
        if view.get("mode") == "restricted":
            return "Đã chặn " + LABELS[kind] + ". " + REASONS.get(view.get("reason"), "Đang giới hạn.")
        if view.get("mode") not in ("allowed", "grace") or view.get("restricted") is not False:
            return "Chờ Core xác nhận thời gian sử dụng."
        if kind in self.active:
            return "Đã mở " + LABELS[kind] + "."
        try:
            self.active[kind] = TrialProcess(kind, view)
            self.closed.discard(kind)
            return "Đang mở " + LABELS[kind] + "."
        except (OSError, ValueError, RuntimeError):
            return "Không mở được " + LABELS[kind] + "."

    def update(self, view):
        restricted = view.get("mode") == "restricted" and view.get("restricted") is True
        now = time.monotonic()
        self.measure(view, now)
        changes = []
        for kind, proc in list(self.active.items()):
            if not proc.running():
                del self.active[kind]
                proc.cleanup()
                if self.sent.pop(kind, None) is not None:
                    self.closed.add(kind)
                else:
                    changes.append(LABELS[kind].capitalize() + " đã thoát.")
            elif restricted and now - self.sent.get(kind, -10) >= 1:
                self.sent[kind] = now
                try:
                    proc.request_close()
                    changes.append("Đang yêu cầu đóng " + LABELS[kind] + ".")
                except Exception:
                    changes.append("Chưa đóng được " + LABELS[kind] + ".")
        if restricted and self.closed:
            names = " và ".join(LABELS[k] for k in sorted(self.closed))
            changes.insert(0, "Đã đóng " + names + ". " + self.duration)
        elif not restricted:
            self.closed.clear()
        result = " ".join(changes)
        if result == self.last_result:
            return ""
        self.last_result = result
        return result

    def measure(self, view, now):
        if view.get("mode") == "grace":
            if view.get("grace_sec") == 60 and self.grace_start is None:
                self.grace_start = now
        elif view.get("mode") == "restricted" and view.get("reason") == "quota_exhausted":
            if self.grace_start is not None:
                self.duration = f"Ân hạn quan sát được {now - self.grace_start:.1f} giây."
                self.grace_start = None
        else:
            self.grace_start, self.duration = None, ""


def demo():
    import tkinter as tk
    root = tk.Tk()
    root.title("OpenGuard · Ứng dụng thử")
    counter = tk.IntVar(value=0)
    tk.Label(root, text="Ứng dụng thử · Cửa sổ sẽ đóng khi hết ân hạn", padx=20, pady=16).pack()
    tk.Button(root, text="Tăng điểm", command=lambda: counter.set(counter.get()+1)).pack()
    tk.Label(root, textvariable=counter, font=("Segoe UI", 20)).pack(pady=12)
    root.mainloop()


if __name__ == "__main__":
    demo()
