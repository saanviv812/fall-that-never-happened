"""The IBM example on the first screen: a real answer of the AI when the tool gives the first number printed for each year.
Asked once, saved as it came. Run: .venv/Scripts/python src/ibm_example.py   Out: results/ibm_example.json"""
import json
from datetime import date

from agent import check, write_answer
from census import ROOT
from main_test import MODEL
from store import connect, read_rows

QUESTION = "How much did IBM's sales (revenue) grow in 2021?"


def main() -> None:
    years = ("2021-12-31", "2020-12-31")
    with connect() as db:
        rows = [r for r in read_rows(db, "CIK0000051143", "revenue", years) if r["tag"] == "Revenues"]
    first = {end: min((r for r in rows if r["year_end"] == end), key=lambda r: r["filed"]) for end in years}
    data = {"company": "International Business Machines Corp", "measure": "revenue", "this_year_end": years[0], "last_year_end": years[1], "found": True,
            **{name: {"value": first[end]["value"], "filing": first[end]["accn"], "filed": first[end]["filed"]} for name, end in zip(("this_year", "last_year"), years)}}
    answer, _, _ = write_answer(MODEL, QUESTION, data)
    (ROOT / "results/ibm_example.json").write_text(json.dumps({"question": QUESTION, "model": MODEL, "asked": str(date.today()), "given": data, "answer": answer, "check": check(answer, data)}, indent=1))
    print(json.dumps(answer, indent=1), check(answer, data))


if __name__ == "__main__":
    main()
