# Test matrix — SnippetVault 1.0.0

Environment: Python 3.12.3, pytest, isolated venv, `pip install -e .` verified. Final run after the independent audit round: **30 passed, 0 failed**.

| ID | Test | Expected | Result | Status |
|---|---|---|---|---|
| T-01 | `add_get` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-02 | `empty_title` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-03 | `empty_code` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-04 | `bad_language` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-05 | `bad_tag` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-06 | `tags_normalised` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-07 | `search_fts` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-08 | `search_empty` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-09 | `list_filters` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-10 | `favorites` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-11 | `update` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-12 | `update_invalid` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-13 | `update_missing` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-14 | `delete` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-15 | `delete_cascades_tags` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-16 | `stats` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-17 | `export_import_roundtrip` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-18 | `export_markdown` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-19 | `import_invalid_json` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-20 | `import_not_list` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-21 | `import_unknown_field_no_partial` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-22 | `cli_flow` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-23 | `cli_missing_returns_2` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-24 | `cli_invalid_language_clean_error` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |
| T-25 | `duplicate_adds_allowed` | As asserted in `tests/test_snippetvault.py` | pytest passed | PASSOU |

Regression tests added after the independent audit (T-26..T-30): search-after-update returns no stale FTS terms (D1, HIGH — FTS5 external-content delete now uses the special 'delete' command with the old values); huge IDs, corrupt databases and missing directories return clean exit 2 (D2/D4); imports with wrongly-typed fields (numeric/null title or code, string tags, string favorite) are rejected with nothing written (D3/D5/D6); `--code`/`--file` and `--favorite`/`--no-favorite` are now mutually exclusive in argparse (D8); README rules corrected (D7).

| T-26 | `search_after_update_no_stale_terms` | Old terms return 0 results, new term returns 1 after update | pytest passed | PASSOU |
| T-27 | `cli_huge_id_clean_error` | Exit 2, no traceback, for a >int64 ID | pytest passed | PASSOU |
| T-28 | `import_wrong_types_rejected` | 8 wrongly-typed imports all rejected, vault stays empty | pytest passed | PASSOU |
| T-29 | `cli_corrupt_db_clean_error` | Exit 2, no traceback, on a non-SQLite file | pytest passed | PASSOU |
| T-30 | `cli_missing_dir_clean_error` | Exit 2, no traceback, on a DB path in a missing directory | pytest passed | PASSOU |

Notes: first run was 23/25 — two real defects found and fixed before delivery: (1) tag de-duplication raised ValueError on a repeated tag instead of de-duplicating; (2) JSON export included internal fields (id/timestamps) that import rejects, breaking the export→import roundtrip. Export now emits only importable fields. Both regressions are covered by T-06 and T-17. No test is PENDENTE or BLOQUEADO.
