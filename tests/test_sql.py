"""Runs the counting query on a small made table with known answers."""
import sys
from pathlib import Path

import duckdb
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from census import SQL


def test_same_filing_first_and_latest(tmp_path):
    def fact(accn, filed, year, value, item="Revenues"):
        return {"source_folder": "IBM", "item": item, "accn": accn, "filed": filed, "start": f"{year}-01-01", "end": f"{year}-12-31",
                "val_dec": value, "unit_type": "USD", "form": "10-K"}
    small = "RevenueFromContractWithCustomerExcludingAssessedTax"
    rows = [fact("A", "2021-02-23", 2020, 73620), fact("B", "2022-02-22", 2020, 55179), fact("B", "2022-02-22", 2021, 57350),
            fact("B", "2022-02-22", 2020, 10, small), fact("B", "2022-02-22", 2021, 20, small)]
    file = tmp_path / "facts.parquet"
    pd.DataFrame(rows).to_parquet(file)
    db = duckdb.connect()
    first, rest = SQL.strip().split(";", 1)
    db.execute(first, {"file": str(file), "items": ["Revenues", small]})
    db.execute(rest)
    pairs = db.sql("SELECT * FROM pairs").df().set_index("item")
    ibm = pairs.loc["Revenues"]
    assert (ibm.fair_now, ibm.fair_prior, ibm.first_prior, ibm.latest_prior) == (57350, 55179, 73620, 55179)
    assert ibm.first_mixes and not ibm.latest_mixes and not ibm.part_of_revenue
    assert pairs.loc[small].part_of_revenue
