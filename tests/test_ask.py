"""Everyday names, and what the reader sees. No AI and no database."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ask import final
from names import KNOWN, choose

IBM = "CIK0000051143"
PAIR = {"this_year": 57.35e9, "last_year": 55.18e9, "filing": "B", "filed": "2022-02-22"}
DATA = {"found": True, "company": "IBM", "measure": "revenue", "this_year_end": "2021-12-31", "last_year_end": "2020-12-31", "same_report": PAIR}


def state(data, now, before, growth=3.9):
    return {"data": data, "answer": {"this_year_value": now, "last_year_value": before}, "result": {"growth_pct": growth, "direction": "up"}}


EVERY = [("CIK0001047122", "RAYTHEON CO"), ("CIK0000101829", "RTX CORPORATION"), ("CIK0000051143", "INTERNATIONAL BUSINESS MACHINES CORP"), ("CIK0001225307", "IBM CREDIT LLC"),
         ("CIK0000021344", "COCA COLA CO"), ("CIK0000200406", "JOHNSON JOHNSON"), ("CIK0000078003", "PFIZER INC"), ("CIK0000794367", "Macy s Inc"),
         ("CIK0000000011", "XYZ CREDIT LLC"), ("CIK0000000012", "Twin Inc"), ("CIK0000000013", "TWIN INC")]


@pytest.mark.parametrize("typed, number", [("IBM", 51143), ("IBM Corporation", 51143), ("Raytheon Co", 1047122), ("Raytheon Technologies", 101829), ("United Technologies", 101829), ("Coca-Cola Company", 21344),
                                           ("Johnson and Johnson", 200406), ("J&J", 200406), ("Pfizer", 78003), ("Macy's", 794367), ("CIK 13", 0), ("1047122", 1047122)])
def test_everyday_names(typed, number):
    found = choose(typed, EVERY)
    assert ([int(c["id"][3:]) for c in found] == [number]) if number else found == []


def test_unclear_names_give_a_list_and_never_one_company():
    assert len(choose("Raytheon", EVERY)) == 2 and len(choose("XYZ", EVERY)) == 2
    assert "SEC number 12" in choose("Twin", EVERY)[0]["name"]
    assert choose("ZZZ", EVERY) == [] and choose("!!", EVERY) == []


def test_every_everyday_name_leads_to_a_company_on_the_page():
    numbers = {c["id"] for c in json.loads((ROOT / "site/public/companies.json").read_text())}
    assert {n for some in KNOWN.values() for n in some} <= numbers


def test_growth_is_shown_with_its_report():
    text = final(state({**DATA, "other_values": [{"year_end": "2020-12-31", "value": 73.62e9, "filing": "A", "filed": "2021-02-23"}]}, 57.35e9, 55.18e9), IBM)
    assert "Up 3.9%" in text and "filed 2022-02-22" in text and "/51143/B/B-index.htm" in text and "$73.62 billion" in text


def test_numbers_from_two_reports_give_no_growth():
    assert "no growth figure" in final(state(DATA, 57.35e9, 73.62e9, -22.1), IBM)
    old = {"value": 1e9, "filing": "A", "filed": "2018-01-01"}
    text = final(state({**DATA, "same_report": None, "this_year": old, "last_year": old}, 1e9, 1e9), IBM)
    assert "no single report" in text and "%" not in text


def test_a_loss_the_year_before_gives_both_numbers_and_no_percentage():
    pair = {**PAIR, "this_year": 30e9, "last_year": -2.7e9}
    text = final(state({**DATA, "same_report": pair}, 30e9, -2.7e9, None), IBM)
    assert "loss" in text and "-$2.70 billion to $30.00 billion" in text and "%" not in text


def test_years_in_the_wrong_order_give_no_growth():
    assert "wrong order" in final(state({**DATA, "this_year_end": "2019-12-31"}, 57.35e9, 55.18e9), IBM)
