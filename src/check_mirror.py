"""Does the downloaded copy agree with the SEC sample in reference/? Out: results/mirror_check.json"""
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
db = duckdb.connect()
db.execute("CREATE TABLE ref AS SELECT DISTINCT measure, start::DATE s, \"end\"::DATE e, value::DECIMAL(38,9) v, form, filed::DATE f, accession a FROM read_csv(?, all_varchar=true)",
           [str(ROOT / "reference/sec_sample.csv")])
db.execute("""CREATE TABLE copy AS SELECT item, start::DATE s, "end"::DATE e, val_dec v, form, filed::DATE f, accn a, source_folder
              FROM read_parquet(?) WHERE accn IN (SELECT a FROM ref) AND item IN (SELECT measure FROM ref) AND unit_type='USD'""",
           [str(ROOT / "data/raw/Facts_UsGaap.parquet")])
q = lambda sql: db.sql(sql).fetchall()
join = "ref r LEFT JOIN copy c ON r.a=c.a AND r.measure=c.item AND r.s=c.s AND r.e=c.e"
out = {
    "sample rows": q("SELECT count(*) FROM ref")[0][0],
    "found with same value and filing date": q(f"SELECT count(*) FROM {join} WHERE c.v=r.v AND c.f=r.f")[0][0],
    "found with another value": q(f"SELECT count(*) FROM {join} WHERE c.v<>r.v")[0][0],
    "not found": q(f"SELECT count(*) FROM {join} WHERE c.a IS NULL")[0][0],
    "not found, filed after 2026-09-30": q(f"SELECT count(*) FROM {join} WHERE c.a IS NULL AND r.f>'2026-09-30'")[0][0],
    "newest filing in the whole copy": str(q(f"SELECT max(filed) FROM read_parquet('{(ROOT / 'data/raw/Facts_UsGaap.parquet').as_posix()}')")[0][0]),
}
(ROOT / "results/mirror_check.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
