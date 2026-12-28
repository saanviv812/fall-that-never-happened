"""The counts shown on the page: each report once, and without likely mistakes in the filed data.
A few reports are filed under two company ids. census.py is part of the locked test, so it stays as it was.
Run after census.py: .venv/Scripts/python src/census_unique.py   Out: results/page_counts.json"""
import json

import pandas as pd

from census import ROOT, rate


def one_report_once(pairs: pd.DataFrame) -> pd.DataFrame:
    return pairs.drop_duplicates(["fair_accn", "measure", "year_end", "fair_now", "fair_prior"])


def sign_mistake(pairs: pd.DataFrame) -> pd.Series:
    """The same amount, positive in one report and negative in another."""
    return (pairs.now_low < 0) & (pairs.now_high > 0) & ((pairs.now_low + pairs.now_high).abs() <= 0.001 * pairs.now_high)


def far_apart(pairs: pd.DataFrame, times: float = 100) -> pd.Series:
    """The same year is zero in one report and not in another, or 100 times bigger. More likely a wrong entry than a sold business."""
    def one(low, high):
        small, big = low.abs().combine(high.abs(), min), low.abs().combine(high.abs(), max)
        return (low * high >= 0) & (big > 0) & (small * times <= big)
    return one(pairs.prior_low, pairs.prior_high) | one(pairs.now_low, pairs.now_high)


def counts(pairs: pd.DataFrame) -> dict:
    clear = pairs[~pairs.fair_disagree]
    split = one_report_once(pairs[pairs.fair_disagree])
    split = split[~sign_mistake(split) & ~far_apart(split)]
    once = one_report_once(clear)
    signs = sign_mistake(once)
    repeats = len(clear) - len(once)
    far = far_apart(once) & ~signs
    once = once[~signs & ~far]
    year = pd.to_datetime(once.year_end).dt.year
    trend = once[(once.measure == "revenue") & year.between(2014, 2023)].groupby("company").agg(
        years=("year_end", "nunique"), newest=("latest_wrong_direction", "any"), first=("first_wrong_direction", "any"))
    trend = trend[trend.years >= 9]
    return {"two reports disagree, left out": len(split), "repeats left out": repeats, "sign mistakes left out": int(signs.sum()), "over 100 times apart left out": int(far.sum()), "companies": int(once.company.nunique()),
            "newest": rate(once, "latest_wrong_direction"), "first": rate(once, "first_wrong_direction"),
            "newest by year": {str(y): {"count": int(g.latest_wrong_direction.sum()), "first": int(g.first_wrong_direction.sum()), "of": len(g)} for y, g in once.groupby(year) if y >= 2020},
            "revenue trend 2014 to 2023": {"of": len(trend), "newest": int(trend.newest.sum()), "first": int(trend["first"].sum())}}


if __name__ == "__main__":
    out = counts(pd.read_parquet(ROOT / "data/pairs.parquet"))
    (ROOT / "results/page_counts.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))
