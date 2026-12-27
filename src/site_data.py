"""Small files for the page: every company, and each comparison whose direction reverses when reports are mixed.
Run after census.py: .venv/Scripts/python src/site_data.py
Out: site/public/companies.json, site/src/examples/ibm.json and rtx.json, the two companies the page opens with"""
import json
import re

import duckdb
import pandas as pd

from census import MEASURES, ROOT, SQL
from store import company_name

UPPER = {"IBM", "USA", "US", "UPS", "AES", "AMC", "AON", "II", "III", "IV", "LLC", "LP", "PLC", "NV", "SA", "AG", "ADT", "HCA", "AIG", "EOG", "ITT", "IAC"}

# the data copy drops "&", and gives one report the name of a smaller company that signed it too
NAMES = {70858: "Bank of America Corp", 732717: "AT&T Inc", 200406: "Johnson & Johnson", 19617: "JPMorgan Chase & Co", 80424: "Procter & Gamble Co"}


def tidy(name: str) -> str:
    """APPLE HOSPITALITY REIT INC -> Apple Hospitality Reit Inc. Names already in mixed case stay as filed."""
    if name != name.upper():
        return name
    def word(w: str) -> str:
        bare = re.sub(r"[^A-Z]", "", w)
        keep = bare in UPPER or "&" in w or (not re.search("[AEIOUY]", bare) and bare not in ("CORP", "LTD", "MR", "ST"))
        return w if keep else w.capitalize()
    return " ".join(word(w) for w in name.split())


def reversals(row) -> dict | None:
    """The mixed pair and the one-report pair. The first reported numbers are used when both rules reverse."""
    rule = "first" if row.first_wrong_direction else "latest" if row.latest_wrong_direction else None
    if rule is None or row.fair_disagree:
        return None
    get = lambda part: getattr(row, f"{rule}_{part}")
    return {"measure": row.measure, "years": [str(row.prior_end)[:10], str(row.year_end)[:10]],
            "mixed": [get("prior"), get("now")], "mixedFrom": [get("prior_accn"), get("now_accn")],
            "mixedFiled": [get("prior_filed"), get("now_filed")],
            "same": [row.fair_prior, row.fair_now], "sameFrom": row.fair_accn, "sameFiled": row.fair_filed}


def main() -> None:
    db = duckdb.connect()
    annual = ROOT / "data/annual.parquet"
    if not annual.exists():  # reading the full copy takes minutes, so the yearly numbers are kept
        db.execute(SQL.strip().split(";", 1)[0], {"file": str(ROOT / "data/raw/Facts_UsGaap.parquet"), "items": list(MEASURES)})
        db.execute(f"COPY annual TO '{annual.as_posix()}'")
    else:
        db.execute(f"CREATE VIEW annual AS FROM read_parquet('{annual.as_posix()}')")
    db.execute("""CREATE TABLE versions AS SELECT company, item, year_end,
        arg_min(accn, (filed, accn)) AS first_accn, arg_max(accn, (filed, accn)) AS latest_accn FROM annual GROUP BY ALL""")
    db.register("saved", pd.read_parquet(ROOT / "data/pairs.parquet").drop(columns=["fair_growths"]))
    rows = db.execute("""
        WITH v AS (SELECT * FROM versions), f AS (SELECT DISTINCT accn, strftime(filed, '%Y-%m-%d') AS filed FROM annual)
        SELECT s.*, p.first_accn AS first_prior_accn, n.first_accn AS first_now_accn, p.latest_accn AS latest_prior_accn, n.latest_accn AS latest_now_accn,
               a.filed AS first_prior_filed, b.filed AS first_now_filed, c.filed AS latest_prior_filed, d.filed AS latest_now_filed, e.filed AS fair_filed
        FROM saved s
        JOIN v n ON n.company = s.company AND n.item = s.item AND n.year_end = s.year_end
        JOIN v p ON p.company = s.company AND p.item = s.item AND p.year_end = s.prior_end
        JOIN f a ON a.accn = p.first_accn JOIN f b ON b.accn = n.first_accn
        JOIN f c ON c.accn = p.latest_accn JOIN f d ON d.accn = n.latest_accn JOIN f e ON e.accn = s.fair_accn
        ORDER BY s.company, s.year_end DESC, s.measure""").df()
    # one report can be filed for two company ids, such as a parent and its lending unit. It is kept once
    rows = rows.drop_duplicates(["fair_accn", "measure", "year_end", "fair_now", "fair_prior"])
    companies: dict[str, dict] = {}
    for row in rows.itertuples():  # newest year first within each company
        c = companies.setdefault(row.company, {"id": int(row.company[3:13]), "name": NAMES.get(int(row.company[3:13])) or tidy(company_name(row.company)), "size": 0.0, "checked": 0, "reversed": []})
        if row.measure == "revenue" and not c["size"]:
            c["size"] = row.fair_now
        c["checked"] += not row.fair_disagree
        if found := reversals(row):
            c["reversed"].append(found)
    out = sorted(companies.values(), key=lambda c: -c.pop("size"))
    public = ROOT / "site/public"
    public.mkdir(parents=True, exist_ok=True)
    (public / "companies.json").write_text(json.dumps(out, separators=(",", ":")))
    (ROOT / "site/src/examples").mkdir(parents=True, exist_ok=True)
    for file, number in (("ibm", 51143), ("rtx", 101829)):
        one = next(c for c in out if c["id"] == number)
        (ROOT / f"site/src/examples/{file}.json").write_text(json.dumps(one, indent=1))
    print(len(rows), "comparisons,", len(out), "companies,", sum(len(c["reversed"]) for c in out), "reversed by at least one rule")


if __name__ == "__main__":
    main()
