-- The headline is computed twice with different SQL (window functions vs. all-years aggregation). Fails if they differ.
select h.side, h.share_persistent, s.share_persistent as share_second_method
from {{ ref('persistent_variance') }} as h
inner join {{ ref('persistence_sensitivity') }} as s
    on s.side = h.side and s.materiality = {{ var('materiality') }}
where h.window_end = {{ var('last_year') }} and abs(h.share_persistent - s.share_persistent) > 1e-9
