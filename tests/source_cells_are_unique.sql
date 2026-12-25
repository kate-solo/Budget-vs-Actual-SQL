-- Fails if a source cell was loaded twice (duplicated rows would silently double the money).
select year, municipality, task_field, category, report_type
from {{ source('raw', 'iv3_cells') }}
group by all
having count(*) > 1
