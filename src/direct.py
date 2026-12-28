"""Growth of one US company, read straight from the SEC. No download, no database, no AI key.
Run: python src/direct.py IBM 2021
     python src/direct.py examples/ibm.csv 2021        your own numbers from a file, nothing is sent anywhere
     python src/direct.py "Dollar Tree" 2025 "net income"
     python src/direct.py --server        the same as an MCP tool, for any AI assistant that can use one
The SEC asks for a contact email with each request. Put your own in SEC_CONTACT, in .env or the environment."""
import csv
import os
import re
import sys
from datetime import date
from functools import lru_cache
from pathlib import Path

from one_line import reply
from replies import growth

MEASURES = {  # the same labels as in census.py, a test checks this
    "revenue": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"],
    "operating income": ["OperatingIncomeLoss"],
    "net income": ["NetIncomeLoss"],
}


class Problem(Exception):
    """A reason that can be shown to the reader."""


def contact() -> str:
    file = Path(__file__).resolve().parents[1] / ".env"
    lines = file.read_text(encoding="utf-8").splitlines() if file.exists() else []
    saved = next((line.split("=", 1)[1].strip() for line in lines if line.startswith("SEC_CONTACT=")), "")
    found = os.environ.get("SEC_CONTACT") or saved
    if not found:
        raise Problem("The SEC asks for a contact email. Put yours in SEC_CONTACT, in the file .env.")
    return found


@lru_cache(maxsize=20)  # one company is read once while the tool runs
def read(url: str) -> dict:
    import httpx  # not needed when the numbers come from a file
    try:
        answer = httpx.get(url, headers={"User-Agent": f"company growth tool {contact()}"}, timeout=30)
    except httpx.HTTPError:
        raise Problem("The SEC website cannot be reached. Try again in a minute.") from None
    if answer.status_code == 404:
        raise Problem("The SEC has no numbers in this form for this company.")
    if answer.status_code != 200:
        raise Problem(f"The SEC website refused the request ({answer.status_code}). Check SEC_CONTACT and try again in a minute.")
    return answer.json()


def choose(name: str, listed: list[dict]) -> dict:
    """A stock symbol or a full name. An unclear name gives a list and never a guess."""
    clean = lambda text: re.sub(r"[^a-z0-9]+", " ", re.sub("['’.]", "", text.lower())).strip()
    ending = lambda text: re.sub(r"( (inc|corp|corporation|co|company|ltd|plc|the|de|new))+$", "", clean(text))
    typed = clean(name)
    if not typed:
        raise Problem("Please give a company name or a stock symbol.")
    found = [c for c in listed if clean(c["ticker"]) == typed] or [c for c in listed if ending(c["title"]) == ending(name)] or [c for c in listed if clean(c["title"]).startswith(typed)]
    companies = {c["cik_str"]: c for c in reversed(found)}  # one company can have several symbols
    if not companies:
        raise Problem("No company with this name or symbol in the SEC's list.")
    if len(companies) > 1:
        raise Problem("More than one company matches: " + ", ".join(f"{c['title']} ({c['ticker']})" for c in list(companies.values())[:6]) + ". Use the symbol.")
    return next(iter(companies.values()))


def rows_of(facts: dict, measure: str) -> list[dict]:
    """Every yearly amount in every 10-K. Two different amounts for one year on one line of one report are left out."""
    seen = {}
    for tag in MEASURES[measure]:
        for f in facts["facts"].get("us-gaap", {}).get(tag, {}).get("units", {}).get("USD", []):
            if f["form"] == "10-K" and "start" in f and 350 <= (date.fromisoformat(f["end"]) - date.fromisoformat(f["start"])).days <= 380:
                seen.setdefault((tag, f["accn"], f["filed"], f["end"]), set()).add(float(f["val"]))
    return [{"tag": tag, "accn": accn, "filed": filed, "year_end": end, "value": min(values)} for (tag, accn, filed, end), values in seen.items() if len(values) == 1]


def two_years(rows: list[dict], year: int) -> tuple[str, str]:
    """The year end inside this calendar year, and the one a year before it."""
    ends = sorted({r["year_end"] for r in rows})
    this = [e for e in ends if e.startswith(str(year))]
    if not this:
        raise Problem(f"No yearly amount for {year}. The data has {', '.join(sorted({e[:4] for e in ends})) or 'no years'}.")
    before = [e for e in ends if 350 <= (date.fromisoformat(this[-1]) - date.fromisoformat(e)).days <= 380]
    if not before:
        raise Problem(f"No yearly amount for the year before {this[-1]}.")
    return this[-1], before[-1]


