#! /bin/bash

set -eu

if [[ $# -gt 1 || $# -eq 1 && "$1" != "-rbonly" ]]; then
	echo -e "build.sh: invalid argument(s)\nusage: build.sh [-rbonly]" >&2
	exit 1
fi

which curl python tar > /dev/null

cd "$(dirname "$(readlink -f "$BASH_SOURCE")")"

echo ":: linting ..."
ruff check .

ARCHIVE=all_downloads.tar.gz
if [[ -f "data/$ARCHIVE" ]]; then
	echo ":: skipped downloading $ARCHIVE (already exists)"
else
	echo ":: downloading $ARCHIVE ..."
	mkdir -p data
	curl -fsSL -o "data/$ARCHIVE" "https://cdn.rebrickable.com/media/downloads/${ARCHIVE}?$(date +%s)"
fi

echo ":: verifying archive contents ..."
diff <(tar -tf "data/$ARCHIVE" | LC_ALL=C sort) - <<-EOF
	color_mappings.csv
	colors.csv
	elements.csv
	inventories.csv
	inventory_minifigs.csv
	inventory_parts.csv
	inventory_sets.csv
	minifigs.csv
	part_categories.csv
	part_mappings.csv
	part_relationships.csv
	parts.csv
	set_mappings.csv
	sets.csv
	themes.csv
EOF

echo ":: extracting $ARCHIVE ..."
tar -xf "data/$ARCHIVE" -C data

echo ":: $(python -m sqlite3 --version)"

echo ":: creating Rebrickable tables ..."

apply_sql() {
	python -c "import sqlite3; sqlite3.connect('data/rb.db').executescript(open('$1').read())"
}

rm -f data/rb.db
apply_sql schema/rb_tables.sql

python build/import_rb_tables.py

echo ":: creating indexes on Rebrickable tables ..."
apply_sql schema/rb_indexes.sql

if [[ $# -eq 0 ]]; then
	echo ":: creating custom tables ..."
	apply_sql schema/custom_tables.sql

	python build/gen_color_properties.py
	python build/gen_similar_color_ids.py
	python build/gen_part_rels_resolved.py
	python build/gen_part_rels_extra.py

	echo ":: creating indexes on custom tables ..."
	apply_sql schema/custom_indexes.sql
fi

echo ":: running tests ..."

PYTEST_ARGS=(-q)
[[ $# -ne 0 ]] && PYTEST_ARGS+=(-m 'not custom_schema')
pytest "${PYTEST_ARGS[@]}"

echo ":: done"
