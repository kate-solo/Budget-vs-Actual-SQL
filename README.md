# Budget vs. actual in Dutch municipalities

**Business question:** Where do municipal budgets and year-end accounts part ways, and is it the same place every year?

## Answer: 40%

of the money Dutch municipalities budgeted for spending in 2023-2025 sat on budget lines that missed by 5% or more
**in the same direction three years in a row**. If misses were independent from year to year, about 23% would.
Almost all of it is overspending (36% over, 4% under).

![Share of budget with a repeating miss, by task](docs/persistent_by_task.svg)

## What I would recommend

1. **Budget hired staff openly.** Municipalities budgeted €1.0 bn for temporary staff in 2025 and booked €3.0 bn;
   in 2023-2025 the actual was 2.9 to 3.7 times the budget every year. Covering unfilled vacancies may explain part of it, but own and
   hired staff together still ended €1.6 bn (9%) over in 2025.
2. **Start next year's budget review with the repeat misses,** not with the largest variance: care, income support and
   council services first. Waste and sewerage, funded by their own fees, rarely repeat.
3. **Do not simply add last year's gap.** I tested that: correcting repeat-miss lines with their own history cut the 2025 budget
   error by only 11%, and correcting the other lines made it slightly worse. The gap needs an owner, not a formula.

Not every overspend is bad news. Community services cost €1.5 bn more than budgeted in 2025 but brought in
€1.7 bn more income, which fits grants awarded during the year.

## Data model

```mermaid
erDiagram
    dim_year ||--o{ fact_budget_line : year
    dim_municipality ||--o{ fact_budget_line : municipality_code
    dim_task ||--o{ fact_budget_line : task_key
    dim_cost_type ||--o{ fact_budget_line : cost_type_key
    fact_budget_line {
        decimal budget_eur
        decimal actual_eur
        decimal variance_eur
        decimal result_effect_eur
    }
```

`staging` cleans the CBS cells, `marts` holds the star schema, `analysis` answers the questions. DuckDB + dbt; all calculations are SQL.

## Queries worth reading

- [`budget_line_history.sql`](models/analysis/budget_line_history.sql): three-year streaks with `lag()`, guarded against missing years.
- [`persistent_variance.sql`](models/analysis/persistent_variance.sql): the headline next to what coincidence alone would give.
- [`reserve_effect.sql`](models/analysis/reserve_effect.sql): why reserve transfers must be removed. Left in, the 2025 overspend reads
  €12.9 bn instead of €5.3 bn.

## How it was checked

- **Against the publisher:** national totals for 2023-2025 are within 0.24% of the figures CBS publishes separately
  (tables 83641NED and 84413NED). In 2022 the gap is up to 1.4%, because some municipalities did not report and CBS estimates them.
- **Two methods:** the headline is computed twice with different SQL and must agree.
- **Broken on purpose:** [`negative_control.sh`](scripts/negative_control.sh) duplicates rows, inserts an unknown code, drops staff costs and removes
  Amsterdam. A test fails each time, as it should.

## Limits

- "Budget" is the original budget, due at CBS by 14 November of the year before. Later council amendments are not in this data.
- The 5% threshold matters: the headline is 66% if any gap counts and 24% at 10%.
- Booking rules for care changed in 2023 and 2025, so six care groups are merged into one for the three-year test.
- 336 of 342 municipalities delivered both reports for 2025; the others are left out of the variance figures.
- The data shows where budgets miss, not why. Reports are unedited by CBS and may contain booking errors.

## Run it

```bash
pip install -r requirements.txt && python ingest/download_iv3.py && python ingest/download_reference.py   # about 25 minutes
python ingest/load.py && dbt build --profiles-dir .
python scripts/export_results.py
```

## Power BI report

[![First page of the Power BI report, one year after another; in 2025 costs ended 6.6% over budget](docs/powerbi-demo.gif)](docs/powerbi-1.png)

Open `powerbi/report/BudgetVsActual.pbix` in Power BI Desktop: the data is inside. To use the project version, open `powerbi/report/BudgetVsActual.pbip`, set the `DataFolder` parameter to your local `powerbi/data/` folder and refresh.
All pages: [year end](docs/powerbi-1.png), [cost types](docs/powerbi-2.png), [repeat misses](docs/powerbi-3.png). Model and measures: [`powerbi/`](powerbi/).

## Data and licence

Statistics Netherlands (CBS), *Gemeenten onbewerkte Iv3-data* 2021-2025 (45054NED, 45059NED, 45063NED, 45067NED, 45071NED), budgets
83641NED, accounts 84413NED, population 70072ned. Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), stated on data.overheid.nl
for the Iv3 tables and in the CBS copyright notice for StatLine. The raw data is not stored here. Code: MIT.

This is an independent portfolio project. It uses public data only and does not represent the data, systems or views of any employer or of CBS.
