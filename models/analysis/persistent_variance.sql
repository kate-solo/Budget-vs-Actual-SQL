-- The headline: what share of budgeted money sat on lines that missed in the same direction three years in a row,
-- and how much of that would happen by coincidence if each year were independent of the others?
with complete_lines as (       -- lines present in all three years of the window
    select year as window_end, side, municipality_code, comparable_area, is_third_year_in_a_row, direction, budget_3y_eur
    from {{ ref('budget_line_history') }}
    where years_in_window = 3 and budget_3y_eur > 0
),

observed as (
    select
        window_end,
        side,
        count(*) as budget_lines,
        sum(budget_3y_eur) as budget_3y_eur,
        sum(budget_3y_eur) filter (where is_third_year_in_a_row) as persistent_budget_3y_eur,
        sum(budget_3y_eur) filter (where is_third_year_in_a_row and direction = 1) as persistently_over_eur,
        sum(budget_3y_eur) filter (where is_third_year_in_a_row and direction = -1) as persistently_under_eur
    from complete_lines
    group by all
),

yearly_odds as (               -- budget-weighted share of money over / under in each single year
    select
        c.window_end,
        c.side,
        h.year,
        sum(c.budget_3y_eur) filter (where h.direction = 1) / sum(c.budget_3y_eur) as p_over,
        sum(c.budget_3y_eur) filter (where h.direction = -1) / sum(c.budget_3y_eur) as p_under
    from complete_lines as c
    inner join {{ ref('budget_line_history') }} as h
        on h.municipality_code = c.municipality_code and h.comparable_area = c.comparable_area
        and h.side = c.side and h.year between c.window_end - 2 and c.window_end
    group by all
),

coincidence as (
    select window_end, side, product(p_over) + product(p_under) as share_expected_by_chance
    from yearly_odds
    group by all
)

select
    o.*,
    o.persistent_budget_3y_eur / o.budget_3y_eur as share_persistent,
    o.persistently_over_eur / o.budget_3y_eur as share_persistently_over,
    o.persistently_under_eur / o.budget_3y_eur as share_persistently_under,
    c.share_expected_by_chance
from observed as o
inner join coincidence as c using (window_end, side)
