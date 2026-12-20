"""Visible application decision explanation; never display paths, PIDs or hashes."""
from agent.policy.app_controller import AppOutcome

REASONS = {
    "manual":"Khóa thủ công đang có hiệu lực.",
    "schedule":"Ngoài lịch sử dụng.",
    "quota_exhausted":"Đã hết thời gian sử dụng.",
    "app_rule":"Ứng dụng thuộc luật chặn hiện hành.",
    "nt6_or_safety":"Tài nguyên an toàn được giữ truy cập.",
    "policy_conflict":"Luật mâu thuẫn, tạm dừng hạn chế.",
    "identity_unverified":"Chưa xác minh được tệp ứng dụng.",
    "scope_unavailable":"Phiên hoặc phạm vi chưa được xác minh.",
    "quota_unavailable":"Chưa xác minh được thời gian còn lại.",
    "invalid_quota_reason":"Thông tin hạn mức không hợp lệ.",
}


def explanation(outcome):
    if not isinstance(outcome,AppOutcome):
        raise ValueError("verified application outcome required")
    title = {"closed":"Ứng dụng đã đóng",
             "launch_denied":"Không mở ứng dụng",
             "unverified":"Chưa xác minh ứng dụng đã đóng",
             "not_restricted":"Không áp dụng hạn chế OGK",
             "unavailable":"Chưa xác minh được kết quả"}[outcome.state]
    reason = REASONS.get(outcome.reason,"Không có hạn chế được xác minh.")
    author = "Nguồn luật: phụ huynh quản lý" if outcome.reason in (
        "manual","schedule","quota_exhausted","app_rule") else "Nguồn: kiểm tra an toàn OGK"
    return title,reason,author


class ExplanationPanel:
    def __init__(self,parent):
        from tkinter import ttk

        self.frame = ttk.Frame(parent,padding=(16,8))
        self.heading = ttk.Label(self.frame)
        self.heading.pack(anchor="w")
        self.reason = ttk.Label(self.frame,wraplength=550)
        self.reason.pack(anchor="w")
        self.author = ttk.Label(self.frame)
        self.author.pack(anchor="w")

    def show(self,outcome):
        title,reason,author = explanation(outcome)
        self.heading.configure(text=title)
        self.reason.configure(text=reason)
        self.author.configure(text=author)
