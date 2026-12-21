"""Only the authenticated Agent can change the quota. The browser estimates its display."""
from contextlib import contextmanager

import pytest

from report_browser import Browser, wait_until
from server.devices import Devices, OFFLINE_US
from shared.commands import DAY_US, VN_OFFSET_US, local_day
from test_dashboard_browser import visit
from test_dashboard_session import binary
from test_enrollment import endpoint, lab as base_lab
from test_heartbeat import heartbeat, payload
from test_requests import device, lab


def confirm(lab, endpoint, device, seconds, status="online"):
    packet = payload(device, policy_version=1, quota_period=local_day(lab[1].clock()),
                     status=status, remaining_sec=seconds)
    assert heartbeat(endpoint, device, packet)[0] == 200


@contextmanager
def opened(binary, tmp_path, endpoint):
    with Browser(binary, tmp_path / "quota", tmp_path / "certs" / "server.pem") as browser:
        browser.mobile()
        visit(browser, f"https://localhost:{endpoint[0]}/ui/parent",
              "document.querySelector('#dashboard')")
        browser.expand_family_devices()
        browser.value("document.querySelector('[data-family-open]').click()")
        browser.wait("!document.querySelector('#selected-quota').hidden")
        yield browser


def seconds_left(browser):
    value = browser.value("document.querySelector('#selected-balance').innerText")
    hours, minutes, seconds = map(int, value.split(" · ")[0].split(":"))
    return hours * 3600 + minutes * 60 + seconds


def test_countdown_reconciles_once_per_agent_sample(lab, endpoint, device, binary, tmp_path):
    confirm(lab, endpoint, device, 179)
    with opened(binary, tmp_path, endpoint) as browser:
        browser.value("window.polls=0; document.querySelector('#dashboard').addEventListener("
                      "'dashboard-updated', () => window.polls++)")
        first = seconds_left(browser)
        assert 170 <= first <= 179
        wait_until(lambda: seconds_left(browser) < first, timeout=4)
        label = "document.querySelector('#selected-quota').innerText"
        assert "Ước tính" in browser.value(label) and "Đồng bộ" in browser.value(label)
        browser.value("document.querySelector('#manage-profile').click()")
        browser.wait("!document.querySelector('#profile-list').hidden")
        row = "document.querySelector('[data-device-balance]').textContent"
        reading = browser.value(row)
        wait_until(lambda: browser.value(row) != reading, timeout=4)
        browser.value("document.querySelector('[data-open-child]').click()")
        wait_until(lambda: browser.value("window.polls") >= 1, timeout=22)
        assert 145 <= seconds_left(browser) <= first - 10
        confirm(lab, endpoint, device, 1079, "locked")
        wait_until(lambda: seconds_left(browser) == 1079, timeout=23)
        assert "Tạm dừng" in browser.value(label)
        stamp = browser.value(label)
        wait_until(lambda: browser.value(label) != stamp, timeout=4)
        assert seconds_left(browser) == 1079
        assert browser.value("document.documentElement.scrollWidth <= innerWidth + 1")


@pytest.mark.parametrize("status", ["idle", "locked", "online"])
def test_countdown_stops_when_inactive_or_zero(lab, endpoint, device, binary, tmp_path, status):
    confirm(lab, endpoint, device, 2, status)
    with opened(binary, tmp_path, endpoint) as browser:
        label = "document.querySelector('#selected-quota').innerText"
        if status == "online":
            wait_until(lambda: seconds_left(browser) == 0, timeout=5)
        else:
            assert "Tạm dừng" in browser.value(label)
        previous = browser.value(label)
        wait_until(lambda: browser.value(label) != previous, timeout=4)
        assert seconds_left(browser) == (0 if status == "online" else 2)
        browser.value("window.dispatchEvent(new Event('offline'))")
        assert browser.value("!document.querySelector('#selected-balance')")


def test_reload_keeps_elapsed_time_and_timers_catch_up(lab, endpoint, device, binary, tmp_path):
    confirm(lab, endpoint, device, 600)
    with opened(binary, tmp_path, endpoint) as browser:
        first = seconds_left(browser)
        wait_until(lambda: seconds_left(browser) <= first - 2, timeout=5)
        before_reload = seconds_left(browser)
        visit(browser, f"https://localhost:{endpoint[0]}/ui/parent",
              "document.querySelector('#dashboard')")
        browser.expand_family_devices()
        browser.value("document.querySelector('[data-family-open]').click()")
        browser.wait("!document.querySelector('#selected-quota').hidden")
        assert seconds_left(browser) <= before_reload
        current = seconds_left(browser)
        # Simulate a throttled browser timer. The parent's wall clock is unrelated to quota.
        browser.value("window.elapsed = performance.now.bind(performance); Date.now = () => 0;"
                      "performance.now = () => window.elapsed() + 12000")
        wait_until(lambda: seconds_left(browser) <= current - 12, timeout=4)
        assert seconds_left(browser) >= current - 17
        browser.value("performance.now = () => window.elapsed() + 181000")
        browser.wait("document.querySelector('#selected-balance').textContent === 'Chờ thiết bị xác nhận'")
        assert "Ước tính" not in browser.value("document.querySelector('#selected-quota').innerText")


def test_balance_projection_expires_at_vietnam_midnight_or_offline():
    midnight = 21000 * DAY_US - VN_OFFSET_US
    cache = Devices(None)
    for age in (2_000_000, DAY_US // 2):
        seen = midnight - age
        sample = dict(policy_version=2, remaining_sec=600, status="online", quota_period=local_day(seen))
        cache.update_balance("pc", "child", 2, sample, seen)
        device = dict(device_id="pc", last_seen=seen, published_version=2, presence="online")
        cache.attach_balances(dict(server_time_utc=seen, children=[dict(child_id="child", devices=[device])]))
        assert device["balance_until_us"] == min(midnight, seen + OFFLINE_US)
