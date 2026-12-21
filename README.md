# SnippetVault

![SnippetVault demo](assets/banner.svg)

**Your code snippets, searchable in milliseconds — 100% local, no account, no cloud.**

Every developer re-Googles the same snippets: the retry helper, the disk-usage one-liner, that SQL query. SnippetVault keeps them in one local SQLite database with full-text search (FTS5), tags and favorites, so the snippet you saved once is one command away forever.

## Who it is for
Developers, sysadmins and students who collect reusable code and want it offline, private and scriptable — including in CI and air-gapped machines.

## Install
```bash
pip install .
snippetvault --version   # 1.0.0
```
Requires Python 3.10+. Runtime dependencies: **none** (standard library only).

## Quick start
```bash
snippetvault import examples/snippets.json
snippetvault list
snippetvault search retry
snippetvault add "Curl JSON POST" --language bash --tags http,api --code 'curl -s -X POST -H "Content-Type: application/json" -d '{}' URL'
snippetvault get 1
snippetvault stats
```

## Real output (from `examples/demo.sh`, unedited)
```
Imported 2 snippet(s)
#2 [bash] Find large files  tags=disk,ops
#1 [python] Retry with backoff *  tags=http,utils
(2 snippet(s))
#1 [python] Retry with backoff *  tags=http,utils
(1 result(s))
Total: 2
Favorites: 1
Languages: {"bash": 1, "python": 1}
Tags: {"disk": 1, "http": 1, "ops": 1, "utils": 1}
```

## Commands
| Command | What it does |
|---|---|
| `add TITLE [--code CODE \| --file FILE]` | Add a snippet (code also accepted from stdin) |
| `get ID` | Print one snippet in full |
| `list [--language L] [--tag T] [--favorites]` | List, newest first |
| `search QUERY` | Full-text search over title, code and description |
| `update ID [--title/--code/--language/--description/--tags/--favorite/--no-favorite]` | Edit in place, fully re-validated |
| `delete ID` | Delete (tags are removed with it) |
| `stats` | Totals, favorites, per-language and per-tag counts |
| `export [--format json\|md]` | Export the whole vault |
| `import FILE` | Import a JSON list — validated all-or-nothing: one bad item, nothing is written |

Global options: `--db PATH` or the `SNIPPETVAULT_DB` environment variable (default `~/.snippetvault.db`). Exit codes: `0` success, `2` expected error (printed as `error: ...`, never a traceback).

## Rules enforced
Titles 1–200 chars; code required, max 100,000 chars; description max 2,000 chars; all fields must be correctly typed (a numeric `code`, a string `tags` or a string `favorite` in an import file are rejected, never coerced); languages: python, javascript, typescript, bash, sql, go, rust, java, c, cpp, html, css, json, yaml, text; tags start with a letter or digit, followed by lowercase letters, digits, `-` or `_` (max 32 chars), de-duplicated; unknown import fields are rejected.

## Architecture
See [docs/architecture.md](docs/architecture.md). `models.py` validates, `db.py` stores (SQLite + FTS5 with LIKE fallback), `service.py` holds the use cases, `cli.py` is a thin argparse layer.

## Tests
```bash
pip install pytest
python -m pytest -q   # 30 tests
```
Full test matrix: [TESTES.md](TESTES.md).

## Backup & restore
The vault is a single SQLite file: copy it to back it up, copy it back to restore. Export to JSON/Markdown for a human-readable copy.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Security notes: [SECURITY.md](SECURITY.md).

## License
MIT — © 2026 Marcelo Sampaio. See [LICENSE](LICENSE).
