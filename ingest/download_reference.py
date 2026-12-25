"""Download the figures CBS itself publishes, used as an independent control, plus population per municipality.

83641NED = published budgets, 84413NED = published accounts (national, EUR million), 70072ned = population at 1 January.
"""
import csv
import json
import pathlib
import urllib.parse
import urllib.request

API = "https://opendata.cbs.nl/ODataApi/odata"
OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "reference"
YEARS = range(2021, 2026)


def rows(table: str, flt: str, select: str) -> list[dict]:
    q = urllib.parse.urlencode({"$filter": flt, "$select": select}, quote_via=urllib.parse.quote)
    with urllib.request.urlopen(f"{API}/{table}/TypedDataSet?{q}", timeout=120) as r:
        return json.load(r)["value"]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "cbs_published_national.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "report", "cbs_group", "income_eur_m", "costs_eur_m"])
        for report, table in (("budget", "83641NED"), ("actual", "84413NED")):
            for y in YEARS:
                data = rows(table, f"Regiokenmerken eq 'NL01   ' and Perioden eq '{y}JJ00'",
                            "GemeentelijkeTaakvelden,Baten_1,Lasten_2")
                assert data, (table, y)
                w.writerows([y, report, r["GemeentelijkeTaakvelden"].strip(), r["Baten_1"], r["Lasten_2"]] for r in data)
    with (OUT / "population.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "municipality_code", "population"])
        for y in YEARS:
            data = rows("70072ned", f"Perioden eq '{y}JJ00' and startswith(RegioS,'GM')", "RegioS,TotaleBevolking_1")
            w.writerows([y, r["RegioS"].strip(), int(r["TotaleBevolking_1"])] for r in data if r["TotaleBevolking_1"])


if __name__ == "__main__":
    main()
