"""Part A: how often does mixing report versions reverse the direction of growth?
Run: .venv/Scripts/python src/census.py
In: data/raw/Facts_UsGaap.parquet  Out: data/pairs.parquet, results/census.json"""
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MEASURES = {
    "Revenues": "revenue",
    "RevenueFromContractWithCustomerExcludingAssessedTax": "revenue",
    "RevenueFromContractWithCustomerIncludingAssessedTax": "revenue",
    "SalesRevenueNet": "revenue",
    "OperatingIncomeLoss": "operating income",
    "NetIncomeLoss": "net income",
}

SQL = """
CREATE TABLE annual AS
SELECT source_folder AS company, item, accn, CAST(filed AS DATE) AS filed,
       CAST("end" AS DATE) AS year_end, CAST(min(val_dec) AS DOUBLE) AS value,
       count(DISTINCT val_dec) AS versions_in_filing
FROM read_parquet($file)
WHERE item IN (SELECT unnest($items)) AND unit_type = 'USD' AND form = '10-K' AND start IS NOT NULL
  AND date_diff('day', CAST(start AS DATE), CAST("end" AS DATE)) BETWEEN 350 AND 380
GROUP BY ALL;

-- a revenue tag can hold one small line, such as fees. The company's revenue is the largest of the tags in that filing
CREATE TABLE part_only AS
SELECT company, item, accn, year_end
FROM (SELECT *, max(value) OVER (PARTITION BY company, accn, year_end) AS largest FROM annual WHERE contains(lower(item), 'revenue'))
WHERE value < 0.999 * largest;

-- both years inside one filing: every row here is one fair answer
CREATE TABLE same_filing AS
SELECT n.company, n.item, n.year_end, p.year_end AS prior_end, n.accn, n.filed,
       n.value AS now, p.value AS prior,
       greatest(n.versions_in_filing, p.versions_in_filing) > 1 AS conflict,
       EXISTS (FROM part_only o WHERE o.company = n.company AND o.item = n.item AND o.accn = n.accn
               AND o.year_end IN (n.year_end, p.year_end)) AS part_of_revenue
FROM annual n JOIN annual p USING (company, item, accn)
WHERE date_diff('day', p.year_end, n.year_end) BETWEEN 350 AND 380;

CREATE TABLE versions AS
SELECT company, item, year_end, arg_min(value, (filed, accn)) AS first_value,
       arg_max(value, (filed, accn)) AS latest_value,
       arg_min(accn, (filed, accn)) AS first_accn, arg_max(accn, (filed, accn)) AS latest_accn, min(value) AS low, max(value) AS high
FROM annual GROUP BY ALL;

CREATE TABLE pairs AS
SELECT s.company, s.item, s.year_end, s.prior_end,
       arg_min(s.now, (s.filed, s.accn)) AS fair_now, arg_min(s.prior, (s.filed, s.accn)) AS fair_prior,
       arg_min(s.accn, (s.filed, s.accn)) AS fair_accn,
       list(s.now / nullif(s.prior, 0) - 1) AS fair_growths,
       bool_or(s.conflict) AS conflict, bool_or(s.part_of_revenue) AS part_of_revenue,
       any_value(n.first_accn) <> any_value(p.first_accn) AS first_mixes, any_value(n.latest_accn) <> any_value(p.latest_accn) AS latest_mixes,
       any_value(n.first_value) AS first_now, any_value(p.first_value) AS first_prior,
       any_value(n.latest_value) AS latest_now, any_value(p.latest_value) AS latest_prior,
       any_value(p.low) AS prior_low, any_value(p.high) AS prior_high,
       any_value(n.low) AS now_low, any_value(n.high) AS now_high
FROM same_filing s
JOIN versions n ON n.company = s.company AND n.item = s.item AND n.year_end = s.year_end
JOIN versions p ON p.company = s.company AND p.item = s.item AND p.year_end = s.prior_end
GROUP BY s.company, s.item, s.year_end, s.prior_end;
"""


def scale_error(low: float, high: float) -> bool:
    """True when two versions differ by about 1,000 or 1,000,000 times."""
    if low <= 0:
        return False
    return any(abs(high / low / step - 1) < 0.02 for step in (1e3, 1e6))