def compare(rows: list[dict], year: int, about: dict) -> tuple[dict, dict | None]:
    """The answer from any rows, and the pair of numbers it used."""
    this_end, last_end = two_years(rows, year)
    found = reply([r for r in rows if r["year_end"] in (this_end, last_end)], this_end, last_end, "matched_pair")
    pair = found["same_report"]
    out = {**about, "this_year_end": this_end, "last_year_end": last_end}
    if not pair:
        return {**out, "growth_pct": None, "reason": "No single report has both years, so no growth figure is given."}, None
    percent = growth(pair["this_year"], pair["last_year"])
    out |= {"growth_pct": None if percent is None else round(percent, 1), "this_year": pair["this_year"], "last_year": pair["last_year"], "report_filed": pair["filed"], "report": pair["filing"]}
    if percent is None:
        out["reason"] = "The year before was a loss or zero, so growth has no percentage."
    if "other_report" in found:
        other = found["other_report"]
        out["another_report"] = {"filed": other["filed"], "this_year": other["this_year"], "last_year": other["last_year"]}
    far = [v for v in found.get("other_values", []) if v["year_end"] == last_end and abs(v["value"] - pair["last_year"]) > 0.01 * abs(pair["last_year"])]
    if far:
        out["do_not_mix"] = {"last_year_in_another_report": far[0]["value"], "filed": far[0]["filed"]}
    return out, pair


def from_file(path: str, year: int) -> dict:
    """Your own numbers. One row for each amount in each report, with the columns line, report, filed, year_end and value."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            rows = [{"tag": r["line"], "accn": r["report"], "filed": date.fromisoformat(r["filed"]).isoformat(), "year_end": date.fromisoformat(r["year_end"]).isoformat(), "value": float(r["value"])} for r in csv.DictReader(file)]
    except FileNotFoundError:
        raise Problem(f"There is no file {path}.") from None
    except (KeyError, ValueError, TypeError) as error:
        raise Problem(f"The file needs the columns line, report, filed, year_end and value, with dates as 2021-12-31 and plain numbers. Problem: {error}") from None
    return compare(rows, year, {"file": path})[0]


def look_up(company: str, year: int, measure: str = "revenue") -> dict:
    if measure not in MEASURES:
        raise Problem("The measure can be revenue, operating income or net income.")
    chosen = choose(company, list(read("https://www.sec.gov/files/company_tickers.json").values()))
    rows = rows_of(read(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{chosen['cik_str']:010d}.json"), measure)
    out, pair = compare(rows, year, {"company": chosen["title"], "measure": measure})
    if pair:
        out["report"] = f"https://www.sec.gov/Archives/edgar/data/{chosen['cik_str']}/{pair['filing'].replace('-', '')}/{pair['filing']}-index.htm"
    return out


def serve() -> None:
    from mcp.server.mcpserver import MCPServer
    server = MCPServer("company-growth", version="1.0")

    @server.tool()
    def get_growth(company: str, year: int, measure: str = "revenue") -> dict:
        """Growth of a US company against the year before, with both years from one annual report.
        company: name or stock symbol. year: calendar year in which the financial year ended. measure: revenue, operating income or net income."""
        try:
            return look_up(company, year, measure)
        except Problem as problem:
            return {"growth_pct": None, "reason": str(problem)}
    server.run()


def main(words: list[str]) -> str:
    if len(words) not in (2, 3) or not re.fullmatch(r"(19|20)\d\d", words[1]):
        return __doc__
    try:
        out = from_file(words[0], int(words[1])) if words[0].lower().endswith(".csv") else look_up(words[0], int(words[1]), *words[2:])
    except Problem as problem:
        return str(problem)
    return "\n".join(f"{key.replace('_', ' ')}: {value:,.0f}" if key in ("this_year", "last_year") else f"{key.replace('_', ' ')}: {value}" for key, value in out.items())


if __name__ == "__main__":
    serve() if sys.argv[1:] == ["--server"] else print(main(sys.argv[1:]))
