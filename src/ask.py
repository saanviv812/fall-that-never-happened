"""Ask the agent one question.
Run: .venv/Scripts/python src/ask.py "How much did IBM's revenue grow in 2021?"
     .venv/Scripts/python src/ask.py --server      the data tool alone, for any assistant that speaks MCP

It is the tested agent with three additions: everyday names, a link to the report, and no growth figure
unless both numbers are in one report. The additions were made after the AI test and are not part of its result."""
import asyncio
import logging
import sys

import server
from names import find

server.find_company = find  # server.py is locked with the test, so the better name search is put in from here

MODEL = "gemini-3.5-flash-lite"


def money(value: float) -> str:
    size = abs(value)
    text = f"${size / 1e9:,.2f} billion" if size >= 1e9 else f"${size / 1e6:,.2f} million" if size >= 1e6 else f"${size:,.0f}"
    return "-" + text if value < 0 else text


def report_with(data: dict, now: float, before: float) -> dict | None:
    """The report that has both numbers used in the answer."""
    pairs = [data.get("same_report"), data.get("other_report")]
    return next((p for p in pairs if p and abs(p["this_year"] - now) <= 0.5 and abs(p["last_year"] - before) <= 0.5), None)


def final(state: dict) -> str:
    """What the reader sees. Code decides if a growth figure is shown."""
    data, answer, result = state["data"], state["answer"] or {}, state["result"]
    if not data.get("found"):
        return " ".join([data["message"], *([", ".join(data["names"]) + "."] if data.get("names") else [])])
    now, before = answer.get("this_year_value"), answer.get("last_year_value")
    report = report_with(data, now, before) if None not in (now, before) else None
    if report and result["growth_pct"] is not None:
        way = {"up": "Up", "down": "Down", "same": "No change,"}[result["direction"]]
        return "\n".join([f"{data['company']}, {data['measure']}, year ended {data['this_year_end']}: {way} {abs(result['growth_pct']):.1f}%",
                          f"{money(before)} to {money(now)}, both from the report filed {report['filed']} ({report['filing']})"])
    if data.get("same_report"):
        return "The AI did not use two numbers from one report, so no growth figure is given."
    lines = [f"{data[f'{y}_end']}: {money(data[y]['value'])}, report filed {data[y]['filed']} ({data[y]['filing']})" for y in ("last_year", "this_year")]
    return "\n".join(["No single report has both years, so no growth figure is given.", *lines])


async def ask(question: str) -> str:
    from agent import ServiceDown, build_agent
    try:
        return final(await build_agent(MODEL, "matched_pair").ainvoke({"question": question}))
    except ServiceDown as problem:
        return f"No answer: {problem}"


if __name__ == "__main__":
    logging.getLogger("httpx").setLevel(logging.WARNING)
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    server.build("matched_pair").run() if sys.argv[1] == "--server" else print(asyncio.run(ask(sys.argv[1])))
