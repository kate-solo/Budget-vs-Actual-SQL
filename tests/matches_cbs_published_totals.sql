-- External control. Fails if our national total is more than 1.5% away from the figure CBS publishes separately.
-- Switched off for the small CI sample, which holds only a few municipalities.
{{ config(enabled=not var('sample', false)) }}
select
    year,
    report,
    sum(costs_eur_m) as costs_eur_m,
    sum(published_costs_eur_m) as published_eur_m
from {{ ref('check_published_totals') }}
group by year, report
having abs(sum(costs_eur_m) / sum(published_costs_eur_m) - 1) > 0.015
