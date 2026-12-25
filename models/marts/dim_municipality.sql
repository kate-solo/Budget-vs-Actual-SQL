-- One row per municipality, with its latest name and population size class.
with latest as (
    select m.municipality_code, m.municipality, p.population
    from {{ source('raw', 'municipality') }} as m
    left join {{ source('raw', 'population') }} as p using (year, municipality_code)
    qualify row_number() over (partition by m.municipality_code order by m.year desc) = 1
)

select
    municipality_code,
    municipality,
    population as latest_population,
    case
        when population is null then 'Unknown'
        when population < 25000 then '1. Under 25,000'
        when population < 50000 then '2. 25,000 - 50,000'
        when population < 100000 then '3. 50,000 - 100,000'
        else '4. 100,000 and over'
    end as size_class
from latest
