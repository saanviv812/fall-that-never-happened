"""The reply that the live agent and the web service use: both years from one line of one report.
A report can show several kinds of revenue. replies.py takes the largest for each year, so two different lines could be compared.
That file is locked with the AI test, so the stricter rule is here. No question in the test was affected."""
from collections import defaultdict

import replies


def keep_one_line(rows: list[dict], this_year: str, last_year: str) -> list[dict]:
    """In each report, keep one line that has both years. The largest one is the company's total."""
    reports = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        reports[row["accn"]][row["tag"]][row["year_end"]] = row
    kept = []
    for lines in reports.values():
        both = [line for line in lines.values() if this_year in line and last_year in line]
        if both:
            kept += max(both, key=lambda line: line[this_year]["value"]).values()
            continue
        for year in (this_year, last_year):  # no line has both: only the newer year is kept, so it is never taken for a pair
            found = [line[year] for line in lines.values() if year in line]
            if found:
                kept.append(max(found, key=lambda row: row["value"]))
                break
    return kept


def reply(rows: list[dict], this_year: str, last_year: str, kind: str) -> dict:
    if kind != "matched_pair":
        return replies.reply(rows, this_year, last_year, kind)
    kept = keep_one_line(rows, this_year, last_year)
    out = replies.reply(kept, this_year, last_year, kind)
    chosen = out.get("same_report")
    if not chosen:
        return out
    line = {(r["accn"], r["year_end"]): r["tag"] for r in kept}
    tag = line[chosen["filing"], this_year]
    if "other_values" in out:  # a different kind of revenue is not another version of the same number
        out["other_values"] = [v for v in out["other_values"] if line[v["filing"], v["year_end"]] == tag]
    # two reports can each show both years and still disagree on the direction
    first = chosen["this_year"] - chosen["last_year"]
    against = [p for p in replies.pairs(kept, this_year, last_year) if (p["this_year"] - p["last_year"]) * first < 0]
    if against:
        out["other_report"] = against[-1]
    return out
