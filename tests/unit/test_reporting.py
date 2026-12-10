"""Deterministic calendar boundaries, sorting and DNS/application metric semantics."""
from datetime import datetime, timezone

import pytest

from shared.reporting import window, aggregate


def utc_us(year,month,day,hour=0,minute=0):
    return int(datetime(year,month,day,hour,minute,tzinfo=timezone.utc).timestamp()*1_000_000)


def test_calendar_day_and_week_in_child_timezone():
    now = utc_us(2026,12,9,18)
    first,days,zone = window(now,"day","Asia/Ho_Chi_Minh")
    assert first==utc_us(2026,12,9,17)
    assert days==["2026-12-10"]
    first,days,zone = window(now,"week","Asia/Ho_Chi_Minh")
    assert first==utc_us(2026,12,6,17)
    assert days==["2026-12-07","2026-12-08","2026-12-09","2026-12-10"]


def test_top_ten_tie_break_and_no_dns_duration():
    ts = utc_us(2026,12,10,12)
    _,days,zone = window(ts,"day","UTC")
    rows = [{"ts":ts,"type":"app_stop","subject":f"app{i:02}.exe","duration_sec":10}
            for i in range(12)]
    rows += [{"ts":ts,"type":"domain_query","subject":"school.test","duration_sec":None},
             {"ts":ts,"type":"blocked_domain","subject":"school.test","duration_sec":None},
             {"ts":ts,"type":"app_start","subject":"app01.exe","duration_sec":None}]
    data = aggregate(rows,days,zone)
    assert data["app_duration_sec"]==120 and data["domain_query_count"]==1
    assert data["blocked_domain_count"]==1 and data["blocked_app_count"]==0
    assert len(data["top_apps"])==10 and data["top_apps"][0]["subject"]=="app00.exe"
    assert data["top_apps"][-1]["subject"]=="app09.exe"
    assert data["top_domains"]==[{"subject":"school.test","query_count":1}]
    assert data["days"][0]["app_duration_sec"]==120


@pytest.mark.parametrize("period",["all","yesterday",""])
def test_invalid_report_period(period):
    with pytest.raises(ValueError):
        window(utc_us(2026,12,10),period,"UTC")
