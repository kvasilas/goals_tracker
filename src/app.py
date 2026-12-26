"""Web app: connects the features to HTTP. Rules and maths belong in features/."""

import os
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from flask import Flask, abort, jsonify, request
from werkzeug.exceptions import HTTPException

from features.entries.store import EntryStore, InvalidAmount, parse_amount
from features.goals.goals import load_goals
from features.progress.progress import calculate

ROOT = Path(__file__).resolve().parent.parent
RECENT_ENTRIES = 6


def create_app(goals_file=None, data_dir=None, timezone=None, clock=None) -> Flask:
    tz = ZoneInfo(timezone or os.environ.get("TZ") or "America/New_York")
    goals = load_goals(goals_file or os.environ.get("GOALS_FILE", ROOT / "goals.json"))
    store = EntryStore(data_dir or os.environ.get("DATA_DIR", ROOT / "data"))
    now = clock or (lambda: datetime.now(tz))
    app = Flask(__name__, static_folder="web/static")

    def find(goal_id):
        return goals.get(goal_id) or abort(404, "No goal has that id.")

    def summary(goal):
        entries = store.read(goal.id)
        recent = entries[-RECENT_ENTRIES:][::-1]
        return {
            "goal": asdict(goal),
            "progress": calculate(goal, entries, now().date(), tz),
            "recent": [{"id": e.id, "timestamp": e.timestamp.isoformat(), "amount": e.amount}
                       for e in recent],
        }

    @app.get("/")
    def page():
        return app.send_static_file("index.html")

    @app.get("/healthz")
    def health():
        return "ok"

    @app.get("/api/goals")
    def list_goals():
        return jsonify(goals=[summary(goal) for goal in goals.values()])

    @app.post("/api/goals/<goal_id>/entries")
    def add_entry(goal_id):
        goal = find(goal_id)
        body = request.get_json()
        if not isinstance(body, dict):
            abort(400, "Send a JSON object with an amount.")
        try:
            amount = parse_amount(body.get("amount"), goal.decimals)
        except InvalidAmount as error:
            abort(400, str(error))
        store.add(goal.id, amount, now())
        return jsonify(summary(goal)), 201

    @app.delete("/api/goals/<goal_id>/entries/<entry_id>")
    def delete_entry(goal_id, entry_id):
        goal = find(goal_id)
        if not store.delete(goal.id, entry_id):
            abort(404, "That entry was already deleted.")
        return jsonify(summary(goal))

    @app.errorhandler(HTTPException)
    def show_error(error):
        return jsonify(error=error.description), error.code

    return app
