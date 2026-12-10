"""Shared report calculations on eligible synchronized records, never DNS duration."""
from collections import defaultdict
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from shared.events import RETENTION_US

PERIODS = ("day", "week")


def from_us(value, zone=timezone.utc):
    return datetime(1970, 1, 1, tzinfo=timezone.utc).astimezone(zone) + timedelta(0) if value == 0 else (
        datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=value)).astimezone(zone)


def window(now, period, zone_name):
    if period not in PERIODS:
        raise ValueError("invalid report period")
    zone = ZoneInfo(zone_name)
    today = from_us(now, zone).date()
    start = today if period == "day" else today - timedelta(days=today.weekday())
    midnight = datetime.combine(start, time.min, tzinfo=zone).astimezone(timezone.utc)
    delta = midnight - datetime(1970, 1, 1, tzinfo=timezone.utc)
    lower = (delta.days*86400+delta.seconds)*1_000_000+delta.microseconds
    days = [(start+timedelta(days=i)).isoformat() for i in range((today-start).days+1)]
    return lower, days, zone


def top(values, field):
    return [{ "subject": subject, field: count }
            for subject, count in sorted(values.items(), key=lambda pair: (-pair[1], pair[0]))[:10]]


def aggregate(records, days, zone):
    daily = {day: {"date": day, "app_duration_sec": 0, "domain_query_count": 0,
                   "blocked_count": 0} for day in days}
    apps, domains, blocked_apps, blocked_domains = [defaultdict(int) for _ in range(4)]
    count = 0
    for event in records:
        count += 1
        day = from_us(event["ts"], zone).date().isoformat()
        group = daily[day]
        kind, subject = event["type"], event["subject"]
        if kind == "app_stop":
            duration = event["duration_sec"]
            apps[subject] += duration
            group["app_duration_sec"] += duration
        elif kind == "domain_query":
            domains[subject] += 1
            group["domain_query_count"] += 1
        elif kind in ("blocked_app", "blocked_domain"):
            (blocked_apps if kind == "blocked_app" else blocked_domains)[subject] += 1
            group["blocked_count"] += 1
    return {"event_count": count, "app_duration_sec": sum(apps.values()),
            "domain_query_count": sum(domains.values()), "blocked_app_count": sum(blocked_apps.values()),
            "blocked_domain_count": sum(blocked_domains.values()), "days": list(daily.values()),
            "top_apps": top(apps, "duration_sec"), "top_domains": top(domains, "query_count"),
            "blocked_apps": top(blocked_apps, "blocked_count"),
            "blocked_domains": top(blocked_domains, "blocked_count")}
