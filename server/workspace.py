"""Shared navigation for authenticated parent pages. No persisted browser selection."""
from html import escape

ICONS = {
    "brand": "M12 2 3 6v6c0 5 5 8 9 10 4-2 9-5 9-10V6Z M8 12l3 3 5-6",
    "overview": "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
    "profiles": "M2 21v-2a6 6 0 0 1 6-6h2a6 6 0 0 1 6 6v2 M5 7a4 4 0 1 0 8 0 4 4 0 1 0-8 0 M16 3a4 4 0 0 1 0 8 M18 14q4 1 4 6",
    "policy": "M3 6h4m4 0h10M3 18h10m4 0h4 M7 4h4v4H7z M13 16h4v4h-4z",
    "requests": "M3 13l4-9h10l4 9v7H3z M3 13h5l2 3h4l2-3h5",
    "reports": "M4 20V12 M12 20V4 M20 20V8",
    "monitor": "M4 4h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z M12 17v4M8 21h8",
    "more": "M5 12h.01M12 12h.01M19 12h.01",
    "key": "M14 13a5.5 5.5 0 1 0-3-3l-8 8v3h4v-3h3v-2z M17 7h.01",
    "down": "m6 9 6 6 6-6",
    "right": "m9 6 6 6-6 6",
    "plus": "M5 12h14M12 5v14",
}


def icon(name):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{ICONS[name]}"/></svg>')


def rail(active, *, device=None, report=None, policy=True, requests=True, reports=True):
    home = "/ui/parent"
    suffix = "/" + escape(device, quote=True) if device else ""
    editor = f"{home}/devices{suffix}/policy" if device else home + "#profiles"
    links = (("overview", "Tổng quan", home + "#overview"),
             ("profiles", "Hồ sơ trẻ", home + "#profiles"),
             ("policy", "Chính sách", editor if policy else None),
             ("requests", "Yêu cầu", home + "/requests" if requests else None),
             ("reports", "Báo cáo", (report or home + "#reports" + suffix) if reports else None))
    items = []
    for key, label, path in links:
        if path:
            state = ' aria-current="page"' if active == key else ""
            badge = '<span id="queue-badge" hidden></span>' if key == "requests" else ""
            items.append(f'<a href="{path}" data-work-link="{key}"{state}>{icon(key)}<span>{label}</span>{badge}</a>')
    return ('<aside class="workspace-rail"><a class="workspace-brand" href="/ui/parent">'
            f'<span>{icon("brand")}</span><div>OpenGuard<small>Kids</small></div></a>'
            f'<nav aria-label="Điều hướng phụ huynh">{"".join(items)}</nav>'
            '<div class="workspace-role"><span class="avatar">PH</span>Phụ huynh</div></aside>')
