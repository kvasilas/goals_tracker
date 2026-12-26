# Goals tracker

A personal dashboard for logging progress on yearly goals, used over Tailscale from a Raspberry Pi. Stack: Python, Flask, CSV files, plain HTML/CSS/JS.

## Commands

- Install: `python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt`
- Run locally: `.venv/bin/flask --app src/app.py run --port 3650`
- Test: `.venv/bin/pytest`
- Build for the Pi: `deploy/build.sh`

## Global rules

- A new goal that is a number logged toward a yearly target is only a new entry in `goals.json`. Never add code for one specific goal.
- `src/app.py` only connects HTTP to the features. Put rules and maths in `src/features/`.
- The page must work without internet access: no CDN links, and no build step for the frontend.
- There is no login, on purpose. Keep write endpoints JSON-only so other websites can't post to them.

## Feature map

Before planning, answering questions about, or changing a feature, read its instructions below.

- Goals: `src/features/goals/CLAUDE.md` - loading and checking `goals.json`
- Entries: `src/features/entries/CLAUDE.md` - the CSV files
- Progress: `src/features/progress/CLAUDE.md` - totals, pace and chart data

## Keeping these instructions current

- When a change makes an instruction wrong, update the instruction in the same commit.
- Put a rule in the narrowest place that covers it: feature file first, root file last.
- Record why a significant choice was made in the docs/decisions folder, and link to it instead of repeating it.
