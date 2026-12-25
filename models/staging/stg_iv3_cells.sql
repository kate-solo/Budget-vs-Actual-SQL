-- Which figure did each municipality report for each task, cost category and report (budget or year-end account)?
-- CBS publishes twice: the second placement contains corrections, so it wins when present.
select
    year,
    municipality as municipality_code,
    task_field,
    category,
    case left(category, 1) when 'L' then 'cost' else 'income' end as side,
    case right(report_type, 4) when 'X000' then 'budget' else 'actual' end as report,
    coalesce(placement_2, placement_1) * 1000 as amount_eur
from {{ source('raw', 'iv3_cells') }}
where coalesce(placement_2, placement_1) is not null   -- null = the municipality did not report
