"""The service with a small stand-in for the database. No Docker needed."""
import sys
from contextlib import nullcontext
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import api

ROWS = [{"tag": "Revenues", "accn": a, "filed": f, "year_end": y, "value": v} for a, f, y, v in (
    ("A", "2021-02-23", "2020-12-31", 73.62e9), ("B", "2022-02-22", "2020-12-31", 55.18e9), ("B", "2022-02-22", "2021-12-31", 57.35e9))]
ASK = {"company": "IBM", "measure": "revenue", "this_year_end": "2021-12", "last_year_end": "2020-12"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(api, "connect", lambda: nullcontext(None))
    monkeypatch.setattr(api, "find_company", lambda db, name: {"IBM": [{"id": "1", "name": "IBM"}], "GE": [{"id": "2", "name": "GE A"}, {"id": "3", "name": "GE B"}]}.get(name, []))
    monkeypatch.setattr(api, "year_end_in", lambda db, i, m, month: {"2021-12": "2021-12-31", "2020-12": "2020-12-31"}.get(month))
    monkeypatch.setattr(api, "read_rows", lambda *a: ROWS)
    return TestClient(api.app)


def test_growth_from_one_report(client):
    body = client.get("/growth", params=ASK).json()
    assert round(body["growth_pct"], 1) == 3.9 and body["other_values"][0]["value"] == 73.62e9


@pytest.mark.parametrize("change, code", [({"company": "ZZZ"}, 404), ({"company": "GE"}, 409), ({"this_year_end": "2030-12"}, 404), ({"this_year_end": "2021-13"}, 422),
                                          ({"this_year_end": "2019-12"}, 422), ({"measure": "profit"}, 422), ({"company": "x" * 201}, 422), ({"kind": "drop table"}, 422)])
def test_bad_requests_say_what_is_wrong(client, change, code):
    assert client.get("/growth", params=ASK | change).status_code == code


def test_database_failure_shows_no_details(client, monkeypatch):
    def down():
        raise psycopg.OperationalError("password for host 127.0.0.1 failed")
    monkeypatch.setattr(api, "connect", down)
    answer = client.get("/growth", params=ASK)
    assert answer.status_code == 503 and "127.0.0.1" not in answer.text
