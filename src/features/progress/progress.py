"""Works out totals, pace and chart data for one goal. No files or web code."""

from collections import defaultdict
from datetime import date, timedelta

CHART_DAYS = 30
PREVIEW_DAYS = 7


def calculate(goal, entries, today: date, tz) -> dict:
    first, last = date(goal.year, 1, 1), date(goal.year, 12, 31)
    days_in_year = (last - first).days + 1

    by_day = defaultdict(float)
    for entry in entries:
        by_day[entry.timestamp.astimezone(tz).date()] += entry.amount

    if today < first:
        status, day_number, chart_end = "upcoming", 0, today
        chart_start = today - timedelta(days=PREVIEW_DAYS - 1)
    else:
        status = "finished" if today > last else "active"
        chart_end = min(today, last)
        day_number = (chart_end - first).days + 1
        chart_start = max(first, chart_end - timedelta(days=CHART_DAYS - 1))

    def clean(value, places=goal.decimals):
        value = round(value, places)
        return int(value) if value == int(value) else value

    total = clean(sum(amount for day, amount in by_day.items() if first <= day <= last))
    remaining = clean(max(0, goal.target - total), 3)
    expected = goal.target * day_number / days_in_year
    days_left = days_in_year - day_number
    chart_length = (chart_end - chart_start).days + 1
    chart = [chart_start + timedelta(days=n) for n in range(chart_length)]

    return {
        "status": status,
        "date": today.isoformat(),
        "total": total,
        "today": clean(by_day.get(today, 0)),
        "remaining": remaining,
        "expected": clean(expected, 1),
        "difference": clean(total - expected, 1),
        "daily_target": clean(goal.target / days_in_year, 2),
        "needed_per_day": clean(remaining / days_left, 2) if days_left else None,
        "average": clean(total / day_number, 2) if day_number else 0,
        "day_number": day_number,
        "days_in_year": days_in_year,
        "days_left": days_left,
        "days": [{"date": day.isoformat(), "amount": clean(by_day.get(day, 0))} for day in chart],
    }
