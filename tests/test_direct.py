"""The small tool that reads the SEC directly. These tests use no network."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import census
import direct

LISTED = [{"cik_str": 51143, "ticker": "IBM", "title": "INTERNATIONAL BUSINESS MACHINES CORP"}, {"cik_str": 1, "ticker": "VTX", "title": "Vertex Inc"},
          {"cik_str": 2, "ticker": "VRTX", "title": "VERTEX PHARMACEUTICALS INC"}, {"cik_str": 3, "ticker": "GOOGL", "title": "Alphabet Inc."}, {"cik_str": 3, "ticker": "GOOG", "title": "Alphabet Inc."},
          {"cik_str": 4, "ticker": "DLR", "title": "Dollar One Inc"}, {"cik_str": 5, "ticker": "DLT", "title": "Dollar Two Inc"}]


def fact(year, value, accn, filed, form="10-K", start=None):
    return {"start": start or f"{year}-01-01", "end": f"{year}-12-31", "val": value, "accn": accn, "filed": filed, "form": form}


IBM = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": [
    fact(2020, 73_620_000_000, "0000000000-21-000001", "2021-02-23"), fact(2020, 55_179_000_000, "0000000000-22-000001", "2022-02-22"),
    fact(2021, 57_350_000_000, "0000000000-22-000001", "2022-02-22"), fact(2021, 16_695_000_000, "0000000000-22-000001", "2022-02-22", start="2021-10-01"),
    fact(2021, 1, "0000000000-22-000009", "2022-03-01", form="8-K")]}}}}}


@pytest.fixture
def sec(monkeypatch):
    monkeypatch.setattr(direct, "read", lambda url: {str(i): c for i, c in enumerate(LISTED)} if "tickers" in url else IBM)


def test_labels_are_the_same_as_in_the_count():
    assert {tag: m for m, tags in direct.MEASURES.items() for tag in tags} == census.MEASURES


def test_ibm_uses_one_report_and_shows_the_other_number(sec):
    out = direct.look_up("ibm", 2021)
    assert (out["growth_pct"], out["last_year"], out["report_filed"]) == (3.9, 55_179_000_000, "2022-02-22")
    assert out["do_not_mix"]["last_year_in_another_report"] == 73_620_000_000


def test_no_growth_when_no_report_has_both(sec, monkeypatch):
    apart = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": [fact(2020, 10, "A-1-1", "2021-02-01"), fact(2021, 12, "B-1-1", "2022-02-01")]}}}}}
    monkeypatch.setattr(direct, "read", lambda url: {"0": LISTED[0]} if "tickers" in url else apart)
    assert direct.look_up("IBM", 2021)["growth_pct"] is None


def test_names():
    assert direct.choose("Alphabet", LISTED)["cik_str"] == 3
    assert direct.choose("Vertex", LISTED)["ticker"] == "VTX"
    for name in ("Dollar", "Nobody", "  "):
        with pytest.raises(direct.Problem):
            direct.choose(name, LISTED)


def test_wrong_input_gives_a_reason(sec):
    assert "No yearly amount for 1999" in direct.main(["IBM", "1999"])
    assert "can be revenue" in direct.main(["IBM", "2021", "cash"])
    assert "Run:" in direct.main(["IBM"])


def test_contact_is_needed(monkeypatch, tmp_path):
    monkeypatch.delenv("SEC_CONTACT", raising=False)
    monkeypatch.setattr(direct, "__file__", str(tmp_path / "src" / "direct.py"))
    with pytest.raises(direct.Problem):
        direct.contact()


def test_own_file(tmp_path):
    example = Path(__file__).resolve().parents[1] / "examples/ibm.csv"
    out = direct.from_file(str(example), 2021)
    assert (out["growth_pct"], out["report"], out["do_not_mix"]["last_year_in_another_report"]) == (3.9, "annual report 2021", 73_620_000_000)
    bad = tmp_path / "bad.csv"
    bad.write_text("year,sales\n2021,5\n")
    assert "needs the columns" in direct.main([str(bad), "2021"])
    assert "no file" in direct.main(["nothing.csv", "2021"])
