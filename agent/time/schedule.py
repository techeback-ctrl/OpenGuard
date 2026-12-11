"""Fixed UTC+7 policy calendar: Monday-first, 48 half-hour slots per day."""
from datetime import date, timedelta

from shared.commands import DAY_US, VN_OFFSET_US

EPOCH = date(1970,1,1)


def calendar(now):
    days,within = divmod(now+VN_OFFSET_US,DAY_US)
    local = EPOCH+timedelta(days=days)
    return local.isoformat(),local.weekday(),within//1_800_000_000


def rule(policy,now):
    day,weekday,slot = calendar(now)
    key = "weekday_sec" if weekday<5 else "weekend_sec"
    return day,policy["quota"][key],policy["schedule"][weekday*48+slot]=="1"
