-- Which municipalities delivered both a budget and a year-end account, so that a comparison is possible at all?
select
    year,
    municipality_code,
    bool_or(report = 'budget') as has_budget,
    bool_or(report = 'actual') as has_actual,
    has_budget and has_actual as is_comparable
from {{ ref('stg_iv3_cells') }}
group by year, municipality_code
