"""Presentation data only. No application decisions and no browser events."""
from dataclasses import dataclass

from agent.policy.desktop_apps import selectable
from agent.service.quota_ipc import valid_schedule


@dataclass(frozen=True)
class Card:
    art: str
    title: str
    body: str
    action: str
    subtitle: str = ""
    domains: tuple[str, ...] = ()


def app_card(reason, name):
    if not selectable(name):
        return None
    app = {"robloxplayerbeta.exe": "Roblox",
           "solitairecasualgamesstub.exe": "Solitaire & Casual Games",
           "simplesolitaire.uwp.exe": "Simple Solitaire"}.get(name.casefold(), name[:-4])
    if len(app) > 35:
        app = app[:32] + "…"
    if reason == "quota_exhausted":
        return Card("clock", "Đã hết giờ sử dụng hôm nay",
                    f"Em chưa thể sử dụng {app} lúc này.\n"
                    "Em có thể xin thêm giờ hoặc xin dùng để học.", "Xin thêm giờ", app)
    if reason == "app_rule":
        return Card("shield", "Ứng dụng này đã bị bố mẹ chặn",
                    "Nếu em nghĩ ứng dụng này bị chặn nhầm,\n"
                    "hãy gửi yêu cầu để bố mẹ xem xét nhé.", "Báo chặn nhầm", app)
    if reason == "schedule":
        return Card("calendar", "Chưa đến giờ sử dụng máy tính",
                    "Bố mẹ đã thiết lập lịch sử dụng cho em.\n"
                    "Hãy quay lại vào khung giờ được phép nhé.", "Xem lịch sử dụng")
    return None


def _hour(slot):
    return f"{slot // 2:02d}:{slot % 2 * 30:02d}"


def _ranges(day):
    if "0" not in day:
        return "Cả ngày"
    changes = [i for i, (a, b) in enumerate(zip("0" + day, day + "0")) if a != b]
    return ", ".join(f"{_hour(i)}–{_hour(j)}" for i, j in zip(changes[::2], changes[1::2])) or "Không có"


def format_schedule(bits):
    if not valid_schedule(bits):
        return None
    days = ("Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy", "Chủ nhật")
    return "\n".join(f"{name}   {_ranges(bits[i*48:(i+1)*48])}" for i, name in enumerate(days))
