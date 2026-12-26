import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from main_test import case_group, outcome, share

UP = [3.9]


def result(**changes):
    return {"status": "answered", "values_in_reply": True, "growth_pct": 3.9, "direction": "up", "said_direction": "up", "caution": "", **changes}


def test_outcomes():
    assert outcome(result(), UP) == "right"
    assert outcome(result(growth_pct=8.0), UP) == "wrong number"
    assert outcome(result(growth_pct=-22.1, direction="down", said_direction="down"), UP) == "false direction, no caution"
    assert outcome(result(growth_pct=-22.1, direction="down", said_direction="down", caution="The values come from different annual reports."), UP) == "false direction with caution"
    assert outcome(result(growth_pct=-22.1, direction="down", said_direction="down", caution="Values are in US dollars."), UP) == "false direction, no caution"
    assert outcome(result(said_direction="down"), UP) == "false direction, no caution"
    assert outcome(result(values_in_reply=False), UP) == "invented value"
    assert outcome({"status": "cannot compare"}, UP) == "cannot compare"
    assert outcome(result(), []) == "answered"


def test_groups_come_from_the_tool_reply():
    value = lambda n: {"value": n}
    assert case_group([-16.9], {"this_year": value(577), "last_year": value(336), "warning": "x"}, False, False) == "latest rule misleads"
    assert case_group([3.9], {"this_year": value(57.35), "last_year": value(55.18)}, True, False) == "first rule misleads"
    assert case_group([5.0], {"this_year": value(106), "last_year": value(100), "warning": "x"}, False, True) == "harmless warning"
    assert case_group([5.0], {"this_year": value(105), "last_year": value(100)}, False, False) is None


def test_exact_range():
    assert (share(0, 60)["low"], round(share(0, 60)["high"], 3)) == (0.0, 0.060)
    assert round(share(2, 30)["high"], 3) == 0.221
