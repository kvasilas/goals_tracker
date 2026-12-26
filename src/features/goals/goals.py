"""Loads and checks the goal definitions in goals.json."""

import json
import re
from dataclasses import MISSING, dataclass, fields
from pathlib import Path


class GoalConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Goal:
    id: str
    name: str
    unit: str
    target: float
    year: int
    color: str
    quick_add: tuple = ()
    decimals: int = 0


def load_goals(path) -> dict[str, Goal]:
    """Return the goals keyed by id, in the order they appear in the file."""
    path = Path(path)
    try:
        items = json.loads(path.read_text(encoding="utf-8"))["goals"]
    except OSError as error:
        raise GoalConfigError(f"Cannot read {path}: {error}") from error
    except (ValueError, KeyError, TypeError) as error:
        raise GoalConfigError(f'{path.name} must be JSON with a "goals" list: {error}') from error
    if not isinstance(items, list):
        raise GoalConfigError(f'{path.name}: "goals" must be a list')

    goals = {}
    for item in items:
        goal = _parse(item)
        if goal.id in goals:
            raise GoalConfigError(f'Goal id "{goal.id}" is used more than once')
        goals[goal.id] = goal
    return goals


def _parse(item) -> Goal:
    if not isinstance(item, dict):
        raise GoalConfigError(f"Each goal must be an object, not {item!r}")
    label = item.get("id", "without an id")
    known = {f.name for f in fields(Goal)}
    required = {f.name for f in fields(Goal) if f.default is MISSING}
    if missing := required - item.keys():
        raise GoalConfigError(f"Goal {label}: missing {', '.join(sorted(missing))}")
    if unknown := item.keys() - known:
        raise GoalConfigError(f"Goal {label}: unknown setting {', '.join(sorted(unknown))}")

    def check(ok, message):
        if not ok:
            raise GoalConfigError(f"Goal {label}: {message}")

    # The id becomes a file name, so it is kept to safe characters.
    check(isinstance(item["id"], str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]*", item["id"]),
          "id must use only lowercase letters, digits, - and _")
    for key in ("name", "unit"):
        check(isinstance(item[key], str) and item[key].strip(), f"{key} must be text")
    check(_is_number(item["target"]) and item["target"] > 0, "target must be a number above 0")
    check(type(item["year"]) is int and 2000 <= item["year"] <= 9998, "year must be a whole number like 2027")
    check(isinstance(item["color"], str) and re.fullmatch(r"#[0-9a-fA-F]{6}", item["color"]),
          "color must look like #e76624")
    decimals = item.get("decimals", 0)
    check(type(decimals) is int and 0 <= decimals <= 3, "decimals must be 0 to 3")
    quick_add = item.get("quick_add", [])
    check(isinstance(quick_add, list)
          and all(_is_number(n) and n > 0 and round(n, decimals) == n for n in quick_add),
          "quick_add must be a list of numbers above 0 that fit the decimals setting")
    return Goal(**{**item, "quick_add": tuple(quick_add)})


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)
