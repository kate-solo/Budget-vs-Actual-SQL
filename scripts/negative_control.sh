#!/bin/bash
# Break the data on purpose and check that the tests notice. Each case must FAIL; a pass here means a blind test.
set -uo pipefail
cd "$(dirname "$0")/.."
export BVA_DB=data/negative_control.duckdb
bad=0
run_case() { # name, SQL that damages the raw data, test expected to fail
    rm -f "$BVA_DB"*; python ingest/load.py >/dev/null
    python -c "import duckdb,sys; duckdb.connect('$BVA_DB').execute(sys.argv[1])" "$2"
    out=$(dbt build --profiles-dir . ${BVA_SAMPLE:+--vars '{sample: true}'} 2>&1)
    if grep -Eq "(Failed|Error).*$3|$3.*(fail|FAIL)" <<<"$out"; then echo "caught    $1  ->  $3"
    else echo "NOT CAUGHT $1 (expected $3)"; bad=1; fi
}
run_case "2% of rows duplicated" "insert into raw.iv3_cells select * from raw.iv3_cells where hash(municipality, task_field, category, year) % 50 = 0" source_cells_are_unique
run_case "unknown task code" "update raw.iv3_cells set task_field = '9.99' where task_field = '6.3'" not_null_fact_budget_line_task_key
run_case "staff costs lost from the accounts" "delete from raw.iv3_cells where category = 'L1.1' and report_type like '%X005'" budgets_balance
[ -n "${BVA_SAMPLE:-}" ] || run_case "one large municipality missing" "delete from raw.iv3_cells where municipality = 'GM0363'" matches_cbs_published_totals
rm -f "$BVA_DB"*
exit $bad
