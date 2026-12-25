-- External control: do our totals match the national figures CBS publishes separately, task by task?
-- Uses ALL reported figures (before dropping municipalities without a pair); CBS also imputes non-reporters.
with ours as (
    select c.year, c.report, t.cbs_group,
        sum(c.amount_eur) filter (where c.side = 'cost') / 1e6 as costs_eur_m,
        sum(c.amount_eur) filter (where c.side = 'income') / 1e6 as income_eur_m
    from {{ ref('stg_iv3_cells') }} as c
    inner join {{ ref('task_field') }} as t using (task_field)
    group by all
)

select
    o.year, o.report, o.cbs_group, g.task_group,
    o.costs_eur_m, p.costs_eur_m as published_costs_eur_m,
    o.income_eur_m, p.income_eur_m as published_income_eur_m,
    o.costs_eur_m - p.costs_eur_m as costs_gap_eur_m,
    o.income_eur_m - p.income_eur_m as income_gap_eur_m
from ours as o
inner join {{ source('raw', 'cbs_published_national') }} as p using (year, report, cbs_group)
inner join {{ ref('cbs_task_group') }} as g using (cbs_group)
