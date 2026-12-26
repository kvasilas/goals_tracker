# Goals

- A goal's `id` is also its CSV file name. Changing it orphans the logged entries.
- A new setting needs a default, so existing `goals.json` files keep working. Unknown settings are rejected to catch typos.
- `goals.json` is read once at startup, so restart after changing it.
- Run tests: `.venv/bin/pytest src/features/goals`
