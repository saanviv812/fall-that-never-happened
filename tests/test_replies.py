import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from replies import growth, one_value_each, reply


def row(accn, filed, year, value, tag="Revenues"):
    return {"tag": tag, "accn": accn, "filed": filed, "year_end": f"{year}-12-31", "value": value}


IBM = [row("A", "2021-02-23", 2020, 73.62e9), row("B", "2022-02-22", 2020, 55.18e9), row("B", "2022-02-22", 2021, 57.35e9)]
# A later report changes 2022 and does not show 2021 again
LATER = [row("A", "2023-02-01", 2021, 100.0), row("A", "2023-02-01", 2022, 110.0), row("B", "2025-02-01", 2022, 90.0), row("B", "2025-02-01", 2024, 95.0)]
ASK = ("2021-12-31", "2020-12-31")


def test_matched_pair_uses_one_report_and_mentions_the_older_number():
    out = reply(IBM, *ASK, "matched_pair")
    assert (out["same_report"]["this_year"], out["same_report"]["last_year"]) == (57.35e9, 55.18e9)
    assert [v["value"] for v in out["other_values"]] == [73.62e9]


def test_warning_is_quiet_when_one_report_shows_both_latest_values():
    out = reply(IBM, *ASK, "warning")
    assert out["last_year"]["value"] == 55.18e9 and "warning" not in out


def test_warning_appears_when_the_latest_values_come_from_two_reports():
    out = reply(LATER, "2022-12-31", "2021-12-31", "warning")
    assert (out["this_year"]["value"], out["last_year"]["value"]) == (90.0, 100.0) and "warning" in out
    fixed = reply(LATER, "2022-12-31", "2021-12-31", "matched_pair")
    assert fixed["same_report"]["this_year"] == 110.0 and fixed["other_values"][0]["value"] == 90.0


def test_all_versions_hides_nothing_and_says_nothing_extra():
    out = reply(IBM, *ASK, "all_versions")
    assert len(out["last_year"]) == 2 and "warning" not in out and "note" not in out


def test_no_report_with_both_years():
    out = reply([row("A", "2020-02-01", 2019, 5.0), row("B", "2023-02-01", 2022, 9.0)], "2022-12-31", "2019-12-31", "matched_pair")
    assert out["same_report"] is None and "warning" in out


@pytest.mark.parametrize("kind", ["warning", "all_versions", "matched_pair"])
def test_missing_year_is_said_plainly(kind):
    assert reply(IBM, "2024-12-31", "2023-12-31", kind) == {"found": False, "message": "No annual value in the data for the year ended 2024-12-31 or 2023-12-31."}


def test_largest_revenue_tag_wins():
    rows = one_value_each([row("A", "2021-02-01", 2020, 5.0, "Fees"), row("A", "2021-02-01", 2020, 900.0)])
    assert [r["value"] for r in rows] == [900.0]


def test_growth_from_a_loss_has_no_percentage():
    assert growth(5, -3) is None and growth(5, 0) is None
    assert round(growth(57.35, 55.18), 1) == 3.9
