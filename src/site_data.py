"""Small files for the page: every company, and each comparison whose direction reverses when reports are mixed.
Run after census.py: .venv/Scripts/python src/site_data.py
Out: site/public/companies.json, site/public/growth/ with the yearly sales growth of each company, site/src/examples/ibm.json, dollar-tree.json and pfizer.json, the examples on the page"""
import json
import re

import duckdb
import pandas as pd

from census import MEASURES, ROOT, SQL
from census_unique import far_apart, one_report_once, sign_mistake
from store import company_name

UPPER = {"IBM", "USA", "US", "UPS", "AES", "AMC", "AON", "II", "III", "IV", "LLC", "LP", "PLC", "NV", "SA", "AG", "ADT", "HCA", "AIG", "EOG", "ITT", "IAC"}

# the data copy drops "&", and gives one report the name of a smaller company that signed it too
NAMES = {70858: "Bank of America Corp", 732717: "AT&T Inc", 200406: "Johnson & Johnson", 19617: "JPMorgan Chase & Co", 80424: "Procter & Gamble Co", 21344: "Coca-Cola Co", 1283699: "T-Mobile US Inc"}


def tidy(name: str) -> str:
    """APPLE HOSPITALITY REIT INC -> Apple Hospitality Reit Inc, McDONALD S CORPORATION -> McDonald's Corporation."""
    shout = name == name.upper()
    def word(w: str) -> str:
        bare = re.sub(r"[^A-Z]", "", w)
        if re.fullmatch("Mc[A-Z]+", w):
            return "Mc" + w[2:].capitalize()
        if not shout:  # long words in capitals are not short brand names such as WESCO
            return w.capitalize() if re.fullmatch("[A-Z]{7,}", w) else w
        keep = bare in UPPER or "&" in w or (not re.search("[AEIOUY]", bare) and bare not in ("CORP", "LTD", "MR", "ST"))
        return w if keep else w.capitalize()
    joined = " ".join(word(w) for w in name.split())
    joined = re.sub(r"(?<=[A-Za-z]{2}) [Ss]\b(?! A\b)", "'s", joined)  # the data copy turns the apostrophe into a space
    return re.sub(r" [Cc]om (?=Inc|LLC|Group|Holdings)", ".com ", joined)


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


FILES = 64  # the growth of all companies is split, so that a visitor loads one small file


def yearly_growth(rows: pd.DataFrame) -> dict[int, list]:
    """For each company, newest first: year end, growth of sales in percent from one report, that report.
    Growth is left empty when two reports disagree on the direction."""
    sales = rows[(rows.measure == "revenue") & (rows.fair_prior > 0)]
    sales = sales.sort_values("fair_now", ascending=False).drop_duplicates(["company", "year_end"])  # the biggest line is the company's total
    found: dict[int, list] = {}
    for row in sales.sort_values("year_end", ascending=False).itertuples():
        growth = None if row.fair_disagree else round((row.fair_now / row.fair_prior - 1) * 100, 1)
        found.setdefault(int(row.company[3:13]), []).append([str(row.year_end)[:10], growth, row.fair_accn])
    return found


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
    rows = one_report_once(rows)
    rows = rows[~sign_mistake(rows) & ~far_apart(rows)]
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
    (public / "growth").mkdir(exist_ok=True)
    growth = yearly_growth(rows)
    for part in range(FILES):
        (public / f"growth/{part}.json").write_text(json.dumps({i: g for i, g in growth.items() if i % FILES == part}, separators=(",", ":")))
    (ROOT / "site/src/examples").mkdir(parents=True, exist_ok=True)
    for file, number in (("ibm", 51143), ("dollar-tree", 935703), ("pfizer", 78003)):
        one = next(c for c in out if c["id"] == number)
        (ROOT / f"site/src/examples/{file}.json").write_text(json.dumps(one, indent=1))
    print(len(rows), "comparisons,", len(out), "companies,", sum(len(c["reversed"]) for c in out), "reversed by at least one rule")


if __name__ == "__main__":
    main()
