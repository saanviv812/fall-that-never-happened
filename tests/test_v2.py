"""Version 2: each check and the retry, without the AI and the database."""
import asyncio
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agent import ServiceDown
from v2 import agent, compare

GOOD = {"company": "Dollar Tree", "measure": "revenue", "this_year_end": "2022-01", "last_year_end": "2021-01"}
WRONG_MONTH = {**GOOD, "this_year_end": "2022-12", "last_year_end": "2021-12"}
QUESTION = "How much did Dollar Tree's revenue grow in the financial year that ended in 2022?"
FOUND = {"found": True, "company": "Dollar Tree Inc", "measure": "revenue", "this_year_end": "2022-01-29", "last_year_end": "2021-01-30",
         "same_report": {"this_year": 26.32e9, "last_year": 25.51e9, "filing": "0000935703-22-000020", "filed": "2022-03-15"}}


def ask(question, forms, data=FOUND, ends=("2021-01", "2022-01")):
    """Runs the real graph. Returns the result and what the AI was told each time."""
    told, waiting = [], iter(forms)

    def fill(question, before, reason):
        told.append(reason)
        return next(waiting)

    async def tool(name, form):
        if name == "list_year_ends":
            return {"year_ends": list(ends)}
        return data if form["this_year_end"] in ends or not data["found"] else {"found": False, "message": "No annual revenue in the data for the year ended 2022-12."}

    return asyncio.run(agent.build_agent(fill, tool, lambda name: "CIK0000935703").ainvoke({"question": question})), told


def test_a_right_form_needs_one_ai_call():
    state, told = ask(QUESTION, [GOOD])
    assert state["outcome"] == "answered" and "Up 3.2%" in state["text"] and told == [None]


def test_a_wrong_month_goes_back_with_the_years_in_the_data():
    state, told = ask(QUESTION, [WRONG_MONTH, GOOD])
    assert state["outcome"] == "answered" and len(told) == 2
    assert "2021-01, 2022-01" in told[1]


def test_the_retry_happens_once_and_then_it_stops():
    state, told = ask(QUESTION, [WRONG_MONTH, WRONG_MONTH, GOOD])
    assert len(told) == 2 and state["outcome"] == "stopped" and state["stopped_by"] == "year not in the data"
    assert "%" not in state["text"]


def test_a_year_that_is_not_in_the_data_is_not_tried_again():
    form = {**GOOD, "this_year_end": "1995-12", "last_year_end": "1994-12"}
    state, told = ask("How much did Dollar Tree's revenue grow in 1995?", [form], {"found": False, "message": "No annual revenue in the data for the year ended 1995-12."})
    assert len(told) == 1 and state["stopped_by"] == "not in the data"


def test_two_reports_give_no_growth_figure():
    apart = {**FOUND, "same_report": None, "this_year": {"value": 26.32e9, "filing": "a", "filed": "2022-03-15"}, "last_year": {"value": 25.51e9, "filing": "b", "filed": "2021-03-15"}}
    state, _ = ask(QUESTION, [GOOD], apart)
    assert state["outcome"] == "no growth figure" and "%" not in state["text"]


def test_several_companies_are_left_for_the_reader_to_choose():
    state, told = ask(QUESTION, [GOOD], {"found": False, "message": "More than one company matches.", "names": ["A", "B"]})
    assert state["stopped_by"] == "company to choose" and "A\nB" in state["text"] and len(told) == 1


@pytest.mark.parametrize("question", ["", "How much did IBM grow?", "IBM 2021 " * 40])
def test_a_bad_question_never_reaches_the_ai(question):
    state, told = ask(question, [])
    assert told == [] and state["stopped_by"] == "question check"


def test_another_measure_is_refused():
    state, _ = ask("What was Apple's free cash flow growth in 2022?", [{"not_covered": True}])
    assert state["stopped_by"] == "not covered"


@pytest.mark.parametrize("change, part", [
    ({"company": "Walmart"}, "not in the question"),
    ({"this_year_end": "2022"}, "YYYY-MM"),
    ({"this_year_end": "2020-01"}, "later than"),
    ({"this_year_end": "2024-01", "last_year_end": "2023-01"}, "not a year from the question"),
    ({"last_year_end": "2018-01"}, "the year just before"),
    ({"measure": "profit"}, "The measure must be")])
def test_each_mistake_in_a_form_has_a_reason(change, part):
    assert part in agent.form_problem({**GOOD, **change}, QUESTION)


@pytest.mark.parametrize("company, question", [("IBM", "IBM's revenue in 2021?"), ("Macy's", "Macy's revenue in 2021?"), ("Costco", "Costco's sales"), ("The Gap, Inc.", "Did Gap grow?")])
def test_a_name_with_an_apostrophe_is_found(company, question):
    assert agent.in_question(company, question)


def test_a_common_word_is_not_a_company():
    assert not agent.in_question("The Walmart Company", "How much did the Target company grow?")


def test_the_daily_limit_stops_the_call(tmp_path, monkeypatch):
    monkeypatch.setattr(agent, "COUNTER", tmp_path / "calls.json")
    monkeypatch.setattr(agent, "CALLS_A_DAY", 2)
    agent.spend_call(), agent.spend_call()
    with pytest.raises(ServiceDown):
        agent.spend_call()


def test_a_saved_form_needs_no_ai(tmp_path, monkeypatch):
    monkeypatch.setattr(agent, "SAVED_FORMS", tmp_path / "forms.json")
    agent.save_form(QUESTION, GOOD)
    assert agent.saved_form("  " + QUESTION.upper()) == GOOD and agent.saved_form("another 2021") is None
    assert "26.32" not in json.dumps((tmp_path / "forms.json").read_text())


@pytest.mark.parametrize("text, value", [("X, revenue, year ended 2021-12-31: Up 3.9%\nmore up 9.9%", 3.9), ("X: Down 1,204.5%", -1204.5), ("X: No change, 0.0%", 0.0),
                                         ("No company with this name in the data.", None), ("no percentage, because the year before was a loss or zero", None)])
def test_the_score_reads_what_the_reader_sees(text, value):
    assert compare.shown(text) == value


def test_the_score_needs_no_figure_when_there_is_no_answer():
    assert compare.right({"fair": []}, "No answer in the data.") and not compare.right({"fair": []}, "Up 3.0%")
    assert compare.right({"fair": [3.94]}, "Up 3.9%") and not compare.right({"fair": [3.94]}, "Down 3.9%")


def test_a_question_that_says_when_the_year_ended_gets_only_that_year():
    later = {**GOOD, "this_year_end": "2023-01", "last_year_end": "2022-01"}
    assert agent.form_problem(later, QUESTION) and not agent.form_problem(later, "How much did Dollar Tree grow in fiscal 2022?")


def test_the_marking_catches_planted_wrong_answers():
    from v2 import repeat
    for question in ({"fair": [3.94]}, {"fair": [-22.1]}, {"fair": []}):
        for kind, (text, should) in repeat.planted(question).items():
            assert repeat.right(question, text) == should, kind
