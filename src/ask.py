"""Ask the agent one question.
Run: .venv/Scripts/python src/ask.py "How much did IBM's revenue grow in 2021?"
     .venv/Scripts/python src/ask.py --server      the data tool alone, for any assistant that speaks MCP

The question goes to version 2 of the agent, src/v2/agent.py. ask_first() is the version before it: the agent from the
AI test, with everyday names, a link to the report, and no growth figure unless both numbers are on one line of one report.
Both were made after the AI test and are not part of its result."""
import asyncio
import logging
import sys

import server
from names import find
from one_line import reply
from replies import growth
from store import connect

# server.py is locked with the test, so the better name search and the stricter reply are put in from here
server.find_company, server.reply = find, reply

MODEL = "gemini-3.5-flash-lite"


def money(value: float) -> str:
    size = abs(value)
    text = f"${size / 1e9:,.2f} billion" if size >= 1e9 else f"${size / 1e6:,.2f} million" if size >= 1e6 else f"${size:,.0f}"
    return "-" + text if value < 0 else text


def report_with(data: dict, now: float, before: float) -> dict | None:
    """The report that has both numbers used in the answer."""
    pairs = [data.get("same_report"), data.get("other_report")]
    return next((p for p in pairs if p and abs(p["this_year"] - now) <= 0.5 and abs(p["last_year"] - before) <= 0.5), None)


def link(company_id: str, filing: str) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{int(company_id[3:])}/{filing.replace('-', '')}/{filing}-index.htm"


def others(data: dict, used: dict[str, float]) -> list[str]:
    """One line for each year that another report shows with a clearly different number."""
    lines = []
    for end, value in used.items():
        far = [v for v in data.get("other_values", []) if v["year_end"] == end and abs(v["value"] - value) > 0.01 * abs(value)]
        if far:
            lines.append(f"Another report, filed {far[0]['filed']}, gives {money(far[0]['value'])} for the year ended {end}. The two reports may not cover the same business.")
    return lines


def final(state: dict, company_id: str) -> str:
    """What the reader sees. Code decides if a growth figure is shown."""
    data, answer, result = state["data"], state["answer"] or {}, state["result"]
    if not data.get("found"):
        return "\n".join([data["message"], *data.get("names", [])])
    this_end, last_end = data["this_year_end"], data["last_year_end"]
    if this_end <= last_end:
        return "The two years were read in the wrong order, so no growth figure is given."
    now, before = answer.get("this_year_value"), answer.get("last_year_value")
    report = report_with(data, now, before) if None not in (now, before) else None
    title = f"{data['company']}, {data['measure']}, year ended {this_end}: "
    if report:
        if result["growth_pct"] is None:
            title += "no percentage, because the year before was a loss or zero"
        else:
            title += {"up": "Up", "down": "Down", "same": "No change,"}[result["direction"]] + f" {abs(result['growth_pct']):.1f}%"
        rival = next((p for p in (data.get("other_report"), data["same_report"]) if p and p["filing"] != report["filing"]), None)
        more = []
        if rival and (other := growth(rival["this_year"], rival["last_year"])) is not None:
            against = (now - before) * (rival["this_year"] - rival["last_year"]) < 0
            more = [f"The report filed {rival['filed']} also has both years and gives {'up' if other > 0 else 'down'} {abs(other):.1f}%."
                    + (" The two reports disagree on the direction, so read both." if against else "")]
        return "\n".join([title, f"{money(before)} to {money(now)}, both from the report filed {report['filed']}", link(company_id, report["filing"]),
                          *(more or others(data, {this_end: now, last_end: before}))])
    if data.get("same_report"):
        return "The AI did not give two numbers from one report, so no growth figure is given. The data has revenue, operating income and net income only."
    lines = [f"Year ended {data[f'{y}_end']}: {money(data[y]['value'])}, report filed {data[y]['filed']}, {link(company_id, data[y]['filing'])}" for y in ("last_year", "this_year")]
    return "\n".join([f"{data['company']}, {data['measure']}: no single report has both years, so no growth figure is given.", *lines])


async def ask_first(question: str) -> str:
    from agent import ServiceDown, build_agent
    try:
        state = await build_agent(MODEL, "matched_pair").ainvoke({"question": question})
    except ServiceDown as problem:
        return f"No answer: {problem}"
    if not state["data"].get("found"):
        return final(state, "")
    with connect() as db:
        return final(state, find(db, state["call"]["company"])[0]["id"])


async def ask(question: str) -> str:
    from agent import ServiceDown
    from v2.agent import run
    from v2.held import keep
    try:
        state = await run(question)
    except ServiceDown as problem:
        return f"No answer: {problem}"
    keep(state)
    return state["text"]


if __name__ == "__main__":
    logging.getLogger("httpx").setLevel(logging.WARNING)
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        server.build("matched_pair").run() if sys.argv[1] == "--server" else print(asyncio.run(ask(sys.argv[1])))
    except (FileNotFoundError, KeyError):
        sys.exit("A key or password is missing. Copy .env.example to .env and fill it in.")
