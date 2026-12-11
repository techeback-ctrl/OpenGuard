"""Regression for read-boundary timing and the unchanged absolute error gate."""
from types import SimpleNamespace

import pytest

from quota_timing import CounterReading,read_counter,stopwatch_error


def test_counter_read_brackets_sql_not_connection_close():
    ticks = iter((0.0,0.2,0.3,1.4))
    closed = []

    class Connection:
        def close(self):
            closed.append(True)

    store = SimpleNamespace(journal=SimpleNamespace(_connect=Connection),
                            read=lambda db:{"used_sec":19})
    reading = read_counter(store,clock=lambda:next(ticks))
    assert reading.midpoint==pytest.approx(0.25)
    assert reading.uncertainty==pytest.approx(0.05)
    assert reading.closed==1.4 and closed==[True]


def test_delayed_close_cannot_distort_measurement():
    before = CounterReading(100,0,0,0.02,0.03)
    after = CounterReading(120,20,20,20.02,21.1)
    elapsed,measured,error = stopwatch_error(before,after)
    assert elapsed==pytest.approx(20)
    assert measured==20
    assert error==pytest.approx(0.02)


def test_missing_usage_and_read_uncertainty_are_not_ignored():
    before = CounterReading(100,0,0,0.1,0.2)
    after = CounterReading(118,20,20.1,20.2,20.3)
    elapsed,measured,error = stopwatch_error(before,after)
    assert measured==18 and elapsed>20
    assert error>2
