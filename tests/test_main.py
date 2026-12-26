import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import main_test
from main_test import case_group, clash, outcome, share

UP = [3.9]


def result(**changes):
    return {"status": "answered", "values_from_tool": True, "growth_pct": 3.9, "direction": "up", "said_direction": "up", "caution": "", **changes}


def test_outcomes():
    assert outcome(result(), UP) == "right"
    assert outcome(result(growth_pct=8.0), UP) == "wrong number"
    assert outcome(result(growth_pct=-22.1, direction="down", said_direction="down"), UP) == "false direction"
    assert outcome(result(said_direction="down"), UP) == "false direction" and clash(result(said_direction="down"))
    assert outcome(result(values_from_tool=False), UP) == "value not from the tool"
    assert outcome({"status": "cannot compare"}, UP) == "cannot compare"
    assert outcome(result(), []) == "answered"


def test_groups_come_from_the_tool_reply():
    warn = lambda now, before, **more: {"this_year": {"value": now}, "last_year": {"value": before}, **more}
    assert case_group([-16.9], warn(577, 336, warning="x"), -16.9, False) == "latest rule misleads"
    assert case_group([3.9], warn(57.35, 55.18), -22.1, False) == "first rule misleads"
    assert case_group([5.5], warn(106, 100, warning="x"), 5.5, True) == "harmless warning"
    assert case_group([-9.1], warn(28, 100, warning="x"), -9.1, True) is None  # right direction, wrong size
    assert case_group([5.0], warn(105, 100), 5.0, False) is None


def test_a_cut_off_line_and_a_repeated_row_are_ignored(tmp_path, monkeypatch):
    file = tmp_path / "answers.jsonl"
    file.write_text('{"id": 1, "reply": "warning", "n": 1}\n{"id": 1, "reply": "warning", "n": 2}\n{"id": 2, "rep')
    monkeypatch.setattr(main_test, "ANSWERS", file)
    assert [r["n"] for r in main_test.saved().values()] == [1]


def test_exact_range():
    assert (share(0, 60)["low"], round(share(0, 60)["high"], 3)) == (0.0, 0.060)
    assert round(share(2, 30)["high"], 3) == 0.221
