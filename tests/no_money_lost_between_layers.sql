-- Fails if the fact table does not hold exactly the euros of the cleaned source for comparable municipalities.
with source_total as (
    select c.year,
        sum(c.amount_eur) filter (where c.report = 'budget') as budget_eur,
        sum(c.amount_eur) filter (where c.report = 'actual') as actual_eur
    from {{ ref('stg_iv3_cells') }} as c
    inner join {{ ref('stg_reporting_status') }} as s using (year, municipality_code)
    where s.is_comparable
    group by c.year
),

fact_total as (
    select year, sum(budget_eur) as budget_eur, sum(actual_eur) as actual_eur
    from {{ ref('fact_budget_line') }}
    group by year
)

select *
from source_total as s
full join fact_total as f using (year)
where abs(coalesce(s.budget_eur, 0) - coalesce(f.budget_eur, 0)) > 1
   or abs(coalesce(s.actual_eur, 0) - coalesce(f.actual_eur, 0)) > 1
