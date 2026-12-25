-- Did the same budget line miss in the same direction every year?
-- A budget line = municipality x comparable task area x cost or income. Direction needs a gap of at least the
-- materiality threshold; smaller gaps count as "on budget".
with yearly as (
    select
        f.municipality_code,
        t.comparable_area,
        f.side,
        f.year,
        sum(f.budget_eur) as budget_eur,
        sum(f.actual_eur) as actual_eur
    from {{ ref('fact_budget_line') }} as f
    inner join {{ ref('dim_task') }} as t using (task_key)
    where not f.is_reserve_or_result
    group by all
),

directed as (
    select
        *,
        actual_eur - budget_eur as variance_eur,
        case
            when abs(actual_eur - budget_eur) < {{ var('materiality') }} * abs(budget_eur) then 0
            else sign(actual_eur - budget_eur)
        end::integer as direction
    from yearly
)

select
    *,
    -- streak: this year and the two years before it all point the same way
    direction <> 0
    and direction = lag(direction, 1) over w and year - 1 = lag(year, 1) over w
    and direction = lag(direction, 2) over w and year - 2 = lag(year, 2) over w as is_third_year_in_a_row,
    sum(budget_eur) over (w range between 2 preceding and current row) as budget_3y_eur,
    count(*) over (w range between 2 preceding and current row) as years_in_window
from directed
window w as (partition by municipality_code, comparable_area, side order by year)
