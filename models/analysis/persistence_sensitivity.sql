-- Does the headline depend on where we draw the "on budget" line? Same question at four materiality thresholds.
with thresholds as (
    select unnest([0.0, 0.05, 0.10, 0.20]) as materiality
),

lines as (
    select
        t.materiality,
        h.side,
        h.municipality_code,
        h.comparable_area,
        sum(h.budget_eur) as budget_3y_eur,
        count(*) as years,
        bool_and(h.variance_eur > 0 and h.variance_eur >= t.materiality * abs(h.budget_eur)) as always_over,
        bool_and(h.variance_eur < 0 and -h.variance_eur >= t.materiality * abs(h.budget_eur)) as always_under
    from {{ ref('budget_line_history') }} as h
    cross join thresholds as t
    where h.year between {{ var('first_year') }} and {{ var('last_year') }}
    group by all
)

select
    materiality,
    side,
    sum(budget_3y_eur) filter (where always_over or always_under) / sum(budget_3y_eur) as share_persistent,
    sum(budget_3y_eur) filter (where always_over) / sum(budget_3y_eur) as share_persistently_over
from lines
where years = {{ var('last_year') }} - {{ var('first_year') }} + 1 and budget_3y_eur > 0
group by materiality, side