def judge(growth: float, fair: list[float]) -> dict:
    """Compare one growth figure with every fair one."""
    down = [g < 0 for g in fair]
    return {
        "wrong_direction": all(d != (growth < 0) for d in down),
        "wrong_number": min(abs(growth - g) for g in fair) > 0.01,
    }


def rate(frame, column: str, seed: int = 20261226) -> dict:
    """Share of comparisons, with a 95% range from resampling whole companies."""
    by_company = frame.groupby("company")[column].agg(["sum", "count"]).to_numpy()
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(1000):
        pick = by_company[rng.integers(0, len(by_company), len(by_company))]
        draws.append(pick[:, 0].sum() / pick[:, 1].sum())
    low, high = np.percentile(draws, [2.5, 97.5])
    return {"count": int(frame[column].sum()), "of": len(frame), "share": round(float(frame[column].mean()), 5),
            "low": round(float(low), 5), "high": round(float(high), 5)}


def main() -> None:
    db = duckdb.connect()
    first, rest = SQL.strip().split(";", 1)
    db.execute(first, {"file": str(ROOT / "data/raw/Facts_UsGaap.parquet"), "items": list(MEASURES)})
    db.execute(rest)
    pairs = db.sql("SELECT * FROM pairs ORDER BY company, item, year_end, prior_end").df()
    pairs["measure"] = pairs["item"].map(MEASURES)
    left_out = {"found": len(pairs)}

    keep = pairs["prior_low"] > 0
    left_out["last year zero or negative"] = int((~keep).sum())
    pairs = pairs[keep]
    left_out["revenue tag holds only a part of revenue"] = int(pairs["part_of_revenue"].sum())
    pairs = pairs[~pairs["part_of_revenue"]]
    before = len(pairs)
    pairs = pairs.drop_duplicates(["company", "measure", "year_end"])  # two revenue tags with the same total
    left_out["same revenue under a second tag"] = before - len(pairs)
    left_out["two values in one filing"] = int(pairs["conflict"].sum())
    pairs = pairs[~pairs["conflict"]]
    scale = [scale_error(a, b) or scale_error(c, d) for a, b, c, d in
             zip(pairs.prior_low, pairs.prior_high, pairs.now_low, pairs.now_high)]
    left_out["scale error"] = int(sum(scale))
    pairs = pairs[~np.array(scale)].copy()

    pairs["fair_disagree"] = [len({g < 0 for g in list(f)}) > 1 for f in pairs.fair_growths]
    pairs["changed"] = (pairs.fair_prior / pairs.first_prior - 1).abs() > 0.01
    for rule in ("first", "latest"):
        growth = pairs[f"{rule}_now"] / pairs[f"{rule}_prior"] - 1
        pairs[f"{rule}_growth"] = growth
        judged = [judge(g, list(f)) for g, f in zip(growth, pairs.fair_growths)]
        for key in ("wrong_direction", "wrong_number"):
            pairs[f"{rule}_{key}"] = [j[key] for j in judged]
    pairs.to_parquet(ROOT / "data/pairs.parquet")

    clear = pairs[~pairs.fair_disagree]
    out = {"left_out": left_out, "comparisons": len(pairs), "companies": int(pairs.company.nunique()),
           "fair answers disagree on direction": int(pairs.fair_disagree.sum()), "rules": {}}
    steady = (clear.prior_high / clear.prior_low <= 5) & (clear.now_low > 0) & (clear.now_high / clear.now_low <= 5)
    for name, part in [("all", clear), ("this year positive, and no version moved over 5 times", clear[steady])] + list(clear.groupby("measure")):
        out["rules"][name] = {f"{r} {k}": rate(part, f"{r}_{k}") for r in ("first", "latest")
                              for k in ("wrong_direction", "wrong_number")}
    # The revenue rule ASC 606 started around 2018, and some companies left last year's figures on the old rule
    year = pd.to_datetime(clear.year_end).dt.year
    part = clear[(clear.measure == "revenue") & ~year.isin([2018, 2019])]
    out["rules"]["revenue, without years ended 2018 and 2019"] = {f"{r} wrong_direction": rate(part, f"{r}_wrong_direction") for r in ("first", "latest")}
    for r in ("first", "latest"):
        gap = [min(abs(g - f) for f in list(fair)) >= 0.05 for g, fair in zip(clear[f"{r}_growth"], clear.fair_growths)]
        gap = np.array(gap)
        clear = clear.assign(**{f"{r}_big": clear[f"{r}_wrong_direction"] & gap})
        mixed = clear[clear[f"{r}_mixes"]]
        wrong = clear[clear[f"{r}_wrong_direction"]]
        out["rules"][f"{r}, more detail"] = {
            "wrong direction by 5 points or more": rate(clear, f"{r}_big"),
            "wrong direction, only where the two years come from different filings": rate(mixed, f"{r}_wrong_direction"),
            "false falls": int((wrong[f"{r}_growth"] < 0).sum()), "false rises": int((wrong[f"{r}_growth"] >= 0).sum())}
    # The newest years have had less time to be changed again, so the latest rule must be shown by year
    out["by calendar year of the year end"] = {
        str(y): {"of": len(g), "first": int(g.first_wrong_direction.sum()), "latest": int(g.latest_wrong_direction.sum())}
        for y, g in clear.groupby(pd.to_datetime(clear.year_end).dt.year)}
    # A person who reads a ten-year revenue trend: how many companies show at least one false direction?
    years = pd.to_datetime(clear.year_end).dt.year
    out["companies with a false direction in a revenue trend"] = {}
    for start in (2012, 2014, 2016):
        trend = clear[(clear.measure == "revenue") & years.between(start, start + 9)]
        whole = trend.groupby("company").agg(n=("year_end", "nunique"), latest=("latest_wrong_direction", "any"), first=("first_wrong_direction", "any"))
        whole = whole[whole.n >= 9]  # at least nine of the ten yearly comparisons are there
        out["companies with a false direction in a revenue trend"][f"{start} to {start + 9}"] = {
            "of": len(whole), "latest": int(whole.latest.sum()), "first": int(whole["first"].sum())}
    # When would a warning appear beside the two latest numbers? When no single 10-K contains both of them
    shown = {(c, i, y, n, p) for c, i, y, n, p in db.execute(
        "SELECT company, item, strftime(year_end, '%Y-%m-%d'), now, prior FROM same_filing").fetchall()}
    warned = np.array([(r.company, r.item, str(r.year_end)[:10], r.latest_now, r.latest_prior) not in shown for r in clear.itertuples()])
    wrong = clear.latest_wrong_direction.to_numpy()
    out["warning beside the latest numbers"] = {"appears": int(warned.sum()), "of": len(clear),
        "reversals it covers": int((warned & wrong).sum()), "reversals": int(wrong.sum()),
        "direction right but growth over 1 point off": int((warned & ~wrong & clear.latest_wrong_number.to_numpy()).sum()),
        "harmless, growth within 1 point": int((warned & ~wrong & ~clear.latest_wrong_number.to_numpy()).sum())}
    # How far back can one 10-K compare? Share of year pairs, n years apart, that some single 10-K shows together
    out["one report shows both years"] = {}
    for n in (1, 2, 3):
        total, together = db.execute("""
            WITH ends AS (SELECT DISTINCT company, item, year_end FROM annual),
                 pair AS (SELECT a.company, a.item, a.year_end AS late, b.year_end AS early FROM ends a JOIN ends b USING (company, item)
                          WHERE date_diff('day', b.year_end, a.year_end) BETWEEN 365 * $n - 10 AND 365 * $n + 10)
            SELECT count(*), count(*) FILTER (WHERE EXISTS (SELECT 1 FROM annual x JOIN annual y USING (company, item, accn)
                   WHERE x.company = pair.company AND x.item = pair.item AND x.year_end = late AND y.year_end = early))
            FROM pair""", {"n": n}).fetchone()
        out["one report shows both years"][f"{n} years apart"] = {"count": together, "of": total, "share": round(together / total, 4)}
    (ROOT / "results/census.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
