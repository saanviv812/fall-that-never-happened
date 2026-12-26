"""Agent logic without any model call or database."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agent import check

DATA = {"found": True, "this_year": {"value": 57350000000.0}, "last_year": {"value": 55179000000.0}}


def answer(**changes):
    return {"status": "answered", "this_year_value": 57350000000, "last_year_value": 55179000000, "direction": "up", "caution": "", **changes}


def test_code_calculates_growth():
    out = check(answer(), DATA)
    assert out["direction"] == "up" and round(out["growth_pct"], 1) == 3.9 and out["values_in_reply"]


def test_invented_value_is_noticed():
    assert not check(answer(last_year_value=73620000000), DATA)["values_in_reply"]


def test_said_direction_is_kept_beside_the_calculated_one():
    out = check(answer(direction="down"), DATA)
    assert (out["direction"], out["said_direction"]) == ("up", "down")


def test_missing_values_and_refusals():
    assert check(answer(this_year_value=None), DATA)["status"] == "no answer"
    assert check(None, DATA)["status"] == "no answer"
    assert check({"status": "cannot compare", "caution": "x"}, DATA)["status"] == "cannot compare"
