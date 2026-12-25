-- Where do budget and actual part ways? Variance per task and year, in euros, percent and per resident.
with task_totals as (
    select
        f.year,
        f.side,
        t.policy_area,
        t.task_group,
        sum(f.budget_eur) as budget_eur,
        sum(f.actual_eur) as actual_eur,
        sum(f.variance_eur) as variance_eur
    from {{ ref('fact_budget_line') }} as f
    inner join {{ ref('dim_task') }} as t using (task_key)
    where not f.is_reserve_or_result
    group by all
),

residents as (
    select year, sum(population) as population from {{ ref('fact_population') }} group by year
)

select
    tt.*,
    tt.variance_eur / nullif(tt.budget_eur, 0) as variance_pct,
    tt.variance_eur / r.population as variance_eur_per_resident,
    rank() over (partition by tt.year, tt.side order by abs(tt.variance_eur) desc) as rank_in_year
from task_totals as tt
inner join residents as r using (year)
