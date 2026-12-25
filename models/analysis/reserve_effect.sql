-- How much would the variance be inflated if reserve transfers and the year result were left in?
select
    year,
    side,
    sum(variance_eur) as variance_incl_reserves_eur,
    sum(variance_eur) filter (where not is_reserve_or_result) as variance_operating_eur,
    variance_incl_reserves_eur - variance_operating_eur as inflation_eur,
    sum(variance_eur) / sum(budget_eur) as variance_incl_reserves_pct,
    variance_operating_eur / sum(budget_eur) filter (where not is_reserve_or_result) as variance_operating_pct
from {{ ref('fact_budget_line') }}
group by year, side
