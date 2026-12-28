"""Real questions to the live agent, saved for the page.
Run (needs the database and a Gemini key): .venv/Scripts/python src/examples.py   Out: results/agent_examples.json"""
import asyncio
import json
from datetime import date

from ask import ask
from census import ROOT

QUESTIONS = ["How much did IBM's sales grow in 2021?", "Did Pfizer's sales grow in 2018?", "How much did IBM's sales grow in 2021, compared with 2016?", "Should I buy IBM shares in 2026?"]

if __name__ == "__main__":
    out = [{"question": q, "answer": asyncio.run(ask(q)).splitlines(), "asked": str(date.today())} for q in QUESTIONS]
    if any(e["answer"][0].startswith("No answer") for e in out):
        raise SystemExit("The model did not answer. Nothing saved.")
    (ROOT / "results/agent_examples.json").write_text(json.dumps(out, indent=1), encoding="utf8")
    print(json.dumps(out, indent=1))
