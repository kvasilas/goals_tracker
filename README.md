# goals_tracker

A small dashboard for tracking yearly goals. It runs on a Raspberry Pi and is reached over Tailscale.

## Put it on the Pi

The Pi needs Docker with the Compose plugin. On your computer, with Docker running:

```sh
deploy/build.sh
scp -r dist/goals-tracker <user>@<pi-name>:
ssh <user>@<pi-name> 'sh goals-tracker/install.sh'
```

The build is for a 32-bit Pi (`uname -m` prints `armv7l`). For a 64-bit one, run `PLATFORM=linux/arm64 deploy/build.sh`.

Then open `http://<pi-name>:3650`. Run the same three commands to update; your logged entries stay in place.

There is no login, so anything that can reach port 3650 on the Pi can use the tracker. That includes your home network as well as your tailnet.

## Your data

Entries are on the Pi in `~/goals-tracker/data/`, one CSV per goal:

```csv
id,timestamp,amount
3f9a1c0b7d2e,2027-01-23T07:12:05-05:00,25
```

Copy it to your computer: `scp <user>@<pi-name>:goals-tracker/data/pushups.csv .`

## Add a goal

Add an entry to `goals.json`, then deploy again. For example:

```json
{
  "id": "miles",
  "name": "Miles run",
  "unit": "miles",
  "target": 500,
  "year": 2027,
  "color": "#338ced",
  "quick_add": [1, 3, 5],
  "decimals": 2
}
```

`id` names the CSV file, so don't change it once you have logged entries. Use a new `id` for each year, such as `pushups-2028`. `quick_add` and `decimals` are optional.

## Work on it locally

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/flask --app src/app.py run --port 3650
.venv/bin/pytest
```
