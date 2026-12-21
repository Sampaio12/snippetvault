# Architecture

- `models.py` — validated `Snippet` dataclass and tag rules (no I/O).
- `db.py` — SQLite store: `snippets` + `tags` tables, FTS5 virtual table with LIKE fallback when FTS5 is unavailable, foreign keys on, tag cascade on delete.
- `service.py` — add/export/import use cases. Import validates the whole file before writing anything, so a bad file never leaves a partial import.
- `cli.py` — argparse CLI; expected errors become `error: ...` on stderr with exit code 2, never a traceback.

Data lives in one local SQLite file (default `~/.snippetvault.db`, override with `--db` or `SNIPPETVAULT_DB`). No network, no accounts, no telemetry.
