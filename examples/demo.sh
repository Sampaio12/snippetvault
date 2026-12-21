#!/bin/sh
set -e
DB=$(mktemp -u).db
python3 -m snippetvault --db "$DB" import examples/snippets.json
python3 -m snippetvault --db "$DB" list
python3 -m snippetvault --db "$DB" search retry
python3 -m snippetvault --db "$DB" stats
rm -f "$DB"
