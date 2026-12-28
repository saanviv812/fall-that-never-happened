"""The page data: which pair of numbers a visitor sees."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd

from site_data import reversals, tidy, yearly_growth

ROW = dict(measure="revenue", prior_end="2020-12-31", year_end="2021-12-31", fair_disagree=False, first_wrong_direction=True, latest_wrong_direction=False,
           first_prior=73.62, first_now=57.35, first_prior_accn="A", first_now_accn="B", first_prior_filed="2021-02-23", first_now_filed="2022-02-22",
           latest_prior=55.18, latest_now=57.35, latest_prior_accn="B", latest_now_accn="C", latest_prior_filed="2022-02-22", latest_now_filed="2023-02-28",
           fair_prior=55.18, fair_now=57.35, fair_accn="B", fair_filed="2022-02-22")


def test_shows_the_rule_that_reverses():
    assert reversals(SimpleNamespace(**ROW))["mixed"] == [73.62, 57.35]
    latest = reversals(SimpleNamespace(**ROW | {"first_wrong_direction": False, "latest_wrong_direction": True}))
    assert latest["mixedFrom"] == ["B", "C"]


def test_leaves_out_what_is_not_a_clear_reversal():
    assert reversals(SimpleNamespace(**ROW | {"first_wrong_direction": False})) is None
    assert reversals(SimpleNamespace(**ROW | {"fair_disagree": True})) is None


def test_names():
    assert tidy("McDONALD S CORPORATION") == "McDonald's Corporation" and tidy("Logitech International S A") == "Logitech International S A"
    assert tidy("GENERAL ELECTRIC CO") == "General Electric Co" and tidy("RTX Corporation") == "RTX Corporation"


def test_yearly_growth_uses_the_biggest_line_and_leaves_out_what_is_not_clear():
    row = dict(company="CIK0000000007_X", measure="revenue", year_end="2021-12-31", fair_prior=100.0, fair_now=104.0, fair_accn="A", fair_disagree=False)
    rows = pd.DataFrame([row, row | {"fair_prior": 50.0, "fair_now": 40.0, "fair_accn": "B"}, row | {"year_end": "2022-12-31", "fair_disagree": True},
                         row | {"year_end": "2020-12-31", "fair_prior": 0.0}, row | {"measure": "net income", "year_end": "2019-12-31"}])
    assert yearly_growth(rows) == {7: [["2022-12-31", None, "A"], ["2021-12-31", 4.0, "A"]]}
