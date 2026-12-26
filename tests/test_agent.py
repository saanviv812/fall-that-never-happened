"""Agent logic without any model call or database."""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import httpx
import psycopg
import pytest

import agent
import server
from agent import ServiceDown, StopRun, ask_model, build_agent, check, read_question, write_answer

DATA = {"found": True, "this_year": {"value": 57350000000.0}, "last_year": {"value": 55179000000.0}}


def answer(**changes):
    return {"status": "answered", "this_year_value": 57350000000, "last_year_value": 55179000000, "direction": "up", "caution": "", **changes}


def test_code_calculates_growth():
    out = check(answer(), DATA)
    assert out["direction"] == "up" and round(out["growth_pct"], 1) == 3.9 and out["values_from_tool"]


def test_invented_value_is_noticed():
    assert not check(answer(last_year_value=73620000000), DATA)["values_from_tool"]


def test_said_direction_is_kept_beside_the_calculated_one():
    out = check(answer(direction="down"), DATA)
    assert (out["direction"], out["said_direction"]) == ("up", "down")


def test_missing_values_and_refusals():
    empty = check(answer(this_year_value=None, direction="down"), DATA)
    assert empty["values_from_tool"] is None and empty["said_direction"] == "down"
    assert check(None, DATA)["status"] == "no answer"
    assert check({"status": "cannot compare", "caution": "x"}, DATA)["status"] == "cannot compare"


def test_a_value_must_belong_to_its_own_year():
    assert not check(answer(this_year_value=55179000000, last_year_value=57350000000), DATA)["values_from_tool"]
    assert not check(answer(this_year_value=57, last_year_value=55), DATA)["values_from_tool"]


def test_other_report_values_are_accepted():
    data = {"same_report": {"this_year": 110.0, "last_year": 100.0}, "this_year_end": "2022-12-31", "last_year_end": "2021-12-31",
            "other_values": [{"year_end": "2022-12-31", "value": 90.0}]}
    assert check(answer(this_year_value=90, last_year_value=100), data)["values_from_tool"]


def fake_post(monkeypatch, status=200, texts=()):
    queue = list(texts)
    def post(*args, **kwargs):
        body = {"candidates": [{"content": {"parts": [queue.pop(0)]}}]} if status == 200 else {"error": "GenerateRequestsPerDay"}
        return httpx.Response(status, json=body, request=httpx.Request("POST", "http://test"))
    monkeypatch.setattr(agent.httpx, "post", post)
    monkeypatch.setattr(agent, "setting", lambda name: "x")
    monkeypatch.setattr(agent.time, "sleep", lambda s: None)
    return queue


@pytest.mark.parametrize("status", [401, 403, 429])
def test_refused_requests_stop_the_run(monkeypatch, status):
    fake_post(monkeypatch, status)
    with pytest.raises(StopRun):
        ask_model("m", "q", {})


def test_unreadable_reply_gets_a_second_try(monkeypatch):
    fake_post(monkeypatch, texts=[{"text": "not json"}, {"text": json.dumps([answer()])}])
    made, raw, usage = write_answer("m", "q", DATA)
    assert made["status"] == "answered" and len(usage) == 2


def test_missing_form_is_tried_twice_and_then_empty(monkeypatch):
    fake_post(monkeypatch, texts=[{"functionCall": {"name": "get_two_years"}}, {"text": "hello"}])
    assert read_question("m", "q")[0] == {}


def test_database_outage_stops_the_run_and_never_reaches_the_model(monkeypatch):
    def down():
        raise psycopg.OperationalError("down")
    monkeypatch.setattr(server, "connect", down)
    monkeypatch.setattr(agent, "write_answer", lambda *a: pytest.fail("the model was asked"))
    call = {"company": "IBM", "measure": "revenue", "this_year_end": "2021-12", "last_year_end": "2020-12"}
    with pytest.raises(StopRun):
        asyncio.run(build_agent("m", "warning").ainvoke({"question": "q", "call": call}))


def test_one_refused_question_does_not_stop_the_others(monkeypatch):
    fake_post(monkeypatch, 400)
    with pytest.raises(ServiceDown) as problem:
        ask_model("m", "q", {})
    assert not isinstance(problem.value, StopRun)
