-- Fails if any municipality, year, task and cost type appears twice in the fact table.
select year, municipality_code, task_key, cost_type_key, is_reserve_or_result
from {{ ref('fact_budget_line') }}
group by all
having count(*) > 1
