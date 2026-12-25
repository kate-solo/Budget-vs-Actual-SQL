"""Write a small, committed sample (12 municipalities) so that CI can run every model without the full download."""
import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "sample"
OUT.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "bva.duckdb"), read_only=True)
con.execute("""create temp table pick as
    select municipality_code from stg_reporting_status where is_comparable
    group by 1 having count(*) = 5 order by hash(municipality_code) limit 12""")
con.execute(f"""copy (select * from raw.iv3_cells where municipality in (from pick)
    order by all) to '{OUT}/iv3_sample.parquet' (format parquet, compression zstd)""")
con.execute(f"copy (select * from raw.municipality where municipality_code in (from pick) order by all) to '{OUT}/municipality.csv'")
