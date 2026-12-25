"""Download municipal budgets and year-end accounts (Iv3) from Statistics Netherlands (CBS).

The source tables are full cross-products of ~23 million mostly empty cells per year. We only ask for
income-statement task fields and two report types (budget X000, year-end account X005), in requests of
fewer than 10,000 cells, and keep cells that are non-zero or missing. No calculation happens here.
"""
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import duckdb

TABLES = {2021: "45054NED", 2022: "45059NED", 2023: "45063NED", 2024: "45067NED", 2025: "45071NED"}
FEED = "https://dataderden.cbs.nl/ODataFeed/odata"
RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
CHUNK = 14  # task fields x 352 municipalities x 2 report types stays below 10,000


def get(url: str) -> dict:
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # network boundary: retry with back-off, then fail loudly
            if attempt == 5:
                raise
            print(f"retry {attempt + 1}: {e}", file=sys.stderr)
            time.sleep(5 * 2**attempt)


def dimension(table: str, name: str) -> list[dict]:
    return get(f"{FEED}/{table}/{name}?$format=json")["value"]


def cells(table: str, year: int, fields: list[str], category: str) -> tuple[int, list[tuple]]:
    ors = " or ".join(f"TaakveldBalanspost eq '{f}'" for f in fields)
    flt = (f"({ors}) and Categorie eq '{category}' and "
           f"(Verslagsoort eq '{year}X000' or Verslagsoort eq '{year}X005')")
    q = urllib.parse.urlencode({"$format": "json", "$filter": flt}, quote_via=urllib.parse.quote)
    page = get(f"{FEED}/{table}/TypedDataSet?{q}")
    assert "odata.nextLink" not in page, "response was cut off; lower CHUNK"
    rows = page["value"]
    keep = [(year, r["TaakveldBalanspost"].strip(), r["Categorie"].strip(), r["Gemeenten"].strip(),
             r["Verslagsoort"].strip(), r["k_1ePlaatsing_1"], r["k_2ePlaatsing_2"])
            for r in rows if r["k_1ePlaatsing_1"] != 0 or r["k_2ePlaatsing_2"] != 0]
    return len(rows), keep


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    for year, table in TABLES.items():
        out = RAW / f"iv3_{year}.parquet"
        if out.exists():
            continue
        dims = {d: dimension(table, d) for d in ("TaakveldBalanspost", "Categorie", "Gemeenten")}
        (RAW / f"dims_{year}.json").write_text(json.dumps(dims, ensure_ascii=False))
        fields = [d["Key"] for d in dims["TaakveldBalanspost"] if d["Key"][0].isdigit()]
        cats = [d["Key"] for d in dims["Categorie"] if d["Key"][0] in "LB"]
        jobs = [(table, year, fields[i:i + CHUNK], c) for c in cats for i in range(0, len(fields), CHUNK)]
        with ThreadPoolExecutor(3) as pool:
            parts = list(pool.map(lambda j: cells(*j), jobs))
        seen = sum(n for n, _ in parts)
        expected = len(fields) * len(cats) * len(dims["Gemeenten"]) * 2
        assert seen == expected, f"{year}: got {seen} cells, expected {expected}"
        tmp = RAW / f"iv3_{year}.jsonl"
        keys = ("year", "task_field", "category", "municipality", "report_type", "placement_1", "placement_2")
        with tmp.open("w") as f:
            for _, rows in parts:
                f.writelines(json.dumps(dict(zip(keys, r))) + "\n" for r in rows)
        con.execute(f"copy (select * from read_json('{tmp}', columns={{year:'INTEGER', task_field:'VARCHAR', "
                    f"category:'VARCHAR', municipality:'VARCHAR', report_type:'VARCHAR', placement_1:'DOUBLE', "
                    f"placement_2:'DOUBLE'}})) to '{out}' (format parquet, compression zstd)")
        tmp.unlink()
        print(f"{year}: {seen:,} cells read, {sum(len(r) for _, r in parts):,} kept", flush=True)


if __name__ == "__main__":
    main()
