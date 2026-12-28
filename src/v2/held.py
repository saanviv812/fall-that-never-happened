"""The second feedback loop. Every answer is kept with its reason, and a wrong or stopped one can become a test.
Run: .venv/Scripts/python src/v2/held.py                      list the stopped answers
     .venv/Scripts/python src/v2/held.py add 4 "Up 3.9%"      question 4 becomes a test. The text must be in the right answer
Kept in: data/v2_asked.jsonl (private)   Tests: tests/cases.json, run by tests/test_cases.py on every change"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from census import ROOT

ASKED, CASES = ROOT / "data/v2_asked.jsonl", ROOT / "tests/cases.json"


def keep(state: dict) -> None:
    row = {k: state.get(k) for k in ("question", "outcome", "stopped_by", "reasons", "forms", "text")}
    with ASKED.open("a", encoding="utf-8") as file:
        file.write(json.dumps(row) + "\n")


def kept() -> list[dict]:
    return [json.loads(line) for line in ASKED.read_text(encoding="utf-8").splitlines()] if ASKED.exists() else []


async def make_case(row: dict, right: str) -> dict:
    """Saves the AI's forms and the data tool's replies, so the test needs no AI and no database."""
    from v2.agent import build_agent, call_tool, company_id
    replies, forms = {}, iter(row["forms"] or [])

    async def tool(name: str, form: dict) -> dict:
        replies[name + json.dumps(form, sort_keys=True)] = data = await call_tool(name, form)
        return data

    numbers = {}
    def number(name: str) -> str:
        numbers[name] = company_id(name)
        return numbers[name]

    await build_agent(lambda *_: next(forms), tool, number).ainvoke({"question": row["question"]})
    return {"question": row["question"], "right": right, "forms": row["forms"] or [], "replies": replies, "numbers": numbers}


def add(number: int, right: str) -> None:
    cases = json.loads(CASES.read_text(encoding="utf-8")) if CASES.exists() else []
    row = kept()[number]
    if any(c["question"] == row["question"] for c in cases):
        sys.exit("This question is already a test.")
    CASES.write_text(json.dumps([*cases, asyncio.run(make_case(row, right))], indent=1), encoding="utf-8")
    print(f"{len(cases) + 1} questions are now tests. Run: python -m pytest tests/test_cases.py")


if __name__ == "__main__":
    if sys.argv[1:2] == ["add"]:
        add(int(sys.argv[2]), sys.argv[3])
    else:
        for i, row in enumerate(kept()):
            if row["outcome"] != "answered":
                print(f"{i}. {row['question']}\n   {row['stopped_by']}: {row['text'].splitlines()[0]}")
