"""Human-readable differences for a policy draft or a retained audit entry."""
import re
from collections import defaultdict

from server.report_views import activity_duration, esc

DAYS = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")
NONE = "—"


def slot_time(slot):
    return f"{slot // 2:02}:{'30' if slot % 2 else '00'}"


def schedule_ranges(bits):
    return ", ".join(f"{slot_time(run.start())}–{slot_time(run.end())}"
                     for run in re.finditer("1+", bits)) or "Giới hạn cả ngày"


def inheritance_changes(inherit, base, current):
    """A change of source must be reviewable even if the effective value is identical."""
    labels = {"weekday_sec": "Hạn mức ngày thường", "weekend_sec": "Hạn mức cuối tuần"}
    names = {r["sha256"]: r["name"] for policy in (current, base) for r in policy["app_rules"]}
    items = [labels[k] for k in inherit.get("quota", [])]
    slots = set(inherit.get("slots", []))
    for i, day in enumerate(DAYS):
        bits = "".join("1" if str(i*48 + slot) in slots else "0" for slot in range(48))
        if "1" in bits:
            items.append(day + " · " + schedule_ranges(bits))
    items.extend("Tên miền · " + key for key in inherit.get("domain_rules", []))
    items.extend("Ứng dụng · " + names.get(key, "Quy tắc đã bỏ") for key in inherit.get("app_rules", []))
    return [(label, "Thiết lập riêng", "Theo gia đình") for label in items]


def rule_values(rules, kind):
    groups = defaultdict(list)
    for rule in rules:
        if kind == "app_rules":
            groups[rule["name"]].append((rule["action"], rule["sha256"]))
        else:
            groups[rule["domain"]].append((rule["action"], rule["include_subdomains"]))
    return groups


def rule_label(values, kind):
    actions = {"allow": "Cho phép", "block": "Chặn"}
    return " / ".join(actions[action] + (" cả miền con" if kind == "domain_rules" and scope else "")
                      for action, scope in values) if values else "Không đặt quy tắc riêng"


def rule_changes(before, after, kind, label):
    old = rule_values(before.get(kind, []), kind)
    new = rule_values(after[kind], kind)
    for name in sorted(old.keys() | new.keys(), key=lambda value: (value.casefold(), value)):
        if old[name] != new[name]:
            initial = rule_label(old[name], kind)
            current = rule_label(new[name], kind)
            if initial == current and kind == "app_rules":
                current += " · Đã đổi định danh ứng dụng"
            yield label + " · " + name, initial, current


def changes(before, after):
    original = before or {}
    rows = []
    for field, label in (("weekday_sec", "Hạn mức ngày thường"), ("weekend_sec", "Hạn mức cuối tuần")):
        old = original.get("quota", {}).get(field)
        new = after["quota"][field]
        if old != new:
            rows.append((label, NONE if old is None else activity_duration(old), activity_duration(new)))
    for index, day in enumerate(DAYS):
        start, end = 48 * index, 48 * (index + 1)
        old, new = original.get("schedule", "")[start:end], after["schedule"][start:end]
        if old != new:
            rows.append(("Lịch · " + day, schedule_ranges(old) if old else NONE, schedule_ranges(new)))
    rows.extend(rule_changes(original, after, "app_rules", "Ứng dụng"))
    rows.extend(rule_changes(original, after, "domain_rules", "Tên miền"))
    if before and before.get("safety_constraints") != after.get("safety_constraints"):
        rows.append(("Danh mục ngoại lệ an toàn", catalog_version(before), catalog_version(after)))
    return rows


def catalog_version(policy):
    catalog = policy.get("safety_constraints", {}).get("nt6_catalog")
    return f"v{catalog['version']}" if catalog else "Danh mục mặc định"


def diff_table(rows, previous, current):
    if not rows:
        return '<p class="muted">Các mục cấu hình hiển thị giống phiên bản trước.</p>'
    old_title = "Trước" if previous is None else f"Trước · v{previous}"
    cells = "".join(f'<tr><th scope="row">{esc(label)}</th><td>{esc(old)}</td><td>{esc(new)}</td></tr>'
                    for label, old, new in rows)
    return ('<table class="policy-diff"><thead><tr><th scope="col">Nội dung</th>'
            f'<th scope="col">{old_title}</th><th scope="col">Sau · v{current}</th></tr></thead>'
            f'<tbody>{cells}</tbody></table>')
