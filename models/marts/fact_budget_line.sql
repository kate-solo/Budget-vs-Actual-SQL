-- For every municipality, task and cost type: what was budgeted, what was booked, and is the gap good or bad news?
-- Only municipalities that delivered BOTH reports are kept; a missing account must not look like a 100% underspend.
with lines as (
    select
        c.year,
        c.municipality_code,
        t.cbs_group as task_key,
        c.side || ' | ' || k.cost_type as cost_type_key,
        c.side,
        t.cbs_group in ('A041556', 'A041557') or k.is_reserve_transfer as is_reserve_or_result,
        coalesce(sum(c.amount_eur) filter (where c.report = 'budget'), 0) as budget_eur,
        coalesce(sum(c.amount_eur) filter (where c.report = 'actual'), 0) as actual_eur
    from {{ ref('stg_iv3_cells') }} as c
    inner join {{ ref('stg_reporting_status') }} as s
        on s.year = c.year and s.municipality_code = c.municipality_code and s.is_comparable
    left join {{ ref('task_field') }} as t on t.task_field = c.task_field
    left join {{ ref('cost_type') }} as k on k.category_prefix = left(c.category, 4)
    group by all
)

select
    *,
    actual_eur - budget_eur as variance_eur,
    -- favourable = the result improves: less spent, or more received
    case side when 'cost' then budget_eur - actual_eur else actual_eur - budget_eur end as result_effect_eur
from lines
