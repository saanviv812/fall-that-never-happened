"""Data for two charts on the page.
Run: .venv/Scripts/python src/chart_data.py   Out: results/charts.json

ibm: revenue in each annual report. history: share of companies with a wrong direction, for 1 to 10 years looking back from 2023."""
import json

import pandas as pd

from census import ROOT
from census_unique import far_apart, one_report_once, sign_mistake
from store import connect


def ibm() -> list[dict]:
    with connect() as db:
        rows = db.execute("""SELECT filing, filed::text, extract(year FROM year_end)::int, value::float8 FROM value_version
            WHERE company_id = 'CIK0000051143' AND tag = 'Revenues' AND year_end >= '2016-01-01' ORDER BY filed, year_end""").fetchall()
    reports = {}
    for filing, filed, year, value in rows:
        reports.setdefault(filing, {"filing": filing, "filed": filed, "values": {}})["values"][year] = value
    return list(reports.values())


def history(pairs: pd.DataFrame) -> list[dict]:
    """The same companies and rules as "revenue trend 2014 to 2023" in census_unique.py."""
    once = one_report_once(pairs[~pairs.fair_disagree])
    once = once[~sign_mistake(once) & ~far_apart(once) & (once.measure == "revenue")]
    once = once.assign(year=pd.to_datetime(once.year_end).dt.year)
    once = once[once.year.between(2014, 2023)]
    once = once[once.groupby("company").year_end.transform("nunique") >= 9]
    of = once.company.nunique()
    return [{"years": n, "count": int(once[once.latest_wrong_direction & (once.year > 2023 - n)].company.nunique()), "of": of} for n in range(1, 11)]


if __name__ == "__main__":
    out = {"ibm": ibm(), "history": history(pd.read_parquet(ROOT / "data/pairs.parquet"))}
    page = json.loads((ROOT / "results/page_counts.json").read_text())["revenue trend 2014 to 2023"]
    assert (out["history"][-1]["count"], out["history"][-1]["of"]) == (page["newest"], page["of"])
    (ROOT / "results/charts.json").write_text(json.dumps(out, indent=1))
    print([(h["years"], h["count"], round(100 * h["count"] / h["of"], 1)) for h in out["history"]], len(out["ibm"]))
