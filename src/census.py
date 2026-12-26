"""Part A: how often does mixing report versions reverse the direction of growth?
Run: .venv/Scripts/python src/census.py
In: data/raw/Facts_UsGaap.parquet  Out: data/pairs.parquet, results/census.json"""
import json
from pathlib import Path

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MEASURES = {
    "Revenues": "revenue",
    "RevenueFromContractWithCustomerExcludingAssessedTax": "revenue",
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

-- both years inside one filing: every row here is one fair answer
CREATE TABLE same_filing AS
SELECT n.company, n.item, n.year_end, p.year_end AS prior_end, n.accn, n.filed,
       n.value AS now, p.value AS prior,
       greatest(n.versions_in_filing, p.versions_in_filing) > 1 AS conflict
FROM annual n JOIN annual p USING (company, item, accn)
WHERE date_diff('day', p.year_end, n.year_end) BETWEEN 350 AND 380;

CREATE TABLE versions AS
SELECT company, item, year_end, arg_min(value, (filed, accn)) AS first_value,
       arg_max(value, (filed, accn)) AS latest_value, min(value) AS low, max(value) AS high
FROM annual GROUP BY ALL;

CREATE TABLE pairs AS
SELECT s.company, s.item, s.year_end, s.prior_end,
       arg_min(s.now, (s.filed, s.accn)) AS fair_now, arg_min(s.prior, (s.filed, s.accn)) AS fair_prior,
       arg_min(s.accn, (s.filed, s.accn)) AS fair_accn,
       list(s.now / nullif(s.prior, 0) - 1) AS fair_growths,
       bool_or(s.conflict) AS conflict,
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
    pairs = db.sql("SELECT * FROM pairs ORDER BY company, item, year_end").df()
    pairs["measure"] = pairs["item"].map(MEASURES)
    left_out = {"found": len(pairs)}

    keep = pairs["prior_low"] > 0
    left_out["last year zero or negative"] = int((~keep).sum())
    pairs = pairs[keep]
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
    for name, part in [("all", clear), ("last year changed by over 1%", clear[clear.changed])] + list(clear.groupby("measure")):
        out["rules"][name] = {f"{r} {k}": rate(part, f"{r}_{k}") for r in ("first", "latest")
                              for k in ("wrong_direction", "wrong_number")}
    (ROOT / "results/census.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
