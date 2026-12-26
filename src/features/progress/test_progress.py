from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from features.entries.store import Entry
from features.goals.goals import Goal
from features.progress.progress import calculate

TZ = ZoneInfo("America/New_York")
GOAL = Goal(id="pushups", name="Push-ups", unit="push-ups", target=36500, year=2027, color="#e76624")


def entry(month, day, amount, year=2027, hour=12):
    return Entry("x", datetime(year, month, day, hour, tzinfo=TZ), amount)


def test_mid_year_numbers():
    p = calculate(GOAL, [entry(1, 1, 150), entry(1, 3, 100)], date(2027, 1, 3), TZ)
    assert p["status"] == "active"
    assert (p["total"], p["today"], p["remaining"]) == (250, 100, 36250)
    assert (p["expected"], p["difference"]) == (300, -50)
    assert (p["day_number"], p["days_left"]) == (3, 362)
    assert p["needed_per_day"] == round(36250 / 362, 2)
    assert p["average"] == 83.33
    assert p["days"] == [{"date": "2027-01-01", "amount": 150},
                         {"date": "2027-01-02", "amount": 0},
                         {"date": "2027-01-03", "amount": 100}]


def test_before_the_year_nothing_counts():
    p = calculate(GOAL, [entry(12, 26, 40, year=2026)], date(2026, 12, 26), TZ)
    assert p["status"] == "upcoming"
    assert (p["total"], p["today"], p["expected"], p["days_left"]) == (0, 40, 0, 365)
    assert p["needed_per_day"] == 100
    assert len(p["days"]) == 7
    assert p["days"][-1] == {"date": "2026-12-26", "amount": 40}


def test_after_the_year_is_frozen():
    p = calculate(GOAL, [entry(12, 31, 36500), entry(1, 2, 50, year=2028)], date(2028, 1, 2), TZ)
    assert p["status"] == "finished"
    assert (p["total"], p["difference"], p["days_left"]) == (36500, 0, 0)
    assert p["needed_per_day"] is None
    assert p["days"][-1]["date"] == "2027-12-31"


def test_last_day_has_no_daily_need():
    p = calculate(GOAL, [], date(2027, 12, 31), TZ)
    assert (p["status"], p["days_left"], p["needed_per_day"]) == ("active", 0, None)


def test_beating_the_target_leaves_nothing_remaining():
    p = calculate(GOAL, [entry(1, 1, 40000)], date(2027, 1, 1), TZ)
    assert (p["remaining"], p["needed_per_day"]) == (0, 0)


def test_days_follow_the_configured_time_zone():
    # 02:00 UTC on Jan 1 is still Dec 31 in New York.
    late = Entry("x", datetime(2027, 1, 1, 2, tzinfo=timezone.utc), 30)
    assert calculate(GOAL, [late], date(2027, 1, 1), TZ)["total"] == 0


def test_chart_covers_thirty_days():
    assert len(calculate(GOAL, [], date(2027, 6, 1), TZ)["days"]) == 30


def test_leap_year():
    leap = Goal(id="p", name="P", unit="p", target=366, year=2028, color="#e76624")
    assert calculate(leap, [], date(2028, 12, 31), TZ)["expected"] == 366


def test_decimal_totals_have_no_float_noise():
    miles = Goal(id="m", name="M", unit="miles", target=500, year=2027, color="#338ced", decimals=2)
    assert calculate(miles, [entry(1, 1, 0.1), entry(1, 1, 0.2)], date(2027, 1, 1), TZ)["total"] == 0.3
