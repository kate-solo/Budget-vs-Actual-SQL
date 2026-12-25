-- What kind of cost drives the overspend? Share of each cost type in the total variance of the year.
select
    f.year,
    f.side,
    k.cost_type,
    sum(f.budget_eur) as budget_eur,
    sum(f.actual_eur) as actual_eur,
    sum(f.variance_eur) as variance_eur,
    sum(f.variance_eur) / nullif(sum(f.budget_eur), 0) as variance_pct,
    sum(f.variance_eur) / sum(sum(f.variance_eur)) over (partition by f.year, f.side) as share_of_total_variance
from {{ ref('fact_budget_line') }} as f
inner join {{ ref('dim_cost_type') }} as k using (cost_type_key)
where not f.is_reserve_or_result
group by f.year, f.side, k.cost_type
