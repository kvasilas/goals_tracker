import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app import create_app

GOALS = {"goals": [
    {"id": "pushups", "name": "Push-ups", "unit": "push-ups", "target": 36500, "year": 2027, "color": "#e76624"},
    {"id": "miles", "name": "Miles", "unit": "miles", "target": 500, "year": 2027, "color": "#338ced", "decimals": 2},
]}


@pytest.fixture
def client(tmp_path):
    config = tmp_path / "goals.json"
    config.write_text(json.dumps(GOALS))
    now = datetime(2027, 1, 23, 7, 12, tzinfo=ZoneInfo("America/New_York"))
    return create_app(config, tmp_path / "data", "America/New_York", clock=lambda: now).test_client()


def test_page_and_health(client):
    assert b"<title>" in client.get("/").data
    assert client.get("/healthz").status_code == 200


def test_log_then_delete(client):
    made = client.post("/api/goals/pushups/entries", json={"amount": 25})
    assert made.status_code == 201
    body = made.get_json()
    assert body["progress"]["today"] == 25
    entry_id = body["recent"][0]["id"]
    after = client.delete(f"/api/goals/pushups/entries/{entry_id}")
    assert after.get_json()["progress"]["total"] == 0
    assert client.delete(f"/api/goals/pushups/entries/{entry_id}").status_code == 404


def test_lists_every_goal_with_newest_entries_first(client):
    for n in range(1, 11):
        client.post("/api/goals/pushups/entries", json={"amount": n})
    goals = client.get("/api/goals").get_json()["goals"]
    assert [g["goal"]["id"] for g in goals] == ["pushups", "miles"]
    assert [e["amount"] for e in goals[0]["recent"]] == [10, 9, 8, 7, 6, 5]


def test_bad_requests(client):
    assert client.post("/api/goals/nope/entries", json={"amount": 5}).status_code == 404
    bad = client.post("/api/goals/pushups/entries", json={"amount": -5})
    assert (bad.status_code, "error" in bad.get_json()) == (400, True)
    assert client.post("/api/goals/pushups/entries", json=[1]).status_code == 400
    # Only JSON is accepted, so another website cannot post entries through the browser.
    assert client.post("/api/goals/pushups/entries", data={"amount": 5}).status_code == 415
