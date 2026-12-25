-- Population per municipality and year, for per-resident figures.
select p.year, p.municipality_code, p.population
from {{ source('raw', 'population') }} as p
inner join {{ ref('stg_reporting_status') }} as s
    on s.year = p.year and s.municipality_code = p.municipality_code and s.is_comparable
