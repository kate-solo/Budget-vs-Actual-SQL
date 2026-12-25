"""Load downloaded files into DuckDB as raw tables. No business logic here; everything after this is SQL."""
import json
import os
import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
SAMPLE = os.environ.get("BVA_SAMPLE")  # CI uses the small committed sample instead of the full download
RAW = ROOT / "data" / ("sample" if SAMPLE else "raw")
DB = ROOT / os.environ.get("BVA_DB", "data/bva.duckdb")

con = duckdb.connect(str(DB))
con.execute("set memory_limit='1500MB'")
con.execute("create schema if not exists raw")
con.execute(f"create or replace table raw.iv3_cells as select * from '{RAW}/iv3_*.parquet'")
if SAMPLE:
    con.execute(f"create or replace table raw.municipality as select * from '{RAW}/municipality.csv'")
else:
    names = [(int(p.stem[-4:]), d["Key"].strip(), d["Title"].strip())
             for p in sorted(RAW.glob("dims_*.json")) for d in json.loads(p.read_text())["Gemeenten"]]
    con.execute("create or replace table raw.municipality (year integer, municipality_code varchar, municipality varchar)")
    con.executemany("insert into raw.municipality values (?, ?, ?)", names)
for t in ("cbs_published_national", "population"):
    con.execute(f"create or replace table raw.{t} as select * from '{ROOT}/data/reference/{t}.csv'")
print(con.sql("select year, count(*) cells, count(distinct municipality) municipalities from raw.iv3_cells group by 1 order by 1"))
