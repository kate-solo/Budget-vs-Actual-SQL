"""Export results, draw the chart and fill the README. Every number in the README comes from results/headline.json."""
import json
import pathlib
import re

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results"
RES.mkdir(exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "bva.duckdb"), read_only=True)


def one(sql: str) -> dict:
    cur = con.execute(sql)
    row = cur.fetchone()
    return dict(zip([d[0] for d in cur.description], row))


head = one("""
select
    p.share_persistent, p.share_persistently_over, p.share_persistently_under, p.share_expected_by_chance,
    p.budget_lines, p.budget_3y_eur / 1e9 as budget_3y_eur_bn, p.persistent_budget_3y_eur / 1e9 as persistent_eur_bn
from persistent_variance as p where side = 'cost' and window_end = 2025""")
head |= one("""
select
    max(share_persistent) filter (where materiality = 0)    as share_at_0pct,
    max(share_persistent) filter (where materiality = 0.10) as share_at_10pct
from persistence_sensitivity where side = 'cost'""")
head |= one("""
select
    max(variance_operating_eur) filter (where year = 2025) / 1e9 as cost_overrun_2025_bn,
    max(variance_operating_pct) filter (where year = 2025) as cost_overrun_2025_pct,
    min(variance_operating_pct) filter (where year >= 2023) as cost_overrun_min_pct,
    max(variance_operating_pct) filter (where year >= 2023) as cost_overrun_max_pct,
    max(variance_incl_reserves_eur) filter (where year = 2025) / 1e9 as cost_overrun_2025_with_reserves_bn
from reserve_effect where side = 'cost'""")
head |= one("""
select
    max(budget_eur) filter (where year = 2025) / 1e9 as hired_budget_2025_bn,
    max(actual_eur) filter (where year = 2025) / 1e9 as hired_actual_2025_bn,
    min(actual_eur / budget_eur) as hired_ratio_min, max(actual_eur / budget_eur) as hired_ratio_max,
    max(share_of_total_variance) filter (where year = 2025) as hired_share_of_overrun_2025
from variance_by_cost_type where side = 'cost' and cost_type = 'Hired staff' and year >= 2023""")
head |= one("""
select
    sum(budget_eur) / 1e9 as staff_budget_2025_bn, sum(variance_eur) / 1e9 as staff_overrun_2025_bn,
    sum(variance_eur) / sum(budget_eur) as staff_overrun_2025_pct
from variance_by_cost_type where side = 'cost' and cost_type in ('Hired staff', 'Own staff') and year = 2025""")
head |= one("""
select
    max(share_persistent) filter (where comparable_area = 'Social support and youth care') as care_share,
    max(share_persistent) filter (where comparable_area = 'Income support') as income_support_share,
    max(share_persistent) filter (where comparable_area = 'Waste') as waste_share,
    max(share_persistent) filter (where comparable_area = 'Sewerage') as sewerage_share
from persistent_by_task where side = 'cost'""")
head |= one("""
select
    max(variance_eur) filter (where side = 'cost') / 1e9 as community_cost_overrun_2025_bn,
    max(variance_eur) filter (where side = 'income') / 1e9 as community_extra_income_2025_bn
from variance_by_task where task_group = 'Community services and access' and year = 2025""")
head |= one("""
select
    max(error_reduction) filter (where line_group like 'missed%') as backtest_reduction_repeat,
    max(error_reduction) filter (where line_group like 'no%') as backtest_change_other
from correction_backtest""")
head |= one("""
with t as (select year, report, abs(sum(costs_eur_m) / sum(published_costs_eur_m) - 1) as gap
           from check_published_totals group by all)
select max(gap) filter (where year >= 2023) as published_gap_max_2023_25, max(gap) as published_gap_max_all from t""")
head |= one("select count(*) as municipalities_2025, count(*) filter (is_comparable) as comparable_2025 from stg_reporting_status where year = 2025")
(RES / "headline.json").write_text(json.dumps(head, indent=2) + "\n")

for t, order in {"variance_by_task": "year, side, rank_in_year", "variance_by_cost_type": "year, side, variance_eur desc",
                 "reserve_effect": "year, side", "persistent_variance": "window_end, side", "persistence_sensitivity": "side, materiality",
                 "persistent_by_task": "side, budget_3y_eur desc", "correction_backtest": "line_group"}.items():
    con.execute(f"copy (from {t} order by {order}) to '{RES / t}.csv'")

# --- chart: the 12 largest spending areas -------------------------------------------------------------------------
rows = con.execute("""
    select * from (select comparable_area, share_persistently_over, share_persistent - share_persistently_over as share_under
                   from persistent_by_task where side = 'cost' order by budget_3y_eur desc limit 12)
    order by share_persistently_over + share_under desc""").fetchall()
W, LEFT, TOP, ROW, BAR, PLOT = 860, 250, 104, 32, 18, 520
OVER, UNDER, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
XMAX = 0.7
H = TOP + ROW * len(rows) + 50
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
     f'aria-label="Share of budget that missed in the same direction three years in a row, by task" '
     f'font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#ffffff"/>',
     f'<text x="20" y="32" font-size="18" font-weight="600" fill="{INK}">Care and income support overshoot year after year; waste does not</text>',
     f'<text x="20" y="54" font-size="13" fill="{MUTED}">Share of 2023-2025 spending budget on lines that missed by 5% or more in the same direction all three years</text>',
     f'<rect x="20" y="70" width="12" height="12" rx="2" fill="{OVER}"/><text x="38" y="80" font-size="12" fill="{INK}">always over budget</text>',
     f'<rect x="170" y="70" width="12" height="12" rx="2" fill="{UNDER}"/><text x="188" y="80" font-size="12" fill="{INK}">always under budget</text>']
for i in range(0, 8):
    x = LEFT + PLOT * i * 0.1 / XMAX
    s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{TOP - 6}" y2="{H - 40}" stroke="{GRID}"/>'
             f'<text x="{x:.1f}" y="{H - 24}" font-size="11" fill="{MUTED}" text-anchor="middle">{i * 10}%</text>')
for i, (area, over, under) in enumerate(rows):
    y = TOP + ROW * i
    wo, wu = PLOT * over / XMAX, PLOT * under / XMAX
    s.append(f'<text x="{LEFT - 10}" y="{y + 14}" font-size="12.5" fill="{INK}" text-anchor="end">{area}</text>')
    s.append(f'<rect x="{LEFT}" y="{y}" width="{wo:.1f}" height="{BAR}" fill="{OVER}"/>')
    if wu > 3:
        s.append(f'<rect x="{LEFT + wo + 2:.1f}" y="{y}" width="{wu - 2:.1f}" height="{BAR}" fill="{UNDER}"/>')
    s.append(f'<text x="{LEFT + wo + wu + 7:.1f}" y="{y + 14}" font-size="12" fill="{INK}">{over + under:.0%}</text>')
s.append(f'<text x="20" y="{H - 6}" font-size="11" fill="{MUTED}">Twelve largest spending areas. Source: CBS Iv3 municipal data, own calculation.</text></svg>')
(ROOT / "docs" / "persistent_by_task.svg").write_text("\n".join(s).replace("&", "&amp;") + "\n")

# --- README -------------------------------------------------------------------------------------------------------
template = (ROOT / "docs" / "README.template.md").read_text()


def fill(m: re.Match) -> str:
    key, fmt = m.group(1), m.group(2)
    return format(head[key], fmt)


(ROOT / "README.md").write_text(re.sub(r"\{\{(\w+)\|([^}]+)\}\}", fill, template))
print(json.dumps(head, indent=1))
