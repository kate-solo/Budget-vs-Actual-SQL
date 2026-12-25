"""Write the Power BI hand-over package: star schema as Parquet and the expected value of every measure from SQL."""
import json
import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "bva.duckdb"), read_only=True)

TABLES = {
    "Year": "select year as Year, year_start_date as \"Year Start\" from dim_year order by 1",
    "Municipality": """select municipality_code as "Municipality Code", municipality as Municipality, size_class as "Size Class"
                       from dim_municipality order by 1""",
    "Task": """select task_key as "Task Key", task_group as Task, policy_area as "Policy Area", comparable_area as "Comparable Area"
               from dim_task where not is_reserve_or_result order by 1""",
    "Comparable Area": "select distinct comparable_area as \"Comparable Area\" from dim_task where not is_reserve_or_result order by 1",
    "Cost Type": """select cost_type_key as "Cost Type Key", side as Side, cost_type as "Cost Type"
                    from dim_cost_type where not is_reserve_transfer order by 1""",
    "Budget Lines": """select year as Year, municipality_code as "Municipality Code", task_key as "Task Key", cost_type_key as "Cost Type Key",
                       budget_eur::bigint as "Budget EUR", actual_eur::bigint as "Actual EUR"
                       from fact_budget_line where not is_reserve_or_result order by all""",
    "Population": "select year as Year, municipality_code as \"Municipality Code\", population as Population from fact_population order by all",
    "Line History": """select year as Year, municipality_code as "Municipality Code", comparable_area as "Comparable Area",
                       budget_3y_eur::bigint as "Budget 3Y EUR", is_third_year_in_a_row as "Is Repeat Miss", direction as Direction
                       from budget_line_history where side = 'cost' and years_in_window = 3 and budget_3y_eur > 0 order by all""",
}
for name, sql in TABLES.items():
    con.execute(f"copy ({sql}) to '{OUT / name}.parquet' (format parquet, compression zstd)")

# Each context: extra SQL filters on the fact table and on the history table (None = measure not defined in that context).
CONTEXTS = {
    "No filter (all years)": ("year >= 2021", None),
    "Year = 2025": ("year = 2025", "year = 2025"),
    "Year = 2024": ("year = 2024", "year = 2024"),
    "Year = 2025, Comparable Area = Income support": (
        "year = 2025 and task_key in (select task_key from dim_task where comparable_area = 'Income support')",
        "year = 2025 and comparable_area = 'Income support'"),
    "Year = 2025, Size Class = 4. 100,000 and over": (
        "year = 2025 and municipality_code in (select municipality_code from dim_municipality where size_class like '4.%')",
        "year = 2025 and municipality_code in (select municipality_code from dim_municipality where size_class like '4.%')"),
    "Year = 2025, Cost Type = Hired staff": (
        "year = 2025 and cost_type_key = 'cost | Hired staff'", None),
}


def one(sql: str) -> dict:
    cur = con.execute(sql)
    return dict(zip([d[0] for d in cur.description], cur.fetchone()))


expected = {}
for label, (fact, hist) in CONTEXTS.items():
    pop = " and ".join(p for p in fact.split(" and ") if p.startswith(("year", "municipality_code")))
    v = one(f"""
        with p as (select sum(population) as residents, count(distinct municipality_code) as n from fact_population where {pop})
        select
            sum(budget_eur) filter (where side = 'cost') as "Cost Budget",
            sum(actual_eur) filter (where side = 'cost') as "Cost Actual",
            sum(variance_eur) filter (where side = 'cost') as "Cost Variance",
            sum(variance_eur) filter (where side = 'cost') / sum(budget_eur) filter (where side = 'cost') as "Cost Variance %",
            sum(variance_eur) filter (where side = 'cost') / any_value(residents) as "Cost Variance per Resident",
            sum(budget_eur) filter (where side = 'income') as "Income Budget",
            sum(actual_eur) filter (where side = 'income') as "Income Actual",
            sum(variance_eur) filter (where side = 'income') as "Income Variance",
            sum(result_effect_eur) as "Result Effect",
            any_value(n) as "Municipalities"
        from fact_budget_line, p where not is_reserve_or_result and {fact}""")
    if hist:
        v |= one(f"""
            select sum(budget_3y_eur) filter (where is_third_year_in_a_row) / sum(budget_3y_eur) as "Repeat Miss Share",
                   sum(budget_3y_eur) filter (where is_third_year_in_a_row and direction = 1) / sum(budget_3y_eur) as "Repeat Overspend Share"
            from budget_line_history where side = 'cost' and years_in_window = 3 and budget_3y_eur > 0 and {hist}""")
    expected[label] = v
(ROOT / "powerbi" / "expected.json").write_text(json.dumps(
    {"tolerance": "EUR measures: 1 EUR; ratios: 0.000001", "contexts": expected}, indent=2) + "\n")
print(json.dumps(expected, indent=1))
