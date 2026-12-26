"""The three replies that the data tool can give for two fiscal years. No AI and no database here, only rows in and a reply out.

A row is one value in one 10-K: {"tag", "accn", "filed", "year_end", "value"}. Dates are text such as 2021-12-31."""
from collections import defaultdict

REPLIES = ("warning", "all_versions", "matched_pair")
WARNING = ("These two values come from different annual reports, and no single annual report in the data shows them together. "
           "They may not be on the same basis, so the change between them may not be growth.")


def one_value_each(rows: list[dict]) -> list[dict]:
    """Keep one value for each filing and year. For revenue, a filing can use several tags: the largest is the company's total."""
    best = {}
    for row in rows:
        key = (row["accn"], row["year_end"])
        if key not in best or row["value"] > best[key]["value"]:
            best[key] = row
    return sorted(best.values(), key=lambda r: (r["filed"], r["accn"], r["year_end"]))


def pairs(rows: list[dict], this_year: str, last_year: str) -> list[dict]:
    """Every 10-K that shows both years, oldest first. Each one gives a fair answer."""
    filings = defaultdict(dict)
    for row in one_value_each(rows):
        filings[(row["filed"], row["accn"])][row["year_end"]] = row["value"]
    return [{"this_year": v[this_year], "last_year": v[last_year], "filing": accn, "filed": filed}
            for (filed, accn), v in sorted(filings.items()) if this_year in v and last_year in v]


def growth(this_year: float, last_year: float) -> float | None:
    """Growth in percent. A fall or rise from zero or from a loss has no meaningful percentage."""
    return None if last_year <= 0 else (this_year / last_year - 1) * 100


def reply(rows: list[dict], this_year: str, last_year: str, kind: str) -> dict:
    rows = one_value_each(rows)
    versions = {end: [{"value": r["value"], "filing": r["accn"], "filed": r["filed"]} for r in rows if r["year_end"] == end]
                for end in (this_year, last_year)}
    missing = [end for end, found in versions.items() if not found]
    if missing:
        return {"found": False, "message": f"No annual value in the data for the year ended {' or '.join(missing)}."}
    same_report = pairs(rows, this_year, last_year)

    if kind == "all_versions":
        return {"found": True, "this_year": versions[this_year], "last_year": versions[last_year]}

    if kind == "warning":
        now, before = versions[this_year][-1], versions[last_year][-1]
        out = {"found": True, "this_year": now, "last_year": before}
        if not any(p["this_year"] == now["value"] and p["last_year"] == before["value"] for p in same_report):
            out["warning"] = WARNING
        return out

    if kind == "matched_pair":
        if not same_report:
            return {"found": True, "same_report": None, "this_year": versions[this_year][-1], "last_year": versions[last_year][-1],
                    "warning": WARNING}
        chosen = same_report[0]
        out = {"found": True, "same_report": chosen}
        others = [{"year_end": end, **v}
                  for end, used in ((this_year, chosen["this_year"]), (last_year, chosen["last_year"]))
                  for v in versions[end] if v["value"] != used]
        if others:
            out["note"] = "Other annual reports give different values. They may not be on the same basis as this report."
            out["other_values"] = others
        first = growth(chosen["this_year"], chosen["last_year"])
        for other in reversed(same_report[1:]):
            now = growth(other["this_year"], other["last_year"])
            if first is not None and now is not None and abs(now - first) > 1:
                out["other_report"] = other
                break
        return out
    raise ValueError(f"unknown reply {kind}")
