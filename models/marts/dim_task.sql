-- One row per CBS task group: what the money is for.
select
    cbs_group as task_key,
    task_group,
    policy_area,
    comparable_area,
    cbs_group in ('A041556', 'A041557') as is_reserve_or_result
from {{ ref('cbs_task_group') }}
