-- One row per budget year.
select distinct
    year,
    make_date(year, 1, 1) as year_start_date,
    make_date(year, 12, 31) as year_end_date
from {{ source('raw', 'iv3_cells') }}
