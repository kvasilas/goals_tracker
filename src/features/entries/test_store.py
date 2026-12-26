from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from features.entries.store import EntryStore, InvalidAmount, parse_amount

NOW = datetime(2027, 1, 23, 7, 12, 5, tzinfo=ZoneInfo("America/New_York"))


@pytest.fixture
def store(tmp_path):
    return EntryStore(tmp_path / "data")


def test_no_file_means_no_entries(store):
    assert store.read("pushups") == []


def test_add_writes_a_readable_csv(store):
    entry = store.add("pushups", 25, NOW)
    text = (store.folder / "pushups.csv").read_text()
    assert text == f"id,timestamp,amount\n{entry.id},2027-01-23T07:12:05-05:00,25\n"
    assert store.read("pushups") == [entry]


def test_goals_use_separate_files(store):
    store.add("pushups", 25, NOW)
    store.add("miles", 3.1, NOW)
    assert [e.amount for e in store.read("miles")] == [3.1]


def test_delete_removes_only_that_entry(store):
    first, second = store.add("pushups", 10, NOW), store.add("pushups", 20, NOW)
    assert store.delete("pushups", first.id) is True
    assert store.read("pushups") == [second]
    assert store.delete("pushups", first.id) is False


def test_damaged_line_is_skipped_but_never_erased(store):
    first = store.add("pushups", 10, NOW)
    path = store.folder / "pushups.csv"
    # Power lost in the middle of a write: a partial line with no newline.
    path.write_text(path.read_text() + "abc,2027-01-2")
    second = store.add("pushups", 20, NOW)
    assert store.read("pushups") == [first, second]
    store.delete("pushups", first.id)
    assert "abc,2027-01-2\n" in path.read_text()
    assert store.read("pushups") == [second]


def test_line_without_utc_offset_is_skipped(store):
    store.add("pushups", 10, NOW)
    path = store.folder / "pushups.csv"
    path.write_text(path.read_text() + "x,2027-01-23T07:00:00,5\n")
    assert len(store.read("pushups")) == 1


def test_simultaneous_adds_are_all_kept(store):
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda n: store.add("pushups", n, NOW), range(1, 101)))
    assert sum(e.amount for e in store.read("pushups")) == 5050


@pytest.mark.parametrize("raw,decimals,expected", [(25, 0, 25), ("25", 0, 25), (3.1, 2, 3.1), ("3.10", 2, 3.1)])
def test_parse_amount(raw, decimals, expected):
    assert parse_amount(raw, decimals) == expected


@pytest.mark.parametrize("raw", [0, -5, "", None, True, "abc", "nan", "inf", 2.5, 1_000_001, [], "1e999999"])
def test_parse_amount_rejects(raw):
    with pytest.raises(InvalidAmount):
        parse_amount(raw, 0)
