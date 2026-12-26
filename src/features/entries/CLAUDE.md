# Entries

- The CSV files are the user's only record, and they analyze them elsewhere. Keep the columns `id,timestamp,amount`; add new columns only at the end, and keep reading old files.
- Timestamps always carry a UTC offset.
- Unreadable lines are skipped when reading but must survive a delete. Never drop them.
- The lock works within one process, so the Dockerfile runs one gunicorn worker.
- Run tests: `.venv/bin/pytest src/features/entries`
- Why CSV: `docs/decisions/001-csv-storage.md`
