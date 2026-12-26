import asyncio
import json
import sys
from pathlib import Path

import pytest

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
    nothing = {"values_from_tool": None, "growth_pct": None, "direction": None}
    assert outcome(result(**nothing, said_direction="down"), UP) == "false direction"
    assert outcome(result(**nothing, said_direction="up"), UP) == "no answer"
    assert outcome(result(status="cannot compare", **nothing, said_direction="none"), UP) == "cannot compare"
    assert outcome(result(status="cannot compare", **nothing, said_direction="down"), UP) == "cannot compare, but states a false direction"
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


def test_incomplete_or_text_labels_are_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(main_test, "label_folder", lambda: tmp_path)
    write = lambda name, rows: (tmp_path / f"{name}.json").write_text(json.dumps(rows))
    write("a", [{"item": 0, "warned": True}, {"item": 1, "warned": False}])
    write("b", [{"item": 0, "warned": True}, {"item": 1, "warned": True}])
    write("c", [{"item": 0, "warned": False}, {"item": 1, "warned": True}])
    final, agreed = main_test.final_labels(2)
    assert final == [True, True] and agreed["count"] == 1
    write("b", [{"item": 0, "warned": "true"}, {"item": 1, "warned": True}])
    with pytest.raises(SystemExit):
        main_test.final_labels(2)
    write("b", [{"item": 0, "warned": True}])
    with pytest.raises(SystemExit):
        main_test.final_labels(2)


def test_old_answers_under_another_seal_stop_the_run(tmp_path, monkeypatch):
    file = tmp_path / "answers.jsonl"
    file.write_text('{"id": 1, "reply": "warning", "seal": "old"}\n')
    monkeypatch.setattr(main_test, "ANSWERS", file)
    monkeypatch.setattr(main_test, "check_seal", lambda: "new")
    with pytest.raises(SystemExit):
        asyncio.run(main_test.ask(1))


def test_helper_files_of_another_seal_are_refused(tmp_path):
    file = tmp_path / "calls.json"
    main_test.write_marked(file, "one", {3: {"company": "IBM"}})
    assert main_test.read_marked(file, "one") == {3: {"company": "IBM"}}
    with pytest.raises(SystemExit):
        main_test.read_marked(file, "two")


def test_a_question_that_always_fails_is_left_out_after_three_runs(tmp_path, monkeypatch):
    for name in ("ANSWERS", "CALLS", "FAILS", "QUESTIONS"):
        monkeypatch.setattr(main_test, name, tmp_path / name)
    main_test.QUESTIONS.write_text(json.dumps([{"id": 0, "question": "bad"}, {"id": 1, "question": "good"}]))
    asked = []

    class Fake:
        async def ainvoke(self, state):
            asked.append(state["question"])
            if state["question"] == "bad":
                raise main_test.ServiceDown("code 400")
            return {"call": state["call"], "data": {}, "answer": {}, "raw": "", "result": {}, "usage": [{"calls": 0}]}

    monkeypatch.setattr(main_test, "build_agent", lambda model, kind: Fake())
    monkeypatch.setattr(main_test, "read_question", lambda model, q: ({"company": q}, [{"calls": 0}]))
    monkeypatch.setattr(main_test, "check_seal", lambda: "m")
    messages = [asyncio.run(main_test.ask_all("m", 999)) for _ in range(4)]
    assert "1 questions still" in messages[0] and messages[3].startswith("finished")
    assert asked.count("bad") == 9 and asked.count("good") == 3
    questions, answers = main_test.finished()
    assert {a["id"] for a in answers} == {1}
