"""Both years must come from one line of one report."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from one_line import reply

NOW, BEFORE = "2023-12-31", "2022-12-31"


def row(tag, year, value, accn="A", filed="2024-02-01"):
    return {"tag": tag, "accn": accn, "filed": filed, "year_end": year, "value": value}


def test_two_kinds_of_revenue_are_never_compared():
    # Dominion Energy 2023: the largest number of 2022 is on another line, and would turn a rise into a fall
    rows = [row("Revenues", NOW, 14393.0), row("Revenues", BEFORE, 13938.0), row("Contract", BEFORE, 14550.0), row("Contract", NOW, 14000.0)]
    pair = reply(rows, NOW, BEFORE, "matched_pair")["same_report"]
    assert (pair["this_year"], pair["last_year"]) == (14393.0, 13938.0)


def test_no_pair_when_no_line_has_both_years():
    out = reply([row("Revenues", NOW, 10.0), row("Contract", BEFORE, 12.0), row("Contract", BEFORE, 12.0, "B", "2023-02-01")], NOW, BEFORE, "matched_pair")
    assert out["same_report"] is None and out["warning"]


def test_two_reports_that_disagree_are_both_given():
    rows = [row("Revenues", NOW, 99.7), row("Revenues", BEFORE, 100.0), row("Revenues", NOW, 90.3, "B", "2025-02-01"), row("Revenues", BEFORE, 90.0, "B", "2025-02-01")]
    out = reply(rows, NOW, BEFORE, "matched_pair")
    assert out["same_report"]["filing"] == "A" and out["other_report"]["filing"] == "B"
