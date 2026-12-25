-- Dutch municipal reports must balance: costs = income once reserves and the year result are included.
-- Fails if more than 0.5% of the national total is out of balance in any year or report.
select
    year,
    report,
    sum(amount_eur) filter (where side = 'cost') as costs_eur,
    sum(amount_eur) filter (where side = 'income') as income_eur
from {{ ref('stg_iv3_cells') }}
group by year, report
having abs(costs_eur - income_eur) > 0.005 * costs_eur
