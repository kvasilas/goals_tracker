import json

import pytest

from features.goals.goals import GoalConfigError, load_goals

VALID = {"id": "miles", "name": "Miles run", "unit": "miles", "target": 500,
         "year": 2027, "color": "#338ced", "quick_add": [1, 3.1], "decimals": 2}


def write(tmp_path, *goals):
    path = tmp_path / "goals.json"
    path.write_text(json.dumps({"goals": list(goals)}))
    return path


def test_loads_a_goal(tmp_path):
    goal = load_goals(write(tmp_path, VALID))["miles"]
    assert (goal.name, goal.target, goal.quick_add) == ("Miles run", 500, (1, 3.1))


def test_quick_add_and_decimals_are_optional(tmp_path):
    raw = {k: v for k, v in VALID.items() if k not in ("quick_add", "decimals")}
    goal = load_goals(write(tmp_path, raw))["miles"]
    assert (goal.quick_add, goal.decimals) == ((), 0)


@pytest.mark.parametrize("change", [
    {"id": "../etc"}, {"id": "Miles"}, {"target": 0}, {"target": "500"},
    {"color": "red"}, {"year": "2027"}, {"decimals": -1}, {"name": ""},
    {"quick_add": [0]}, {"quick_add": [1.234]}, {"colour": "#ffffff"},
])
def test_rejects_bad_values(tmp_path, change):
    with pytest.raises(GoalConfigError):
        load_goals(write(tmp_path, {**VALID, **change}))


def test_rejects_missing_field_and_duplicates(tmp_path):
    with pytest.raises(GoalConfigError, match="target"):
        load_goals(write(tmp_path, {k: v for k, v in VALID.items() if k != "target"}))
    with pytest.raises(GoalConfigError, match="more than once"):
        load_goals(write(tmp_path, VALID, VALID))


def test_reports_invalid_json(tmp_path):
    path = tmp_path / "goals.json"
    path.write_text("{")
    with pytest.raises(GoalConfigError, match="goals.json"):
        load_goals(path)
