"""Interactive per-user setup. Operates only on the UI files in one fixed Lab folder."""
from concurrent.futures import ThreadPoolExecutor
import errno
import os
from pathlib import Path
import sys
from zipfile import ZipFile

import ogk_setup_core as core


class SetupWindow:
    def __init__(self, window, root, data):
        from tkinter import ttk

        self.window, self.root, self.data = window, root, data
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.future = self.ui = None
        self.active_view = self.pending_view = None
        window.title("OpenGuard Kids · Cài đặt giao diện Lab")
        pane = ttk.Frame(window, padding=24)
        pane.pack(fill="both", expand=True)
        ttk.Label(pane, text="OpenGuard Kids", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        intro = ("Gói ngoại tuyến cho Windows 10/11 x64 trong phòng thực hành được phép. "
                 "Chỉ cài giao diện cho tài khoản hiện tại. Dịch vụ quản lý cần được chuẩn bị riêng. "
                 "Trình cài không chỉnh DNS, tường lửa hoặc cài dịch vụ.")
        ttk.Label(pane, text=intro, wraplength=460).pack(anchor="w", pady=10)
        ttk.Label(pane, text="Thư mục riêng trong LocalAppData · OpenGuardKidsLabUI").pack(anchor="w")
        ttk.Label(pane, text="Tên dịch vụ Lab đã được cấp (chỉ cần khi mở giao diện)").pack(anchor="w", pady=(18,4))
        self.service = ttk.Entry(pane, width=50)
        self.service.pack(fill="x")
        actions = ttk.Frame(pane)
        actions.pack(anchor="w", pady=16)
        self.buttons = []
        for action, label in (("install", "Cài giao diện"), ("check", "Kiểm tra"),
                              ("open", "Mở giao diện"), ("remove", "Gỡ giao diện")):
            button = ttk.Button(actions, text=label, command=lambda op=action:self.start(op))
            button.pack(side="left", padx=(0,6))
            self.buttons.append(button)
        compare = ttk.Button(pane, text="Đối chiếu Server ngoại tuyến", command=lambda: self.start("server"))
        compare.pack(anchor="w", pady=(0, 10))
        self.buttons.append(compare)
        self.notice = ttk.Label(pane, text="Sau khi cài, có thể đối chiếu Server trước khi ghép máy.", wraplength=460)
        self.notice.pack(anchor="w", fill="x")
        window.protocol("WM_DELETE_WINDOW", self.close)

    def start(self, operation):
        from tkinter import messagebox

        if self.future is not None:
            return
        if operation in ("open", "server", "remove") and self.ui is not None and self.ui.poll() is None:
            message = ("Giao diện đang mở. Hãy kiểm tra cửa sổ Trạng thái." if operation == "open"
                       else "Hãy đóng cửa sổ Trạng thái và Góc của em trước khi tiếp tục.")
            if getattr(self, "active_view", None) == "server":
                message = "Hãy đóng cửa sổ Đối chiếu Server trước khi tiếp tục."
            self.notice.configure(text=message)
            return
        name = self.service.get().strip() if operation == "open" else ""
        if operation == "open" and not core.SERVICE.fullmatch(name):
            self.notice.configure(text="Hãy nhập đúng tên dịch vụ Lab được cấp, bắt đầu bằng OpenGuardKidsLab.")
            return
        if operation == "remove":
            if not messagebox.askyesno("Gỡ giao diện", "Đã đóng mọi cửa sổ OpenGuard Kids? "
                                      "Chỉ xóa các tệp giao diện đã kiểm tra. Dịch vụ và dữ liệu quản lý vẫn giữ nguyên.",
                                      parent=self.window):
                return
        for button in self.buttons:
            button.configure(state="disabled")
        self.notice.configure(text="Đang xử lý. Vui lòng chờ…")
        self.pending_view = operation
        self.future = self.executor.submit(operate, self.root, self.data, operation, name)
        self.window.after(120, self.poll)

    def poll(self):
        if not self.future.done():
            self.window.after(120, self.poll)
            return
        try:
            text, process = self.future.result()
            if process is not None:
                text = self.track_view(process, text)
        except FileExistsError:
            text = "Thư mục đã tồn tại. Không ghi đè. Hãy kiểm tra bản đã cài."
        except core.PythonSetupError:
            text = ("Hãy sửa bản Python 3.13 x64 để có đủ venv và pip đi kèm (ensurepip), "
                    "rồi thử lại. Giữ nguyên các tệp đã có.")
        except FileNotFoundError:
            text = "Thiếu tệp cài đặt. Kiểm tra bản cài và môi trường Python."
        except core.ReadOnlySetupFile:
            text = ("Có tệp chỉ đọc. Đã dừng trước khi xóa. Giữ nguyên thư mục và nhờ quản trị viên "
                    "kiểm tra thuộc tính tệp trước khi thử lại.")
        except core.PartialRemovalError:
            text = ("Việc gỡ giao diện chưa hoàn tất. Một số tệp đã bị xóa. Giữ nguyên phần còn lại "
                    "và nhờ quản trị viên Lab kiểm tra trước khi cài hoặc gỡ tiếp.")
        except (BlockingIOError, PermissionError):
            text = ("Tệp đang được sử dụng hoặc thiếu quyền truy cập. Đóng Trạng thái và Góc của em "
                    "ở mọi phiên, rồi thử lại bằng tài khoản đã cài.")
        except Exception as error:
            if isinstance(error, OSError) and error.errno == errno.ENOSPC:
                text = ("Không đủ dung lượng đĩa. Nếu còn thư mục cài đặt, hãy giữ nguyên để quản trị viên "
                        "kiểm tra. Nếu không, hãy giải phóng dung lượng rồi thử lại.")
            else:
                text = ("Không thể hoàn tất. Kiểm tra đúng bản cài, quyền, tệp thay đổi và các cửa sổ đang mở. "
                        "Nếu còn tệp sau lỗi hãy giữ nguyên để quản trị viên kiểm tra.")
        self.notice.configure(text=text)
        self.future = None
        for button in self.buttons:
            button.configure(state="normal")

    def track_view(self, process, text):
        self.active_view = getattr(self, "pending_view", None)
        result = process.poll()
        if result is not None:
            self.ui = None
            return "Đã đóng cửa sổ." if result == 0 else self.view_error()
        self.ui = process
        self.window.after(1500, lambda: self.check_start(process))
        return text

    def view_error(self):
        if self.active_view == "server":
            return "Không mở được Đối chiếu Server. Kiểm tra bản cài và tài khoản Standard User."
        return "Không mở được Trạng thái. Kiểm tra bản cài, tài khoản và tên dịch vụ."

    def check_start(self, process):
        if self.ui is process and self.future is None and process.poll() not in (None, 0):
            self.ui = None
            self.notice.configure(text=self.view_error())

    def close(self):
        if self.future is None:
            self.executor.shutdown(wait=False, cancel_futures=True)
            self.window.destroy()


def operate(root, data, action, name):
    if action == "install":
        core.install(root, data)
        return "Đã cài và kiểm tra giao diện. Nhập tên dịch vụ được cấp để mở.", None
    if action == "check":
        core.check_runtime(root, trusted=data)
        return "Tệp và thư viện hợp lệ. Chưa kiểm tra kết nối dịch vụ.", None
    if action == "server":
        return "Đã yêu cầu mở Đối chiếu Server. Chưa kiểm tra kết nối.", core.launch_server_check(root, trusted=data)
    if action == "open":
        return "Đã gửi yêu cầu mở. Kiểm tra kết nối trong cửa sổ Trạng thái.", core.launch(root, name, trusted=data)
    if action == "remove":
        core.uninstall(root, trusted=data)
        return "Đã gỡ giao diện và môi trường Python riêng.", None
    raise ValueError("Unknown operation")


def installation_root():
    core.require_client()
    base = Path(os.environ["LOCALAPPDATA"])
    if not base.is_absolute() or base.drive.startswith("\\\\") or not base.is_dir():
        raise ValueError("Missing local application data folder")
    root = base / "OpenGuardKidsLabUI"
    core.check_parent(root)
    return root


def console_error(message):
    try:
        if sys.stderr is not None:
            print(message, file=sys.stderr)
    except (OSError, ValueError):
        pass
    return 2


def startup_error(message):
    try:
        import ctypes

        if ctypes.windll.user32.MessageBoxW(None, message, "OpenGuard Kids", 0x10):
            return 2
    except Exception:
        pass
    return console_error(message)


def open_setup(root, data):
    window = None
    try:
        import tkinter as tk

        window = tk.Tk()
        window.withdraw()
        SetupWindow(window, root, data)
        window.deiconify()
    except Exception:
        if window is not None:
            try:
                window.destroy()
            except Exception:
                pass
        return startup_error("Không mở được trình cài. Hãy kiểm tra Tcl/Tk của Python 3.13 x64 "
                             "và mở lại trong phiên Windows có màn hình.")
    window.mainloop()
    return 0


def main(expected):
    try:
        with ZipFile(sys.argv[0]) as archive:
            data = core.read_kit(archive.read("payload.zip"), expected)
    except Exception:
        message = "Không xác minh được gói cài. Hãy đối chiếu SHA-256 với bản được cấp trước khi thử lại."
        if sys.argv[1:] or sys.platform != "win32":
            return console_error(message)
        return startup_error(message)
    if sys.argv[1:] == ["--check"]:
        print("Lab UI payload verified. No native installation or acceptance.")
        return 0
    if sys.argv[1:]:
        return 2
    if sys.platform != "win32":
        print("Windows 10/11 x64 and CPython 3.13 required.")
        return 2
    try:
        root = installation_root()
    except Exception:
        return startup_error("Cần Windows 10/11 x64, Python 3.13 x64, thư mục cục bộ "
                             "và phiên Standard User. Không chạy với quyền quản trị.")
    return open_setup(root, data)
