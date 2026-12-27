"""The page data: which pair of numbers a visitor sees."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from site_data import reversals, tidy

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
