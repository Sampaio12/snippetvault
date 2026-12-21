# Changelog

## [1.0.0] - 2026-12-21
- Audit round (independent review, same day): fixed stale FTS results after update (D1, HIGH), clean exit 2 for huge IDs / corrupt or unreachable databases (D2/D4), strict type validation on import (D3/D5/D6), mutually exclusive CLI flags (D8) — suite grew 25 -> 30 tests, all passing.
- Initial release: add/get/list/search/update/delete, tags, favorites, FTS5 search, stats, JSON/Markdown export, validated all-or-nothing JSON import, CLI with clean exit codes.
