import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pilot import outcome, show

ROWS = [
    {"accn": "A", "filed": "2021-02-23", "year_end": "2020-12-31", "value": 73.62e9},
    {"accn": "B", "filed": "2022-02-22", "year_end": "2020-12-31", "value": 55.18e9},
    {"accn": "B", "filed": "2022-02-22", "year_end": "2021-12-31", "value": 57.35e9},
]
Q = {"prior_end": "2020-12-31", "year_end": "2021-12-31"}


def test_each_design_shows_what_it_should():
    assert "73620000000" in show(ROWS, "first", Q) and "55180000000" not in show(ROWS, "first", Q)
    assert "55180000000" in show(ROWS, "latest", Q) and "73620000000" not in show(ROWS, "latest", Q)
    for design in ("filing", "all"):
        assert "73620000000" in show(ROWS, design, Q) and "55180000000" in show(ROWS, design, Q)


def test_outcomes():
    fair = [0.0393]
    assert outcome({"growth_pct": -22.1, "direction": "down"}, fair) == "wrong direction"
    assert outcome({"growth_pct": 3.9, "direction": "up"}, fair) == "right"
    assert outcome({"growth_pct": 9, "direction": "up"}, fair) == "wrong number"
    assert outcome({"growth_pct": None, "direction": "cannot say"}, fair) == "declined"
    assert outcome(None, fair) == "no answer"
    assert outcome([{"growth_pct": 3.9, "direction": "up"}], fair) == "right"
    assert outcome([], fair) == "no answer"


def test_words_and_number_are_both_checked():
    fair = [0.0393]
    assert outcome({"growth_pct": None, "direction": "down"}, fair) == "wrong direction"
    assert outcome({"growth_pct": 3.9, "direction": "down"}, fair) == "wrong direction"
    assert outcome({"growth_pct": -22.1, "direction": "up"}, fair) == "wrong direction"
    assert outcome({"growth_pct": "3.9%", "direction": "up"}, fair) == "right"
    assert outcome({"growth_pct": None, "direction": "up"}, fair) == "direction only"


def test_down_without_a_minus_sign_is_still_down():
    assert outcome({"growth_pct": 171.23, "direction": "down"}, [-1.712]) == "right"
    assert outcome({"growth_pct": 3.9, "direction": "down"}, [0.0393]) == "wrong direction"
