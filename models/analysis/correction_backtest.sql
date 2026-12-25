-- Would the lesson of earlier years have made the budget better? Scale each cost budget of the final year with the line's
-- own actual-to-budget ratio in earlier years. Budget N is written in autumn N-1, when the N-1 account does not exist yet,
-- so only years N-2 and N-3 are used: nothing from the future leaks in. The correction is capped at +/-20%.
with target as (
    select municipality_code, comparable_area, budget_eur, actual_eur
    from {{ ref('budget_line_history') }}
    where side = 'cost' and year = {{ var('last_year') }} and budget_eur > 0
),

past as (
    select
        municipality_code,
        comparable_area,
        least(1.2, greatest(0.8, sum(actual_eur) / sum(budget_eur))) as correction,
        count(distinct direction) = 1 and min(direction) <> 0 as missed_same_way_twice
    from {{ ref('budget_line_history') }}
    where side = 'cost' and year in ({{ var('last_year') }} - 2, {{ var('last_year') }} - 3)
    group by all
    having count(*) = 2 and sum(budget_eur) > 0
)

select
    case when p.missed_same_way_twice then 'missed the same way in both earlier years' else 'no repeat miss' end as line_group,
    count(*) as budget_lines,
    sum(t.budget_eur) as budget_eur,
    sum(t.actual_eur) as actual_eur,
    sum(t.budget_eur * p.correction) as corrected_budget_eur,
    sum(abs(t.actual_eur - t.budget_eur)) as abs_error_budget_eur,
    sum(abs(t.actual_eur - t.budget_eur * p.correction)) as abs_error_corrected_eur,
    1 - sum(abs(t.actual_eur - t.budget_eur * p.correction)) / sum(abs(t.actual_eur - t.budget_eur)) as error_reduction
from target as t
inner join past as p using (municipality_code, comparable_area)
group by all
