# Progress

- Keep `calculate` pure: pass in today's date and the time zone, never read the clock.
- Entries outside the goal's year stay in the CSV but don't count toward the total.
- Pace compares against the target for the end of today, so being behind each morning is expected.
- Run tests: `.venv/bin/pytest src/features/progress`
