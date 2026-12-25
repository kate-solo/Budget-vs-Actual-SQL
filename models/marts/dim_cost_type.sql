-- One row per side and economic type: what kind of cost or income it is.
select distinct
    case left(category_prefix, 1) when 'L' then 'cost' else 'income' end as side,
    cost_type,
    is_reserve_transfer,
    side || ' | ' || cost_type as cost_type_key
from {{ ref('cost_type') }}
