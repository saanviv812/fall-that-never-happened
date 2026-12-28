"""Does the small tool give the same growth as the database? 40 random companies, revenue, years ended in 2023.
Run (needs the database and SEC_CONTACT): python src/direct_check.py   Out: results/direct_check.json"""
import json
import random
from concurrent.futures import ThreadPoolExecutor

import direct
from census import ROOT
from one_line import reply
from replies import growth
from store import connect, read_rows

YEAR, COUNT = 2023, 40


def pair_of(rows: list[dict]) -> float | str | None:
    try:
        this_end, last_end = direct.two_years(rows, YEAR)
    except direct.Problem:
        return "a year is missing"
    pair = reply([r for r in rows if r["year_end"] in (this_end, last_end)], this_end, last_end, "matched_pair")["same_report"]
    return growth(pair["this_year"], pair["last_year"]) if pair else None


def compare(company: tuple[str, str]) -> dict:
    number, name = company
    with connect() as db:
        ends = [r[0] for r in db.execute("SELECT DISTINCT year_end::text FROM value_version WHERE company_id = %s AND measure = 'revenue'", (number,))]
        saved = pair_of(read_rows(db, number, "revenue", tuple(ends)))
    try:
        live = pair_of(direct.rows_of(direct.read(f"https://data.sec.gov/api/xbrl/companyfacts/{number}.json"), "revenue"))
    except direct.Problem as problem:
        return {"company": name, "database": saved, "problem": str(problem)}
    same = saved == live or (isinstance(saved, float) and isinstance(live, float) and abs(saved - live) < 0.05)
    return {"company": name, "database": saved, "sec": live, "same": same}


if __name__ == "__main__":
    with connect() as db:
        every = db.execute("""SELECT c.id, c.name FROM company c JOIN value_version v ON v.company_id = c.id WHERE v.measure = 'revenue'
            GROUP BY 1, 2 HAVING bool_or(v.year_end BETWEEN '2023-01-01' AND '2023-12-31') AND bool_or(v.year_end BETWEEN '2022-01-01' AND '2022-12-31') ORDER BY 1""").fetchall()
    with ThreadPoolExecutor(4) as pool:  # the SEC allows 10 requests a second
        rows = list(pool.map(compare, random.Random(6).sample(every, COUNT)))
    out = {"companies": COUNT, "same": sum(r.get("same", False) for r in rows), "rows": rows}
    (ROOT / "results/direct_check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(out["same"], "of", COUNT, [r for r in rows if not r.get("same")])
