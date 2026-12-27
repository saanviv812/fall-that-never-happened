"""Everyday names, and what the reader sees. No AI and no database."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ask import final
from names import KNOWN, key, settle

PAIR = {"this_year": 57.35e9, "last_year": 55.18e9, "filing": "B", "filed": "2022-02-22"}
DATA = {"found": True, "company": "IBM", "measure": "revenue", "this_year_end": "2021-12-31", "last_year_end": "2020-12-31", "same_report": PAIR}


def state(data, now, before, growth=3.9):
    return {"data": data, "answer": {"this_year_value": now, "last_year_value": before}, "result": {"growth_pct": growth, "direction": "up"}}


def test_a_loose_match_is_not_accepted_silently():
    assert len(settle("XYZ", [{"id": "1", "name": "XYZ CREDIT LLC"}])) == 2
    assert settle("Pfizer", [{"id": "1", "name": "PFIZER INC"}]) == [{"id": "1", "name": "PFIZER INC"}]
    assert settle("Dow", [{"id": "1", "name": "DOW INC"}, {"id": "2", "name": "DOW CHEMICAL CO DE"}])[0]["id"] == "1"
    assert settle("ZZZ", []) == []


def test_every_everyday_name_leads_to_a_company_on_the_page():
    numbers = {c["id"] for c in json.loads((ROOT / "site/public/companies.json").read_text())}
    assert set(KNOWN.values()) <= numbers and all(key(k) == k for k in KNOWN)


def test_growth_is_shown_with_its_report():
    text = final(state(DATA, 57.35e9, 55.18e9))
    assert "Up 3.9%" in text and "filed 2022-02-22" in text


def test_numbers_from_two_reports_give_no_growth():
    assert "no growth figure" in final(state(DATA, 57.35e9, 73.62e9, -22.1))
    old = {"value": 1e9, "filing": "A", "filed": "2018-01-01"}
    text = final(state({**DATA, "same_report": None, "this_year": old, "last_year": old}, 1e9, 1e9))
    assert "No single report" in text and "%" not in text
