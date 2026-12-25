-- Which tasks carry the repeating misses? Persistent share per task area for the latest three years.
select
    comparable_area,
    side,
    count(distinct municipality_code) filter (where is_third_year_in_a_row and direction = 1) as municipalities_over,
    count(distinct municipality_code) filter (where is_third_year_in_a_row and direction = -1) as municipalities_under,
    count(distinct municipality_code) as municipalities,
    sum(budget_3y_eur) as budget_3y_eur,
    coalesce(sum(budget_3y_eur) filter (where is_third_year_in_a_row), 0) / sum(budget_3y_eur) as share_persistent,
    coalesce(sum(budget_3y_eur) filter (where is_third_year_in_a_row and direction = 1), 0) / sum(budget_3y_eur) as share_persistently_over
from {{ ref('budget_line_history') }}
where year = {{ var('last_year') }} and years_in_window = 3 and budget_3y_eur > 0
group by all
