"""The counts on the page: repeats and sign mistakes are left out, everything else stays."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from census_unique import far_apart, one_report_once, sign_mistake

ROW = dict(fair_accn="A", measure="revenue", year_end="2020-12-31", fair_now=10.0, fair_prior=9.0, now_low=10.0, now_high=10.0)


def test_one_report_under_two_companies_counts_once():
    rows = pd.DataFrame([{**ROW, "company": "parent"}, {**ROW, "company": "unit"}, {**ROW, "company": "unit", "measure": "net income"}])
    assert list(one_report_once(rows).company) == ["parent", "unit"]


def test_only_the_same_amount_with_the_other_sign_is_a_mistake():
    rows = pd.DataFrame([{**ROW, "now_low": -14901.0, "now_high": 14901.0}, {**ROW, "now_low": -2193.0, "now_high": 6428.0}, {**ROW, "now_low": -5.0, "now_high": -5.0}])
    assert list(sign_mistake(rows)) == [True, False, False]


def test_a_year_that_is_zero_or_100_times_bigger_in_another_report_is_left_out():
    row = dict(prior_low=5.0, prior_high=5.0, now_low=5.0, now_high=5.0)
    rows = pd.DataFrame([row, {**row, "now_low": 0.0}, {**row, "prior_high": 500.0}, {**row, "prior_high": 499.0}, {**row, "now_low": -1.0, "now_high": 900.0}])
    assert list(far_apart(rows)) == [False, True, True, False, False]
